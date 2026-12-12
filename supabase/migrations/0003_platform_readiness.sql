-- 0003_platform_readiness.sql
-- Platform-readiness foundation, baked before the first production project
-- is created (2026-12-11). Everything here is additive to 0001/0002 and
-- reflects the vetted risk/considerations review: methodology versioning,
-- data lifecycle, async jobs, internationalization core, partner/MSP mode,
-- billing metering + webhook idempotency, connector write-back scoping,
-- benchmark consent, and future API keys.

-- ---------------------------------------------------------------------------
-- organizations: internationalization, lifecycle, partner mode, consent
-- ---------------------------------------------------------------------------
alter table public.organizations
    add column kind text not null default 'customer'
        check (kind in ('customer', 'partner')),
    add column partner_id uuid references public.organizations(id) on delete set null,
    add column industry text,
    add column locale text not null default 'en-US',
    add column timezone text not null default 'UTC',
    add column currency char(3) not null default 'USD',
    add column benchmark_opt_in boolean not null default false,
    add column data_retention_months integer not null default 36
        check (data_retention_months >= 1),
    add column canceled_at timestamptz,
    add column terms_version text,
    add column terms_accepted_at timestamptz,
    add column contract_ref text,
    add column contract_signed_at timestamptz,
    add column wholesale_tier text;

comment on column public.organizations.kind is
    'customer = end org; partner = MSP/SI managing customer orgs (see partner_id)';
comment on column public.organizations.timezone is
    'IANA zone; drives monthly ledger boundaries and report generation';
comment on column public.organizations.data_retention_months is
    'raw import batches purged after this many months per org tier/contract';
comment on column public.organizations.benchmark_opt_in is
    'explicit consent for anonymized cross-industry benchmarking (Benchmark module)';
comment on column public.organizations.contract_ref is
    'MSA/partner-agreement reference; ties the tenant to a signed contract (audit + enforcement)';
comment on column public.organizations.contract_signed_at is
    'when the governing contract was executed';
comment on column public.organizations.wholesale_tier is
    'partner wholesale tier per the partner agreement (taxonomy defined contractually; text, not enum, while the program names settle)';

-- ---------------------------------------------------------------------------
-- organization_members: partner role + per-member preferences
-- ---------------------------------------------------------------------------
alter table public.organization_members
    drop constraint organization_members_role_check;
alter table public.organization_members
    add constraint organization_members_role_check
        check (role in ('owner', 'admin', 'analyst', 'viewer', 'partner'));
alter table public.organization_members
    add column settings jsonb not null default '{}'::jsonb;

-- ---------------------------------------------------------------------------
-- methodology_versions: registry of scoring-model versions, so a historical
-- score always carries its methodology (credit-rating discipline). Created
-- before analysis_runs gains its FK.
-- ---------------------------------------------------------------------------
create table public.methodology_versions (
    version text primary key,
    notes text not null default '',
    active boolean not null default true,
    created_at timestamptz not null default now()
);

-- ---------------------------------------------------------------------------
-- analysis_runs + snapshots: methodology versioning + async job lifecycle
-- ---------------------------------------------------------------------------
alter table public.analysis_runs
    add column methodology_version text not null default 'bvsi-1.0'
        references public.methodology_versions(version),
    add column queued_at timestamptz not null default now(),
    add column started_at timestamptz,
    add column finished_at timestamptz,
    add column error_message text;

alter table public.org_metric_snapshots
    add column methodology_version text not null default 'bvsi-1.0';

-- ---------------------------------------------------------------------------
-- import_batches: raw-record storage pointer, integrity, job timing
-- ---------------------------------------------------------------------------
alter table public.import_batches
    add column storage_path text,
    add column checksum text,
    add column started_at timestamptz,
    add column finished_at timestamptz,
    add column error_message text;

comment on column public.import_batches.storage_path is
    'Supabase Storage (or external) location of the batch payload; DB keeps metadata only';

-- ---------------------------------------------------------------------------
-- connector_configs: read vs scoped write-back (AIOps gate 2+ readiness)
-- ---------------------------------------------------------------------------
alter table public.connector_configs
    add column scope text not null default 'read'
        check (scope in ('read', 'read_write')),
    add column allowed_actions jsonb not null default '[]'::jsonb;

comment on column public.connector_configs.allowed_actions is
    'Allowlisted actions OSIL may execute through this connector (audit-logged)';

-- ---------------------------------------------------------------------------
-- stripe_events: webhook idempotency sink (Phase 4 billing)
-- ---------------------------------------------------------------------------
create table public.stripe_events (
    event_id text primary key,
    type text not null,
    processed_at timestamptz not null default now(),
    created_at timestamptz not null default now()
);

-- ---------------------------------------------------------------------------
-- usage_counters: per-org ingestion metering (volume-tier billing)
-- ---------------------------------------------------------------------------
create table public.usage_counters (
    org_id uuid not null references public.organizations(id) on delete cascade,
    period_month date not null,
    dataset text not null
        check (dataset in ('incidents', 'changes', 'problems', 'requests', 'telemetry')),
    record_count integer not null default 0 check (record_count >= 0),
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now(),
    primary key (org_id, period_month, dataset)
);

-- ---------------------------------------------------------------------------
-- org_api_keys: future public API (Phase 5 enterprise), hashed + scoped
-- ---------------------------------------------------------------------------
create table public.org_api_keys (
    id uuid primary key default gen_random_uuid(),
    org_id uuid not null references public.organizations(id) on delete cascade,
    name text not null default '',
    key_hash text not null unique,
    scopes text[] not null default '{read}',
    created_at timestamptz not null default now(),
    revoked_at timestamptz
);

-- ---------------------------------------------------------------------------
-- RLS + grants (same discipline as 0001/0002)
-- ---------------------------------------------------------------------------
alter table public.methodology_versions enable row level security;
alter table public.stripe_events enable row level security;
alter table public.usage_counters enable row level security;
alter table public.org_api_keys enable row level security;

-- methodology_versions: global reference data, read-only for members
create policy methodology_versions_select on public.methodology_versions
    for select using (true);

-- stripe_events: system-only sink; no member access at all
-- usage_counters: members read their org's metering; writes are system-only
create policy usage_counters_select on public.usage_counters
    for select using (public.is_org_member(org_id));

-- org_api_keys: members read their org's keys (management UI later); writes system-only
create policy org_api_keys_select on public.org_api_keys
    for select using (public.is_org_member(org_id));

grant select on public.methodology_versions to authenticated;
grant select on public.usage_counters to authenticated;
grant select on public.org_api_keys to authenticated;

grant all on all tables in schema public to service_role;

-- Seed the initial methodology version so the analysis_runs default FK is
-- satisfied from the very first insert.
insert into public.methodology_versions (version, notes)
values ('bvsi-1.0', 'Initial OSIL scoring methodology');
