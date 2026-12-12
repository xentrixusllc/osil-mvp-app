-- 0002_org_entitlements.sql
-- Per-org module entitlements. Modules are purchased and activated per the
-- platform strategy (docs/OSIL_PLATFORM_STRATEGY.md): Core is implicit in
-- org existence; this table tracks paid modules only. Enforcement (billing
-- writes, UI gating via has_module) lands with Phases R3-R5; this migration
-- grounds the model so later work is additive only.

create table public.org_entitlements (
    org_id uuid not null references public.organizations(id) on delete cascade,
    module text not null
        check (module in ('readiness', 'predict', 'assist', 'fusion', 'benchmark', 'diligence', 'automate', 'aiops')),
    status text not null default 'active'
        check (status in ('active', 'trial', 'suspended')),
    source text not null default 'manual'
        check (source in ('manual', 'stripe')),
    stripe_subscription_item_id text,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now(),
    primary key (org_id, module)
);

create index org_entitlements_module_idx
    on public.org_entitlements (module);

-- Entitlements are BUY-side facts: members may read their org's row (drives
-- module surfacing in the UI); granting/revoking is system-only (Stripe
-- webhook via service role, or operator manual insert). Members can never
-- self-grant a module — same discipline as plan changes in 0001.
alter table public.org_entitlements enable row level security;

create policy org_entitlements_select on public.org_entitlements
    for select using (public.is_org_member(org_id));

grant select on public.org_entitlements to authenticated;
grant all on public.org_entitlements to service_role;

-- Single source of truth for "does this org have this module". Security
-- definer so module surfaces can check without RLS recursion.
create or replace function public.has_module(p_org_id uuid, p_module text)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
    select exists (
        select 1
        from public.org_entitlements e
        where e.org_id = p_org_id
          and e.module = p_module
          and e.status in ('active', 'trial')
    );
$$;

grant execute on function public.has_module(uuid, text) to authenticated;
