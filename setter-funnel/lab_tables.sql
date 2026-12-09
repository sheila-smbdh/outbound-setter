-- SMB Lab tables for the Intro vs Welcome setter funnel (Sheila, Dec 9, 2026).
-- Same columns and keys as the setter-data public.setter_funnel_* tables they replace.
-- Created once, with Sheila's approval; the monthly run never runs DDL.

create table if not exists lab.setter_funnel_bookings (
  booking_uri text primary key,
  funnel text not null,
  lead_id text not null,
  merged_from text,
  lead_name text,
  host text,
  status text,
  start_time timestamptz,
  booked_at timestamptz,
  canceled_by text,
  canceled_at timestamptz,
  google_event_id text,
  close_meeting_status text,
  pulled_on date not null
);

create table if not exists lab.setter_funnel_decisions (
  decision_id text primary key,
  lead_id text not null,
  funnel text,
  lead_name text,
  decision_type text not null,
  decision text not null,
  evidence text,
  decided_by text,
  decided_on date,
  status text not null
);

create table if not exists lab.setter_funnel_leads (
  funnel text not null,
  lead_id text not null,
  lead_name text,
  setter_call_date date not null,
  bookings integer,
  canceled_bookings integer,
  only_canceled boolean,
  setter_host text,
  held boolean,
  setter text,
  setter_outcome text,
  lead_quality text,
  no_setter_form boolean,
  is_set boolean,
  closer_booked boolean,
  set_how text,
  closer_scheduled boolean,
  closer_held boolean,
  closer text,
  closer_call_date date,
  offer text,
  offer_source text,
  sale_date date,
  cash numeric,
  contract numeric,
  days_setter_to_sale numeric,
  days_closer_to_sale numeric,
  no_set_reason text,
  setter_note text,
  removed_direct_to_closer boolean not null default false,
  pulled_on date not null,
  primary key (funnel, lead_id)
);
