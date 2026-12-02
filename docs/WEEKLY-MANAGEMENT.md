# Weekly setter review (Sheila, Dec 2, 2026)

A weekly management view of the inbound setters (Jose, Jordan, Dave), posted every Monday to #setter-leadership (`C0CD6QC3F08`): one top-level line, "Weekly setter review: Nov 30 - Dec 4, 2026", and the card image as a thread reply under it. Routine: `prompts/weekly-setter-review-routine.md`. Code: `kit/weekly_mgmt.py`. Approved layout: mockup v7, Dec 2, 2026.

## Data

Supabase setter-data only, `public.inbound_sc_days` (one row per setter per weekday, written by the daily inbound scorecards run). No Close, Calendly or sheet reads. The weekly totals match the `inbound_sc_weeks` view.

## What the card shows

- **Title:** "Week N of <Month> (<Mon–Fri dates>)". The card covers the week before the Monday it is sent.
- **Metric names once at the top:** Booked calls; Scheduled calls (booked calls − day-before cancellations/reschedules); Live calls; Show rate (live ÷ scheduled); Sets (to a closer); Sets canceled (call never happened with closer). The four call tiles are blue, the two set tiles purple.
- **Team** (Dave, Jordan, Jose) for the week, with the change vs. the week before under each number: "+17 (+32%)", show rate in points ("+8 pts"). No change shown for Sets canceled.
- **By setter**: one row each for Jose, Jordan and Dave, same columns. Change vs. the week before only on Show rate and Sets.
- **Month-end Monday only** (the last week of a month): one more team row, "Month of <Month> (<dates> vs. month of <previous month>)", with the month's totals and the change vs. the previous month. No change for Sets canceled. When the previous month has no data, the tiles say "no <Month> data".

## Weeks and months

- Weeks run Monday to Friday.
- A week belongs to the month its Thursday falls in. So Nov 30 - Dec 4, 2026 is week 1 of December, and December 2026 has 5 weeks (the last is Dec 28 - Jan 1).
- A month's totals are the sum of its weeks, so the month-end card is complete on the Monday it goes out. November 2026 = Nov 2 - 27.
- The first real month comparison is December vs. November 2026 (sent Mon Jan 4, 2027). Tracking started Nov 2, 2026, so October has no data.

## Counting

Same counting as the daily inbound cards (`docs/INBOUND-SCORECARD.md`):

- Booked, scheduled and live calls: "Booked, scheduled and live calls" there, one call per person even when Close has duplicate leads (Dec 2, 2026).
- Sets include sets whose closer call was later canceled (Dec 2, 2026). Sets canceled: the closer call was canceled and nothing was rebooked with a closer.
- A week's numbers are as of the last daily run that covered it (the Monday after). A closer call canceled later doesn't change that week.

## Timing

The 9am inbound scorecards run saves Friday's numbers on Monday morning. The weekly run starts at 10:17am ET; if Friday's rows aren't in yet it waits, and by 11:30am ET it DMs Sheila instead of posting.
