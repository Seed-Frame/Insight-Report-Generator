-- Run this once in Supabase: Dashboard -> SQL Editor -> New query -> paste -> Run.
-- Creates the table that tracks each user's subscription status.

create table if not exists subscriptions (
  user_id uuid primary key references auth.users(id) on delete cascade,
  stripe_customer_id text,
  stripe_subscription_id text,
  status text not null default 'inactive',  -- 'inactive' | 'active' | 'past_due' | 'canceled'
  plan text,
  updated_at timestamp with time zone default now()
);

-- Row-level security: users can read their own row. All writes happen
-- from the server using the service role key (which bypasses RLS), so
-- we don't need a write policy here.
alter table subscriptions enable row level security;

create policy "Users can view their own subscription"
  on subscriptions for select
  using (auth.uid() = user_id);
