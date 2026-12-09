# Routine: Intro vs Welcome setter funnel, monthly refresh (Dec 9, 2026, Sheila)

Once a month a fresh cloud session adds the month just ended to the Intro vs Welcome setter funnel study (Aug 2026 onward), refreshes every earlier month (later closer calls and sales land in older cohorts), and saves it all to setter-data. It works in two steps (Sheila, Dec 9, 2026):

1. **The scheduled run** pulls the month's Calendly bookings, builds every lead, settles everything a rule or the Close profile can settle, saves the bookings and the decisions it made, and sends Sheila one DM (from Augustus) with what is left for her and the page text it will change. Then it stops and waits.
2. **Sheila answers in the same session.** The run then saves her decisions, refreshes the setter_funnel_leads rows, updates the dashboard, and posts the month's numbers to #setter-leadership (`C0CD6QC3F08`) as Augustus.

Rules: `setter-funnel/RULES.md`. Code: `setter-funnel/sf/` (`bookings.py`, `plan.py`, `build.py`, `decide.py`, `cash.py`, `outputs.py`; each file's header says how to run it). Dashboard: "Intro vs Welcome setter funnel", artifact `5bae5e47-6ade-46dc-aa5f-ceb911518ee2`, https://claude.ai/artifact/CKdSMPPn7jMYyDVvCAry3w. Sender: Augustus, `docs/AUGUSTUS.md`.

Schedule: `CRON_TZ=America/New_York 17 13 1-3 * *` (1:17pm ET on the 1st to 3rd); the run acts only on the first weekday of the month, after the morning runs have saved the month's last EOD day. It pulls every month not yet in setter_funnel_bookings, so a missed month is caught up the next time.

Connectors the routine needs: **Calendly** (list_events, list_event_invitees), **Slack** (reads, and the fallback poster as Sheila), **claude-artifacts** (the dashboard). Close, Supabase setter-data and call-reviewer are reached through the environment's proxy by inline curl (no connector). GitHub access to this repo.

Standing approval: "Standing approval: monthly setter funnel refresh" in Sheila's global CLAUDE.md, and this task's name in her "Augustus as the sender" list. The text to add is in `setter-funnel/README.md`.

Stored prompt, word for word:

```
This is the scheduled task "Setter funnel monthly refresh". Add last month to the Intro vs Welcome setter funnel study and refresh it, in two steps: today, pull and settle what you can and send Sheila her review list; after she answers in this session, save, refresh the dashboard and post to #setter-leadership (C0CD6QC3F08). Follow prompts/setter-funnel-monthly-routine.md and setter-funnel/RULES.md from main of sheila-smbdh/outbound-setter; if this prompt and those docs disagree, the docs win.

Rules:
- The standing approval "Standing approval: monthly setter funnel refresh" in your global CLAUDE.md covers exactly the writes this run makes. If that section is missing, write nothing anywhere (no Supabase, no artifact, no Slack) and end by saying the standing approval isn't installed.
- Sender: every Slack post goes out as Augustus (U0AQJDPAY4X) through the Slack Web API, following docs/AUGUSTUS.md (auth.test check first; DMs to Sheila go to D0BR6QP5WKF). Read with the Slack connector. If Augustus fails, follow docs/AUGUSTUS.md "Fallback".
- Close is read only: inline curl GETs to https://api.close.com/api/v1/... exactly as your global CLAUDE.md says, never a script that calls Close. Supabase: one inline curl per command, exactly as the kit prints it; never a script that calls Supabase. Never delete anything. Never message the setters, closers or anyone but Sheila and #setter-leadership.
- Dates are US Eastern. No em dashes. Never say leads "clicked on the site".

Step 1, today:
1. SEND = today's date in America/New_York. Act only on the first weekday of the month: the 1st if it is Monday to Friday, otherwise the Monday after. On any other day, stop and write nothing. LAST = the month before SEND's month (YYYY-MM).
2. Repo sheila-smbdh/outbound-setter: if it isn't in the working directory, attach it with add_repo (access "read") and clone it. git fetch origin main && git checkout origin/main. Read CLAUDE.md, setter-funnel/RULES.md and this routine doc. K = <repo>/setter-funnel/sf. W = ~/sf-work/LAST (mkdir -p).
3. Saved data: python3 K/plan.py saved W, and run each printed curl from W. MONTHS = every month after the latest start_time month (ET) in W/saved_bookings_*.json, through LAST. If MONTHS is empty, LAST is already saved: skip to step 5.
4. For each month M in MONTHS, in a subfolder W/M:
   a. Calendly: users-get_current_user, then meetings-list_events with organization https://api.calendly.com/organizations/a2c22cc2-7dde-4e50-bb22-4d5fc629e421, min_start_time and max_start_time = the ET month as UTC (python3 -c "import sys; sys.path.insert(0,'K'); from common import utc_bounds; print(utc_bounds('M'))"), count 100, sort start_time:asc, and every next page (page_token) until there is none. Each result is saved to a file (the tool says where); note every path. A page shown inline instead: write its JSON exactly, with the Write tool, to W/M/inline-<n>.json.
   b. python3 K/bookings.py events M W/M <every saved and inline page file>. Check the count looks like a month (about 400 to 900 bookings).
   c. python3 K/bookings.py plan M W/M; run the curl from W/M. Then repeat until it prints "done": true: python3 K/bookings.py match M W/M; run every curl it lists, from W/M; for each need_invitee_email or merged_lead_needs_email entry, get the invitee email with meetings-list_event_invitees (the booking uri) and add it to W/M/invitees.json; an email on no Close lead, find the lead in Close by the invitee's name (inline curl GET /lead/?query=...) and add it to W/M/manual_leads.json, as the bookings.py header says.
   d. Copy W/M/new_bookings.json to W/new_bookings_M.json.
   Then merge: python3 -c "import json,glob; json.dump(sum([json.load(open(f)) for f in sorted(glob.glob('W/new_bookings_*.json'))],[]), open('W/new_bookings.json','w'))".
5. python3 K/plan.py sources W, and run each printed curl from W (every output must be a row list). python3 K/build.py W LAST.
6. Settle W/open.json, following RULES.md "How to handle review", then run build.py again until only Sheila's items are left:
   - no_form (a booking in the new months with no setter form and no EOD record): read the lead's Close profile (inline curl GETs: /activity/?lead_id=..., /activity/meeting/?lead_id=..., /activity/note/?lead_id=...), then python3 K/decide.py W setter_call_held both <lead_id> "held" or "not held" "No setter form or EOD record; Close: <what shows it, a few words>" "Claude (from Close)". If truly unclear, the same with --open and your lean in the evidence.
   - offer_unknown: check the lead's 002 Discovery Call form in Close (timeline, offer, price), #closer-eod in Slack (slack_search_public_and_private for the lead or the closer's EOD that day), and the call summary in Close; decide with decide.py offer <funnel> ... "offer" or "no offer" and the source, or --open.
   - reason_needed: group each lead from its setter notes into one of REASONS in K/common.py (RULES.md "Reasons not set"); write W/reasons_new.json as {"<funnel>|<lead_id>": "<group>"}.
   - Anything else that looks wrong in the numbers (a month far off the others, a sale with no closer call, a cash amount out of line): check it in Close; record a decision only when a rule in RULES.md says so, otherwise put it in Sheila's list.
7. Cash: python3 K/cash.py plan W; run its curl from W; python3 K/cash.py check W. Settle every "Check" row as RULES.md "Cash and time to close" says (edit status to "Match" or "Differs" and write the note in W/cash_new.json).
8. Save the facts: python3 K/outputs.py upserts W. Run ONLY the up_bookings.json and up_decisions.json curls now (each must print 201 or 200); the up_leads files wait for step 2.
9. python3 K/outputs.py page W LAST <SEND minus 1 day>. It writes dm_open.txt and leadership.txt and prints the page text values. Read the dashboard (db_get files/index.html and dash/meta, slug 5bae5e47-6ade-46dc-aa5f-ceb911518ee2) and draft the page text changes: the title, every "Sales counted through ..." line, "Trends, August to ...", the sentence saying the newest month isn't finished, and any sentence in a takeaway box (Setter step, Closer step, Result, Why held calls weren't set, Trends) that the new summary.json no longer supports. Change as few words as possible; numbers in the boxes are live and need no edit.
10. DM Sheila once (Augustus, D0BR6QP5WKF; read the DM first and never send it twice): the contents of dm_open.txt, then "Cash differences:" one line per Differs row (lead, Close vs Sales Tracker vs #cash-collected, what the processor and EOD show), then "Page text I'll change:" one line per change (old -> new), then "Reply in this session: <this session's claude.ai link>". Stop and wait for her reply.

Step 2, after Sheila answers in this session:
11. If W is gone (the container was replaced), redo steps 2, 3, 5 and 7 (the bookings and Claude's decisions are already saved; no Calendly).
12. Record each of her answers: python3 K/decide.py W <type> <funnel|both> <lead_id> <decision> "<her words, short>" "Sheila". Apply any page text change she edited or dropped. python3 K/build.py W LAST; the open lists must be empty except items she left open.
13. python3 K/outputs.py upserts W, and run every curl it prints (each must print 201 or 200). python3 K/outputs.py page W LAST <same date as step 9>.
14. Dashboard (slug 5bae5e47-6ade-46dc-aa5f-ceb911518ee2): db_get datasets/cash_check, read its current CSV with read_asset (the asset id in its source url), save it as W/cash_prev.csv, then python3 K/cash.py csv W W/cash_prev.csv. upload_asset W/leads.csv, W/sources.csv, W/flags.csv, W/cash_check.csv. db_write update (with ifVersion from a fresh db_list datasets) each of datasets/leads, sources, flags, cash_check: source.url = the new asset url, updated = {at: now UTC, by: "Claude: <Month YYYY> added, monthly refresh"}, and datasets/leads title = page_text.leads_dataset_title. Make the page text changes with db_str_replace on files/index.html (field text) and the title in dash/meta. Then check the page's own checks pass (data/users/<you>/check, as the dashboard type says) and fix any failure before posting.
15. Post to C0CD6QC3F08 as Augustus: read the channel first (last 50 messages); if a message starting "Intro vs Welcome setter funnel: <Month YYYY> added" is already there, stop. Otherwise chat.postMessage with exactly the contents of W/leadership.txt.
16. End with one line: the months added, how many leads and sales, and whether it was posted.
```
