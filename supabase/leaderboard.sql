-- mychessprep: the leaderboard on the Social tab (app/rating.js).
-- Paste this whole file into the Supabase SQL editor (Project → SQL Editor → New query) and press Run.
-- It is safe to run more than once. Until it has run, the Social tab shows the player, the coaches and the practice
-- rivals, and no other players.

-- One row per player who is on the board: the name it shows (the chess account the player linked, or a short id),
-- the two ratings, and when they last changed. The page writes it as the signed-in player; Settings → Show me on the
-- leaderboard, switched off, deletes it.
create table if not exists public.leaderboard (
  user_id uuid primary key references auth.users (id) on delete cascade,
  name text not null check (char_length(name) between 1 and 24),
  opening int not null default 1000 check (opening between 100 and 3500),
  ending int not null default 1000 check (ending between 100 and 3500),
  updated_at timestamptz not null default now()
);

alter table public.leaderboard enable row level security;

-- Every signed-in player reads the board; each writes and deletes only their own row. Visitors who aren't signed in get nothing.
drop policy if exists "Read the board" on public.leaderboard;
drop policy if exists "Insert own row" on public.leaderboard;
drop policy if exists "Update own row" on public.leaderboard;
drop policy if exists "Delete own row" on public.leaderboard;
create policy "Read the board" on public.leaderboard for select to authenticated using (true);
create policy "Insert own row" on public.leaderboard for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "Update own row" on public.leaderboard for update to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
create policy "Delete own row" on public.leaderboard for delete to authenticated using ((select auth.uid()) = user_id);

grant select, insert, update, delete on public.leaderboard to authenticated;
revoke all on public.leaderboard from anon;

create index if not exists leaderboard_opening on public.leaderboard (opening desc);
create index if not exists leaderboard_ending on public.leaderboard (ending desc);

-- updated_at: the same trigger function as the other tables (schema.sql; made again here, the same, so this file runs by itself)
create or replace function public.touch_updated_at() returns trigger
language plpgsql set search_path = '' as $$
begin
  new.updated_at := now();
  return new;
end;
$$;
drop trigger if exists leaderboard_touch on public.leaderboard;
create trigger leaderboard_touch before insert or update on public.leaderboard for each row execute function public.touch_updated_at();
