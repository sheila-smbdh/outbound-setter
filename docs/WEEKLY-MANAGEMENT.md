# Weekly and monthly setter reviews (Sheila, Dec 2, 2026)

Management views of the inbound setters (Jose, Jordan, Dave), posted to #setter-leadership (`C0CD6QC3F08`) as one top-level line with the card image as a thread reply under it:

| Card | When | Line | Covers | Compared with | Routine |
|---|---|---|---|---|---|
| Weekly | Mondays, 10:17am ET | "Weekly setter review: Nov 30 - Dec 4, 2026" | last week, Mon to Fri | the week before | `prompts/weekly-setter-review-routine.md` |
| Monthly | first weekday of the month, 10:17am ET | "Monthly setter review: November 2026" | last calendar month (Nov 1 - 30) | the calendar month before | `prompts/monthly-setter-review-routine.md` |

Code: `kit/weekly_mgmt.py` (`--month` for the monthly card). Approved layout: mockup v7, Dec 2, 2026. The weekly card has no month section, even on the last week of a month (Sheila, Dec 2, 2026): the month is its own card.

## Data

Supabase setter-data only, `public.inbound_sc_days` (one row per setter per weekday, written by the daily inbound scorecards run). No Close, Calendly or sheet reads. Weekly totals match the `inbound_sc_weeks` view.

## What the cards show

- **Title:** weekly "Week N of <Month> (<Mon–Fri dates>)"; monthly "Month of <Month> (<1st–last>)".
- **Metric names once at the top:** Booked calls; Scheduled calls (booked calls − day-before cancellations/reschedules); Live calls; Show rate (live ÷ scheduled); Sets (to a closer); Sets canceled (call never happened with closer). The four call tiles are blue, the two set tiles purple.
- **Team** (Dave, Jordan, Jose), with the change under each number: "+17 (+32%)", show rate in points ("+8 pts"). No change shown for Sets canceled.
- **By setter**: one row each for Jose, Jordan and Dave, same columns. Change only on Show rate and Sets.
- When the comparison period has no data, the tiles say so ("no October data"). Tracking started Nov 2, 2026, so the first real month comparison is December vs. November (sent Fri Jan 1, 2027).

## Weeks and months

- Weeks run Monday to Friday. A week belongs to the month its Thursday falls in, for "Week N of <Month>": Nov 30 - Dec 4, 2026 is week 1 of December.
- The monthly card is the whole calendar month (weekdays), whatever weeks those days are in.
- The monthly card goes out on the 1st when it is a weekday, otherwise on the Monday after: the month's last weekday is only saved by the next weekday's 9am run.

## Counting

Same counting as the daily inbound cards (`docs/INBOUND-SCORECARD.md`):

- Booked, scheduled and live calls: "Booked, scheduled and live calls" there, one call per person even when Close has duplicate leads (Dec 2, 2026).
- Sets include sets whose closer call was later canceled (Dec 2, 2026). Sets canceled: the closer call was canceled and nothing was rebooked with a closer.
- A day's numbers are as of the last daily run that covered it (the one that week). A closer call canceled later doesn't change them.

## Timing

Both runs start at 10:17am ET, after the 9am inbound scorecards run. If the last weekday's rows aren't in yet, they wait; by 11:30am ET they DM Sheila instead of posting.
