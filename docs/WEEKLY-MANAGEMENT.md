# Weekly and monthly setter reviews (Sheila, Dec 2, 2026)

Management views of the inbound setters (Jose, Jordan, Dave), posted to #setter-leadership (`C0CD6QC3F08`) by Augustus (Sheila, Dec 8, 2026; `docs/AUGUSTUS.md`) as one top-level line with image replies in its thread: the setter card, then the Incomplete Typeform outbound funnel card (Sheila, Dec 2, 2026; see "Incomplete Typeform funnel card" below), and on the weekly thread only a third card, the Call Confirmation Specialist's week (Sheila, Dec 3, 2026; see "Call confirmation card" below):

| Card | When | Line | Covers | Compared with | Routine |
|---|---|---|---|---|---|
| Weekly | Mondays, 8:00am ET | "Weekly setter review: Nov 29 - Dec 5, 2026" | last week, Sun to Sat | the week before | `prompts/weekly-setter-review-routine.md` |
| Monthly | first weekday of the month, 8:00am ET | "Monthly setter review: November 2026" | last calendar month (Nov 1 - 30) | the calendar month before | `prompts/monthly-setter-review-routine.md` |

Code: `kit/weekly_mgmt.py` (`--month` for the monthly card). Approved layout: mockup v7, Dec 2, 2026. The weekly card has no month section, even on the last week of a month (Sheila, Dec 2, 2026): the month is its own card.

## Data

Supabase only, `lab.inbound_sc_days` in call-reviewer, read through the read-only query endpoint (Sheila, Dec 10, 2026; it was setter-data `public.inbound_sc_days` until then) (one row per setter per day, written by the daily inbound scorecards run: weekdays, plus Saturday and Sunday from the Monday run, Dec 3, 2026). No Close, Calendly or sheet reads. Weekly totals match the `inbound_sc_weeks` view.

## What the cards show

- **Title:** weekly "Week N of <Month> (<Mon–Fri dates>)"; monthly "Month of <Month> (<1st–last>)".
- **Metric names once at the top:** Booked calls; Scheduled calls (booked calls − day-before cancellations/reschedules); Live calls; Show rate (live ÷ scheduled); Sets (to a closer); Sets canceled (call never happened with closer). The four call tiles are blue, the two set tiles purple.
- **Team** (Dave, Jordan, Jose), with the change under each number: "+17 (+32%)", show rate in points ("+8 pts"). No change shown for Sets canceled.
- **By setter**: one row each for Jose, Jordan and Dave, same columns. Change only on Show rate and Sets.
- **New setters (Sheila, Dec 4, 2026):** Nick Lomahan and Justin Wood are in the team totals and get their own row, only when they have setter days in the period or the one before (Supabase holds their rows only for days with setter activity; Justin's are setter-link calls only, never his closer calls). They never hold the card back: ready waits for Jose, Jordan and Dave only. The team label lists whoever is shown.
- When the comparison period has no data, the tiles say so ("no October data"). Tracking started Nov 2, 2026, so the first real month comparison is December vs. November (sent Fri Jan 1, 2027).

## Weeks and months

- Weeks run Sunday to Saturday on all three cards (Sheila, Dec 3, 2026; the setter card was Monday to Friday and the call confirmation card Monday to Sunday). A week belongs to the month its Thursday falls in, for "Week N of <Month>": Nov 29 - Dec 5, 2026 is week 1 of December.
- Weekend days (Sheila, Dec 3, 2026): the Monday 7am inbound scorecards run also saves Saturday and Sunday to `inbound_sc_days` (verdict "Weekend", never judged: no card, not compliant or a miss), so any weekend calls and sets count. Weekend rows start with Sat Dec 5, 2026; earlier weekends have none (the setters took no weekend intro calls in November).
- The monthly card is the whole calendar month (every day, weekend rows included), whatever weeks those days are in.
- The monthly card goes out on the 1st when it is a weekday, otherwise on the Monday after: the month's last weekday (and any weekend after it) is only saved by the next weekday's 7am run.

## Counting

Same counting as the daily inbound cards (`docs/INBOUND-SCORECARD.md`):

- Booked, scheduled and live calls: "Booked, scheduled and live calls" there, one call per person even when Close has duplicate leads (Dec 2, 2026).
- Sets include sets whose closer call was later canceled (Dec 2, 2026). Sets canceled: the closer call was canceled and nothing was rebooked with a closer.
- A day's numbers are as of the last daily run that covered it (the one that week). A closer call canceled later doesn't change them.

## Timing

Both runs start at 8:00am ET, after the 7am inbound scorecards run. If the period's last weekday isn't in yet (Monday's run saves Friday, Saturday and Sunday together), they wait; by 11:30am ET they DM Sheila instead of posting.

## Incomplete Typeform funnel card (Sheila, Dec 2, 2026)

The second image in each thread. Layout approved Dec 2, 2026 (mockup v6, `mockups/it-funnel/`; a test render from real data for Nov 22 - 28: `mockups/it-funnel/it-funnel-real-data-test-2026-11-22.png`). Code: `kit/it_funnel.py` (`--month` for the monthly card). Data: Supabase `public.outbound_sc_leads` only (`supabase/outbound_sc_leads.sql`), one row per Incomplete Typeform lead, written by the daily 7am scorecards run (`kit/run_direct.py <D> none --leads <yesterday>`, saved by `kit/inbound_supabase.py --leads`). Never pulled from Close by the review runs.

- **Period:** weekly, Sunday to Saturday (the week before the Monday it goes out); a week belongs to the month its Thursday falls in ("Week 1 of December" = Nov 29 - Dec 5). Monthly, the whole calendar month. Both differ from the setter card's Monday to Friday on purpose: leads come in on weekends.
- **Three steps, team (Jose and Jordan):** Leads came in (every lead that entered the Incomplete Typeform list in the period, any time of day); Dialed (leads whose first outbound call was in the period, whenever they came in, any hour); Set to a closer (leads set to a closer in the period, same outbound rule as the daily Incomplete Typeform card). Each lead counts once per step. Dials and sets count when they happen (Sheila, Dec 2, 2026): a lead that comes in one week and is dialed or set the next shows on the next card, and a posted card never changes.
- **Split by setter:** each step's bar and numbers are split Jose (blue), Jordan (orange) and, once he has a lead, dial or set in the period or the one before, Nick (green; Sheila, Dec 4, 2026) by the lead's assigned setter (Close field "Incomplete Typeform User"). Only the assigned setter's own dials and sets count. A lead with no assigned setter shows as a grey "Unassigned" segment, only when there is one.
- **Rates between the steps,** shown with a "×": "43% of leads dialed (74 of 172)" and "5.4% set rate (4 of 74)". Of leads dialed = dialed ÷ came in; set rate = sets ÷ dialed, one decimal. Both are ratios of the period's counts, so a week's dialed can include leads from the week before.
- **Comparison:** team only, vs. the week (or month) before: the change in each total ("+12 (+19%)") and in each rate, in points. No comparison for the individual setters.
- **Start (Sheila, Dec 2, 2026):** cards start with the week of Sun Nov 29, 2026; a period that starts earlier gets no funnel card (`skip`). The daily run saves leads that came in from Nov 11, 2026 (the last 62 days once that is later), because an older lead can be dialed or set in a card's week; the first live run reads them back from Close. The first weekly card is Mon Dec 7, 2026 (Nov 29 - Dec 5, no comparison) and the first monthly card is Fri Jan 1, 2027 (December, no comparison). The comparison starts with the period after that.
- **Timing:** built after the setter card. Ready when today's 7am run has saved the leads (`updated_at` today). If they aren't there by 11:30am ET, the setter card is posted alone and Sheila gets one DM.

## Call confirmation card (Sheila, Dec 3, 2026)

The third image in the weekly thread only (the monthly thread doesn't get it), caption "Call Confirmation Specialist: call confirmation and call recovery". It shows Gino's last week, Sunday to Saturday, the same dates as the funnel card (Sheila, Dec 3, 2026; calls by the day they were scheduled): call confirmation (calls scheduled, how many reached his queue, worked vs. not worked, and where each worked lead ended up) and call recovery (lost calls, worked, rebooked, showed, the bonus). Approved layout: `weekly/mockup/weekly-mgmt-nov23.png` in sheila-smbdh/call-confirmation-setter.

- **Code and counting** live in sheila-smbdh/call-confirmation-setter: `weekly/plan.py` (the reads), `weekly/build.py` (lays out and renders `weekly/card.html`). The numbers are counted by that repo's nightly tracker run (`tracker/pipeline/supa.py`), not here.
- **Data:** Supabase setter-data, `call_confirm_raw_records` (source `confirm_week_sun` and `recovery_week_sun`, record_id = the week's Sunday) and `call_confirm_runs` (the latest ok run). Read only.
- **Timing:** ready when the 5:41am ET call confirmation tracker run has data through last Saturday. If it isn't by 11:30am ET, the other cards are posted without it and Sheila gets one DM.
