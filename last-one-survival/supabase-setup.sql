-- LAST ONE: Supabase database setup
-- Run this in Supabase Dashboard -> SQL Editor.
-- Never put a Supabase service_role key in browser code.

create extension if not exists pgcrypto;

create table if not exists public.game_scores (
  id uuid primary key default gen_random_uuid(),
  player_name text not null check (char_length(player_name) between 1 and 18),
  score integer not null check (score between 0 and 1000000),
  survival_seconds numeric(10,1) not null check (survival_seconds between 0 and 100000),
  created_at timestamptz not null default now()
);

create table if not exists public.page_visits (
  id bigint generated always as identity primary key,
  visitor_id uuid not null,
  visited_at timestamptz not null default now()
);

create table if not exists public.site_admins (
  user_id uuid primary key references auth.users(id) on delete cascade,
  created_at timestamptz not null default now()
);

alter table public.game_scores enable row level security;
alter table public.page_visits enable row level security;
alter table public.site_admins enable row level security;

-- Anyone can read the public top list and submit a score.
create policy "Public can read scores" on public.game_scores
  for select to anon, authenticated using (true);

create policy "Players can submit scores" on public.game_scores
  for insert to anon, authenticated
  with check (
    char_length(player_name) between 1 and 18
    and score between 0 and 1000000
    and survival_seconds between 0 and 100000
  );

-- Visitors can log a visit. Only the admin stats function can read counts.
create policy "Visitors can log visits" on public.page_visits
  for insert to anon, authenticated with check (true);

-- An admin can see their own admin membership row only.
create policy "Admins can read own membership" on public.site_admins
  for select to authenticated using (auth.uid() = user_id);

create or replace function public.get_admin_stats()
returns json
language plpgsql
security definer
set search_path = public
as $$
declare
  result json;
begin
  if not exists (select 1 from public.site_admins where user_id = auth.uid()) then
    raise exception 'Not authorized';
  end if;

  select json_build_object(
    'total_visits', (select count(*) from public.page_visits),
    'unique_browsers', (select count(distinct visitor_id) from public.page_visits),
    'total_scores', (select count(*) from public.game_scores),
    'players', (select count(distinct lower(player_name)) from public.game_scores)
  ) into result;

  return result;
end;
$$;

revoke all on function public.get_admin_stats() from public;
grant execute on function public.get_admin_stats() to authenticated;

-- After creating your admin user in Supabase Authentication -> Users,
-- copy that user's UUID and run this separately:
-- insert into public.site_admins (user_id)
-- values ('PASTE-ADMIN-USER-UUID-HERE');
