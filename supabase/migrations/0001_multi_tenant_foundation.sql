-- 0001_multi_tenant_foundation.sql
-- OSIL multi-tenant SaaS foundation.
--
-- Isolation model: every org-scoped table carries org_id and is protected by
-- RLS through public.is_org_member(org_id) (membership via auth.uid()).
-- A user can never read or write another organization's rows through the
-- API roles, regardless of application bugs. The service_role bypass is for
-- system operations only (connectors, scheduled syncs) and is never exposed
-- to browsers.
--
-- Billing columns (plan, subscription_status, stripe_customer_id) are
-- populated in Phase 4; they exist now so the isolation model never needs
-- a breaking change later.

create extension if not exists pgcrypto; -- gen_random_uuid() on older engines

-- ---------------------------------------------------------------------------
-- organizations: one row per customer organization (the tenant boundary)
-- ---------------------------------------------------------------------------
create table public.organizations (
    id uuid primary key default gen_random_uuid(),
    name text not null unique,
    slug text not null unique,
    plan text not null default 'trial'
        check (plan in ('trial', 'starter', 'professional', 'enterprise')),
    subscription_status text not null default 'trialing'
        check (subscription_status in ('trialing', 'active', 'past_due', 'canceled')),
    stripe_customer_id text unique,
    settings jsonb not null default '{}'::jsonb,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create or replace function public.set_updated_at()
returns trigger
language plpgsql
as $$
begin
    new.updated_at = now();
    return new;
end;
$$;

create trigger organizations_updated_at
    before update on public.organizations
    for each row execute function public.set_updated_at();

-- ---------------------------------------------------------------------------
-- organization_members: user <-> org membership with roles
--   owner > admin > analyst > viewer (hierarchy used by Phase 2 guards)
-- ---------------------------------------------------------------------------
create table public.organization_members (
    org_id uuid not null references public.organizations(id) on delete cascade,
    user_id uuid not null references auth.users(id) on delete cascade,
    role text not null default 'analyst'
        check (role in ('owner', 'admin', 'analyst', 'viewer')),
    created_at timestamptz not null default now(),
    primary key (org_id, user_id)
);

create index organization_members_user_idx
    on public.organization_members (user_id);

-- ---------------------------------------------------------------------------
-- connector_configs: ITSM integrations per org (ServiceNow first in Phase 3)
-- config holds NON-secret settings (instance URL, table names, batch size).
-- credentials_ref NAMES where the secret lives in deployment secrets; the
-- secret itself is never stored in the database.
-- ---------------------------------------------------------------------------
create table public.connector_configs (
    id uuid primary key default gen_random_uuid(),
    org_id uuid not null references public.organizations(id) on delete cascade,
    platform text not null
        check (platform in ('servicenow', 'bmc_helix', 'ibm_icd', 'csv')),
    display_name text not null default '',
    config jsonb not null default '{}'::jsonb,
    credentials_ref text,
    enabled boolean not null default true,
    last_sync_at timestamptz,
    created_at timestamptz not null default now(),
    unique (org_id, platform, display_name)
);

-- ---------------------------------------------------------------------------
-- import_batches: provenance for every dataset the engine consumes
-- (connector sync, CSV upload, or demo data)
-- ---------------------------------------------------------------------------
create table public.import_batches (
    id uuid primary key default gen_random_uuid(),
    org_id uuid not null references public.organizations(id) on delete cascade,
    connector_id uuid references public.connector_configs(id) on delete set null,
    source_type text not null check (source_type in ('connector', 'csv', 'demo')),
    dataset text not null
        check (dataset in ('incidents', 'changes', 'problems', 'requests', 'telemetry')),
    row_count integer not null default 0 check (row_count >= 0),
    period_start date,
    period_end date,
    status text not null default 'complete' check (status in ('pending', 'complete', 'failed')),
    initiated_by uuid references auth.users(id),
    created_at timestamptz not null default now()
);

create index import_batches_org_created_idx
    on public.import_batches (org_id, created_at desc);

-- ---------------------------------------------------------------------------
-- analysis_runs: one BVSI computation per org per day (upsert target)
-- service_risk / executive_plan / results are bounded engine-output
-- snapshots so a report can be re-rendered without re-running the engine.
-- ---------------------------------------------------------------------------
create table public.analysis_runs (
    id uuid primary key default gen_random_uuid(),
    org_id uuid not null references public.organizations(id) on delete cascade,
    run_date date not null,
    as_of_date date not null,
    bvsi_score real,
    readiness_score real,
    domain_scores jsonb not null default '{}'::jsonb,
    service_risk jsonb,
    executive_plan jsonb,
    results jsonb,
    created_by uuid references auth.users(id),
    created_at timestamptz not null default now(),
    unique (org_id, run_date)
);

create index analysis_runs_org_date_idx
    on public.analysis_runs (org_id, run_date desc);

-- ---------------------------------------------------------------------------
-- org_metric_snapshots: the trend ledger (replaces SQLite tenant_history)
-- baseline_tag distinguishes actuals from declared baselines/targets so an
-- org can compare its current run against its own declared baseline only.
-- ---------------------------------------------------------------------------
create table public.org_metric_snapshots (
    org_id uuid not null references public.organizations(id) on delete cascade,
    run_date date not null,
    baseline_tag text not null default 'actual'
        check (baseline_tag in ('actual', 'baseline', 'target')),
    bvsi_score real,
    resilience_score real,
    governance_score real,
    debt_score real,
    momentum_score real,
    created_at timestamptz not null default now(),
    primary key (org_id, run_date, baseline_tag)
);

-- ---------------------------------------------------------------------------
-- audit_log: org-scoped action trail (Phase 2+ surfaces; Phase 5 exports)
-- ---------------------------------------------------------------------------
create table public.audit_log (
    id bigint generated always as identity primary key,
    org_id uuid references public.organizations(id) on delete cascade,
    actor_id uuid references auth.users(id),
    action text not null,
    entity_type text,
    entity_id text,
    metadata jsonb not null default '{}'::jsonb,
    created_at timestamptz not null default now()
);

create index audit_log_org_created_idx
    on public.audit_log (org_id, created_at desc);

-- ---------------------------------------------------------------------------
-- RLS: membership check as a stable security-definer function (avoids RLS
-- recursion when organization_members itself is queried through policies)
-- ---------------------------------------------------------------------------
create or replace function public.is_org_member(p_org_id uuid)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
    select exists (
        select 1
        from public.organization_members m
        where m.org_id = p_org_id
          and m.user_id = auth.uid()
    );
$$;

alter table public.organizations enable row level security;
alter table public.organization_members enable row level security;
alter table public.connector_configs enable row level security;
alter table public.import_batches enable row level security;
alter table public.analysis_runs enable row level security;
alter table public.org_metric_snapshots enable row level security;
alter table public.audit_log enable row level security;

-- organization_members: members see the membership roster of their orgs.
-- Membership CHANGES (invites, role changes, removals) are Phase 2 and go
-- through guarded, role-checked RPCs; direct insert/update/delete is denied.
create policy organization_members_select on public.organization_members
    for select using (public.is_org_member(org_id));

-- organizations: read-only for members via the API in Phase 1. Settings
-- edits (Phase 2) and plan/subscription changes (Phase 4, Stripe webhook via
-- service role only) go through guarded paths — never a broad member update,
-- which would let a member self-upgrade their own plan.
create policy organizations_select on public.organizations
    for select using (public.is_org_member(id));

-- everything else: full CRUD scoped to members of the owning org
create policy connector_configs_all on public.connector_configs
    for all using (public.is_org_member(org_id))
    with check (public.is_org_member(org_id));

create policy import_batches_all on public.import_batches
    for all using (public.is_org_member(org_id))
    with check (public.is_org_member(org_id));

create policy analysis_runs_all on public.analysis_runs
    for all using (public.is_org_member(org_id))
    with check (public.is_org_member(org_id));

create policy org_metric_snapshots_all on public.org_metric_snapshots
    for all using (public.is_org_member(org_id))
    with check (public.is_org_member(org_id));

-- audit_log: members can read their org's trail; writes happen from the app
create policy audit_log_select on public.audit_log
    for select using (public.is_org_member(org_id));

create policy audit_log_insert on public.audit_log
    for insert with check (public.is_org_member(org_id));

-- ---------------------------------------------------------------------------
-- Grants: RLS decides WHICH rows; grants decide WHETHER a role may touch the
-- table at all. Anonymous (anon) gets nothing — there is no anonymous access
-- to platform data. service_role gets everything (system operations only,
-- never exposed to browsers).
-- ---------------------------------------------------------------------------
grant usage on schema public to anon, authenticated, service_role;

grant select on public.organizations to authenticated;
grant select on public.organization_members to authenticated;
grant select, insert, update, delete on public.connector_configs to authenticated;
grant select, insert, update, delete on public.import_batches to authenticated;
grant select, insert, update, delete on public.analysis_runs to authenticated;
grant select, insert, update, delete on public.org_metric_snapshots to authenticated;
grant select, insert on public.audit_log to authenticated;

grant execute on function public.is_org_member(uuid) to authenticated;

grant all on all tables in schema public to service_role;

-- ---------------------------------------------------------------------------
-- create_org_with_founder: the ONLY bootstrap path past the chicken-and-egg
-- (a user with no org cannot insert into their first org through RLS).
-- Security definer; validates slug; records founder as owner + audit entry.
-- ---------------------------------------------------------------------------
create or replace function public.create_org_with_founder(p_name text, p_slug text)
returns uuid
language plpgsql
security definer
set search_path = public
as $$
declare
    v_org_id uuid;
    v_slug text;
begin
    if auth.uid() is null then
        raise exception 'Authentication required';
    end if;

    v_slug := regexp_replace(lower(trim(p_slug)), '[^a-z0-9]+', '-', 'g');
    v_slug := trim(both '-' from v_slug);

    -- international org names may contain no latin characters; fall back to
    -- a stable generated slug rather than rejecting the org
    v_org_id := gen_random_uuid();
    if v_slug = '' then
        v_slug := 'org-' || left(v_org_id::text, 8);
    end if;

    insert into public.organizations (id, name, slug)
    values (v_org_id, trim(p_name), v_slug);

    insert into public.organization_members (org_id, user_id, role)
    values (v_org_id, auth.uid(), 'owner');

    insert into public.audit_log (org_id, actor_id, action, entity_type, entity_id)
    values (v_org_id, auth.uid(), 'org.created', 'organization', v_org_id::text);

    return v_org_id;
end;
$$;

grant execute on function public.create_org_with_founder(text, text) to authenticated;
