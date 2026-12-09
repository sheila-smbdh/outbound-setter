# Intro vs Welcome setter funnel: counting and review rules

Agreed with Sheila on Dec 8, 2026, while building the Aug–Oct 2026 study. Every monthly pull applies all of them. The code in `sf/` follows these rules; per-lead calls a rule can't make by itself are saved as decisions in SMB Lab (`lab.setter_funnel_decisions`) and reused by every later build. This repo is public: no lead names, notes or cash in it.

## How to handle review

- Sheila wants to review as few leads as possible. Apply every rule on its own; never send her a case a rule already covers.
- Before sending a case to Sheila, read the lead's Close profile (activities, notes, SMS, meetings, opportunity, call recordings and transcript summaries) and settle it from there where you can. Record what you settle with `sf/decide.py`, decided by "Claude (from Close)" or "Claude (from Slack)".
- Only send what is still truly undecided: one lead per line, with the evidence (`decide.py ... --open`).

## Cohort and leads

- **Cohort:** setter call (Calendly Intro = emorg_intro, Welcome = wb_intro) scheduled in the period, ET, cancelled bookings included. A lead's month is its first booking, so a lead who rebooks across months counts once, in the first month.
- **Count people:** one lead per funnel. Calendar bookings, repeat bookings and people are shown separately.
- **Matching a booking to a lead:** the Close meeting with the same Google event id, else the same calendar, host and start time. A booking with no Close meeting is matched by the Calendly invitee email; an email on no Close lead is found by hand in Close.
- **Merged Close leads:** a booked lead that no longer exists in Close is moved to the surviving lead (found by the invitee email; the old id goes in merged_from). For duplicate leads, the one with activity is used. Older bookings that kept the merged id use a `merged_lead` decision.
- **Lead in both funnels:** each setter form counts only for the funnel whose booking came just before it; the lead counts once in each funnel.

## Setter call held

- **Held** when a 001 Pre-Discovery Call form dated from the day before the first booking to 2 days after the last has outcome 03, 05, 06, 07, 08, 09 or 14.
- **Late form:** if no form is in that window, a form filed up to 7 days after the last booking counts.
- **Also held** when EOD (call-reviewer `eod.calls`) shows the setter call (call type set, or an Intro/Welcome booking hosted by a new closer) as showed within 30 days of the last booking, even when the form says otherwise.
- **Forms that don't count:** a 001 form filed by the closer of a self-booked direct (emorg_startnow) call.
- **No form and no EOD record:** read the Close profile. A Zoom recording, a call recording, notes or messages that show the call happened (for example "great speaking with you earlier", an info package sent after the call, a closer call booked during it) = held. Otherwise not held. Ask Sheila only if truly unclear.

## Removed from the comparison (direct-to-closer)

- No held setter call, followed by a self-booked direct closer call (emorg_startnow) = direct-to-closer lead. Removed from both funnels and kept in a separate list (`removed_direct_to_closer` in setter_funnel_leads).

## Set

- Only closer calls booked after the setter call started count.
- **(a) Round robin:** booked on the S2C round robin within 30 days after the setter call.
- **(b) Closer's link:** booked 0–75 minutes after the setter call started, or within 7 days when the setter form says 03 and there is no earlier closer call. A closer call with no recorded booking page counts as a closer link. When the setter notes or Close show the setter booked the closer call later, a `set` decision lets it count within 14 days (30 days on the round robin), and a lead set on an off-calendar call can be set the same way.
- **(c) Self-set:** the person who ran the setter call (a setter, or a new closer on the setter calendar during ramp) books the lead onto their own calendar, or closes the lead, within 4 months of the setter call. A sale proves the call was held and an offer was made.
- **(d) Set but never booked:** the setter form says 03 (Discovery Call Scheduled) but the lead never booked a closer call. Counts as a set, not as booked, scheduled or held.
- **Not a set:** a self-booked direct (emorg_startnow) closer call after a held setter call. The lead stays in the funnel as held, not set.

## Closer call steps

- **Booked:** sets (a) to (c). **Scheduled:** excludes cancellations and reschedules made before the call day.
- **Held:** a showed closer call on or after the set, direct calls excluded.
- **EOD corrections:** EOD can mark a no-show as showed. A `closer_call_held` decision overrides it: with the EOD meeting id (acti_...) that call is a no-show; without one, no closer call counts as held (for example when #closer-eod or Close texts say the discovery call never took place).

## Offer

- In order: the Close 002 Discovery Call form (an offer, or price shared), a closed sale (a sale proves an offer), then a saved `offer` decision.
- To decide an open one: a 002 form timeline of In Month Closing or Next 7 days = offer; a form listing the program and price with a contract follow-up = offer; Offer Not Presented, Bad Fit or Reschedule Request = no offer; a closer form filed with no offer recorded = no offer; #closer-eod counts both ways ("No offer" or 0 offers = no). When a closer's offer count that day is used up by the other named leads, the remaining lead = no offer. A pre-call text with the price = offer. Check an EOD bot "closed" line against the 004 form; the bot can put a close on the wrong lead. If none of these settle it, read the call summary or transcript in Close before asking Sheila.

## Cash and time to close

- **Close's 004 New Sale form wins:** the first sale dated on or after the first setter booking. A `cash` decision replaces a typo (for example a cash amount with an extra zero).
- **Cash check:** every new sale is checked against the Sales Tracker (call-reviewer `public.pacing_deals`) and #cash-collected (`cash.post`). Flag amount differences only: a post a day later, or under another first name or spelling, is still a match. For each real difference look up the processor record (`cash.payment` by `cash.post.payment_id`, and `cash.refund`; payments have no buyer names, so match by amount and date) and the closer's EOD (004/006 deal list, `eod.closer_day_final`), and say what they show and the likely fix. Differences go in Sheila's review message (for Mitch); they never change the count.
- **Time to close:** two medians, setter call to sale and held closer call to sale (UTC dates of the calls). A self-set close with no closer call is left out of the closer-to-sale median.

## Reasons not set

- Held-but-not-set leads are grouped from the setter's 001 notes into the groups in `sf/common.py` (`REASONS`). No notes = "No setter notes on the form".
- A spouse, "baby boomers" or travel mentioned as background is not a timing reason; timing needs a stated blocker. Travel, a move or another life event is one group; needing a spouse, partner or family to decide is another (Sheila, Dec 8).
- A lead's group, once saved in setter_funnel_leads, is kept by every later build. New leads are grouped in the run (`reasons_new.json`).

## Where the data goes

- SMB Lab (call-reviewer project, schema `lab`; Sheila, Dec 9, 2026): `lab.setter_funnel_bookings` (one row per Calendly booking), `setter_funnel_leads` (one row per lead per funnel, refreshed every month so older months pick up later closer calls and sales), `setter_funnel_decisions` (every per-lead call, with evidence and who made it).
- The claude.ai dashboard "Intro vs Welcome setter funnel" (artifact `5bae5e47-6ade-46dc-aa5f-ceb911518ee2`): datasets `leads`, `sources`, `flags`, `cash_check`.
