-- The money ledger behind the owner's payments email (1 Dec 2026, Amit: "Keep a running total of Stripe. Reasons why
-- people have chosen to cancel Robot Care."). Additive only. Apply through the Supabase MCP apply_migration, project
-- vxnestmhtjotidhzzqbo. Caller: the stripe edge function, with the service role.
--
-- One row per money event, written by the webhook: a kit, a renewal or a Robot Care month in (positive pence), a full
-- refund out (negative), and a Robot Care cancellation (0, with the reason given in Stripe's portal). `ref` is unique,
-- so a repeated Stripe event adds nothing and sends no second email. `real` is false for test-mode payments and for the
-- rehearsal (owner and test members paying with live keys before sales open): those never count in the totals.

create table if not exists admin.money (
  id bigint generated always as identity primary key,
  ref text not null unique,          -- pi:<payment intent> | in:<invoice> | re:<charge> | cancel:<subscription>
  kind text not null check (kind in ('kit', 'renewal', 'robot_care', 'refund', 'care_cancel')),
  amount integer not null default 0, -- pence; refunds negative
  real boolean not null,
  email text,
  detail text,                       -- plan, what was refunded, or the cancellation reason
  at timestamptz not null default now()
);
revoke all on admin.money from anon, authenticated;

-- Record one event; for a refund, p_orig names the payment it reverses (pi:...) and decides whether it was real.
-- Returns {new:false} for a repeat, else the row's realness and the running totals.
create or replace function public.stripe_money(p_ref text, p_kind text, p_amount integer, p_real boolean,
  p_email text, p_detail text, p_orig text default null) returns json
language plpgsql security definer set search_path = public, admin, pg_catalog as $$
declare r boolean := p_real; o boolean;
begin
  if p_orig is not null then
    select real into o from admin.money where ref = p_orig;
    if found then r := o; end if;
  end if;
  insert into admin.money (ref, kind, amount, real, email, detail) values (p_ref, p_kind, p_amount, r, lower(p_email), p_detail)
    on conflict (ref) do nothing;
  if not found then return json_build_object('new', false); end if;
  return (select json_build_object(
    'new', true, 'real', r,
    'gross', coalesce(sum(amount) filter (where real and amount > 0), 0),
    'payments', count(*) filter (where real and amount > 0),
    'refunded', coalesce(-sum(amount) filter (where real and amount < 0), 0),
    'refunds', count(*) filter (where real and amount < 0),
    'test_net', coalesce(sum(amount) filter (where not real), 0),
    'test_payments', count(*) filter (where not real and amount > 0),
    'kits', (select count(*) from admin.purchases where item = 'kit' and livemode and refunded_at is null),
    'care', (select count(*) from public.members where plan in ('founding', 'standard')
               and robot_care_sub_status in ('active', 'trialing', 'past_due')))
    from admin.money);
end $$;

revoke all on function public.stripe_money(text, text, integer, boolean, text, text, text) from public, anon, authenticated;
grant execute on function public.stripe_money(text, text, integer, boolean, text, text, text) to service_role;

-- What has happened so far, all of it tests: the kit payments and refunds in admin.purchases, and the owner's Robot
-- Care month on 1 Dec 2026 (paid, refunded, cancelled).
insert into admin.money (ref, kind, amount, real, email, detail, at)
  select 'pi:' || payment_intent, 'kit', amount, livemode, email,
         case when item = 'kit_duplicate' then 'second payment, sent straight back' else plan end, created_at
  from admin.purchases where payment_intent is not null
  on conflict (ref) do nothing;
insert into admin.money (ref, kind, amount, real, email, detail, at)
  select 're:backfill:' || payment_intent, 'refund', -amount, livemode, email, 'kit', refunded_at
  from admin.purchases where payment_intent is not null and refunded_at is not null
  on conflict (ref) do nothing;
insert into admin.money (ref, kind, amount, real, email, detail, at) values
  ('in:backfill:care-2026-12-01', 'robot_care', 1000, false, 'amit.bharat.patel7+live1@gmail.com', 'first month', '2026-12-01 20:53:00+00'),
  ('re:backfill:care-2026-12-01', 'refund', -1000, false, 'amit.bharat.patel7+live1@gmail.com', 'robot_care', '2026-12-01 21:19:00+00'),
  ('cancel:sub_1Uhy3MDChYYVpzBTarwWcfFt', 'care_cancel', 0, false, 'amit.bharat.patel7+live1@gmail.com', 'Other: Testing pipeline', '2026-12-01 21:14:00+00')
  on conflict (ref) do nothing;
