create table if not exists public.notaires_dashboard (id integer primary key check (id=1), data jsonb not null, updated_at timestamptz not null default now());
alter table public.notaires_dashboard enable row level security;
revoke all on public.notaires_dashboard from anon, authenticated;
create or replace function public.touch_notaires() returns trigger language plpgsql as $$ begin new.updated_at=now(); return new; end; $$;
drop trigger if exists touch_notaires on public.notaires_dashboard;
create trigger touch_notaires before update on public.notaires_dashboard for each row execute function public.touch_notaires();
