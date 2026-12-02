-- Incomplete Typeform leads, one row per lead (Sheila, Dec 2, 2026). Run once in the Supabase SQL editor (done Dec 2, 2026).
-- Filled by the daily 7am scorecards run (kit/run_direct.py --leads, saved by kit/inbound_supabase.py --leads); read by the
-- weekly and monthly setter reviews (funnel card, kit/it_funnel.py). See docs/WEEKLY-MANAGEMENT.md.
create table if not exists public.outbound_sc_leads (
  lead_id        text primary key,     -- Close lead id
  lead_name      text,
  came_in_at     timestamptz not null, -- when the lead entered the Incomplete Typeform list
  came_in_day    date not null,        -- came_in_at as a US Eastern date
  setter         text,                 -- assigned setter (Close field Incomplete Typeform User): jose, jordan, or null if unassigned
  first_dial_at  timestamptz,          -- first outbound call to the lead after it came in (any hour); null = not dialed yet
  first_dial_by  text,                 -- who made that call: jose, jordan, or other
  set_at         timestamptz,          -- first outbound set to a closer for this lead; null = not set
  set_by         text,                 -- who booked it: jose, jordan, or other
  closer         text,                 -- closer on that set
  last_run_id    text,
  updated_at     timestamptz default now()
);

create index if not exists outbound_sc_leads_came_in_day on public.outbound_sc_leads (came_in_day);
