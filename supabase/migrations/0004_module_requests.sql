-- 0004_module_requests.sql
-- In-app module discovery → sales pipeline. Locked module pills open a
-- showcase surface; "Request this module" captures a qualified lead here
-- AND notifies sales@xentrixus.com (application layer, Resend). The DB row
-- is the source of truth; email is a notification, so a missing mail key
-- never loses a lead. Status lifecycle is system-managed (sales workflow).

create table public.module_requests (
    id uuid primary key default gen_random_uuid(),
    org_id uuid not null references public.organizations(id) on delete cascade,
    user_id uuid references auth.users(id),
    module text not null
        check (module in ('readiness', 'predict', 'assist', 'fusion', 'benchmark', 'diligence', 'automate', 'aiops')),
    note text not null default '',
    status text not null default 'new'
        check (status in ('new', 'contacted', 'closed')),
    created_at timestamptz not null default now()
);

create index module_requests_org_created_idx
    on public.module_requests (org_id, created_at desc);

alter table public.module_requests enable row level security;

-- Members can raise a request for THEIR org (user_id must be themselves);
-- they can read their org's requests (expectation setting). Status changes
-- are system-only (sales workflow), like entitlements.
create policy module_requests_select on public.module_requests
    for select using (public.is_org_member(org_id));

create policy module_requests_insert on public.module_requests
    for insert with check (
        public.is_org_member(org_id)
        and user_id = auth.uid()
    );

grant select, insert on public.module_requests to authenticated;
grant all on public.module_requests to service_role;
