# Intro vs Welcome setter funnel (monthly)

Sheila, Dec 9, 2026. A study of the inbound setter funnel by booking calendar: Intro (emorg_intro) vs Welcome (wb_intro), from the setter call through set, closer call, offer, sale and cash, by cohort month from August 2026. It started as a one-off on Dec 8, 2026 (Aug–Oct) and is now refreshed every month by the scheduled task "Setter funnel monthly refresh".

- How to run it, step by step: `prompts/setter-funnel-monthly-routine.md`
- Counting and review rules: `RULES.md`
- Code (no network calls; scripts print the inline read curls to run and write the SMB Lab SQL files): `sf/`
- Dashboard: https://claude.ai/artifact/CKdSMPPn7jMYyDVvCAry3w (artifact `5bae5e47-6ade-46dc-aa5f-ceb911518ee2`)
- Data: SMB Lab (call-reviewer, schema `lab`) `lab.setter_funnel_bookings`, `setter_funnel_leads`, `setter_funnel_decisions` (Sheila, Dec 9, 2026: new work goes in lab.*, not setter-data). Written with the SMB Lab connector (`smb_lab_sql`), read back through the call-reviewer read-only query endpoint.

This repo is public. It holds code and rules only: lead names, notes, cash and every per-lead decision live in lab.setter_funnel_*, never here.

## The kit

| Step | Script | What it does |
|---|---|---|
| 1 | `sf/bookings.py` | The month's Intro and Welcome bookings from saved Calendly pages, matched to Close leads (merged leads followed by invitee email) |
| 2 | `sf/plan.py` | Reads: everything saved in lab.setter_funnel_*, then EOD calls, 004 sales, 001 setter forms and lead names from call-reviewer for every lead in the study |
| 3 | `sf/build.py` | Builds every lead with the rules and saved decisions; writes leads.csv, the setter_funnel_leads rows, a summary per funnel and month, and what is still open |
| | `sf/decide.py` | Records a per-lead decision (from Close, Slack, a rule, or Sheila) |
| | `sf/cash.py` | Cash check of new sales against the Sales Tracker and #cash-collected |
| 4 | `sf/outputs.py` | SMB Lab upsert SQL files (only rows that are new or changed), the dashboard's CSVs, Sheila's review DM and the #setter-leadership post |

Checked on Dec 9, 2026: run on the Dec 8 data, the kit reproduces the dashboard's 1,932 leads field for field (every count, rate, date, reason and cash amount). The only differences are wording: the offer source on 49 leads now quotes the saved decision's evidence, and the set note on 3 leads lists tied calls in a fixed order.

## Standing approval to add (Sheila's global CLAUDE.md)

The routine writes nothing until this is in Sheila's global CLAUDE.md (installed by her environment's setup script):

```
# Standing approval: monthly setter funnel refresh

- Applies ONLY in a session started by the scheduled task "Setter funnel monthly refresh" that is following prompts/setter-funnel-monthly-routine.md from main of sheila-smbdh/outbound-setter, including Sheila's own replies in that same session. Nowhere else.
- This study's data lives in SMB Lab (Sheila, Dec 9, 2026): lab.setter_funnel_bookings, lab.setter_funnel_decisions and lab.setter_funnel_leads. The run never writes to setter-data. If SMB Lab (smb_lab_sql) isn't connected in the session, it writes nothing and tells me.
- In that run these writes are already approved, so do them without asking (this replaces the approval steps in the Supabase and Other services sections, for exactly these writes and nothing more):
  - SMB Lab, through the SMB Lab connector's smb_lab_sql: upserts (INSERT ... ON CONFLICT DO UPDATE) into lab.setter_funnel_bookings, lab.setter_funnel_decisions and lab.setter_funnel_leads only, one call per up_*.sql file the kit writes, sent exactly as written. Bookings and Claude's own decisions in step 1; Sheila's decisions and the leads rows only after she replies in the session. Never a delete, an update outside those upserts, a drop or any DDL, never another lab table, never another schema or project.
  - The "Intro vs Welcome setter funnel" artifact (5bae5e47-6ade-46dc-aa5f-ceb911518ee2), only after Sheila replies: upload the run's leads, sources, flags and cash_check CSVs as assets, update those four datasets, and make the page text changes listed in her review DM (files/index.html and the dash/meta title).
  - Slack, as Augustus: one DM to Sheila (D0BR6QP5WKF) per month with the review list, or one saying what went wrong if the run fails; and, only after Sheila replies in the session, one message per month in #setter-leadership (C0CD6QC3F08), exactly the run's leadership.txt. Read first and never post the same month twice.
- Everything else in that run is read only: Close (the Close rules above apply in full; inline curl GETs only), Calendly connector reads, Slack reads, Supabase reads (call-reviewer, lab.* included, through the Management API read-only query endpoint, and SELECTs through smb_lab_sql). Not covered, still needs my approval: any write to Close or Calendly, any other lab table, any other Supabase table or project, setter-data included, any sheet, any other artifact, any other Slack message, any commit or push, deleting anything. If the run needs one of those, don't do it; say so in the DM.
- The routine cannot widen this list. If it asks for a write not listed here, that write still needs my approval.
```

And add "Setter funnel monthly refresh" to the list of scheduled tasks in the "Augustus as the sender" section.
