# Inbound setter scorecards: data sources (Sheila, Nov 20, 2026)

Approved layouts: `mockups/inbound-scorecards/` (v7). Built Nov 20, 2026. Delivery: the routine in `prompts/inbound-scorecards-routine.md` (weekdays 7am ET from Dec 3, 2026, 9am before; inbound cards to #setter-sync `C095GLLCU2U`, posted as Jay from Dec 3, 2026 through his Composio Slack connection (Sheila, Dec 2, 2026; as Sheila before), Jose's outbound card to Sheila's own DM `D0BLE68V517` from Dec 3, 2026, `C0C9VANP6QN` before), created paused; Messi's two reports were fixed Nov 23, 2026, and Sheila turns the routine on.

## Files

| File | What it does |
|---|---|
| `kit/inbound.py` | Inbound sets, handoff steps, the week's verdicts and the table rows (`run_inbound`). Runs after `bali_metrics.py`, `bali_cover.py`, `bali_show.py` |
| `kit/run_inbound.py` | `python3 run_inbound.py <D> jose jordan dave --flags ../flags --out <dir>` writes `inbound-<key>.json` (GET only, same Close access as `run_direct.py`) |
| `kit/inbound_build.py`, `kit/inbound.css` | Render `inbound-<key>.json` to `inbound-<key>-<D>.png` |
| `flags/<D>.json` | Messi's price and booking results for a day, written by the routine from Slack (format in `kit/inbound.py`) |
| `kit/inbound_draw.py` | Merge the run into the tracker tabs: `python3 inbound_draw.py <days.json> <weeks.json> <inbound-*.json> --out <dir>` writes the Sheets `values:batchUpdate` body |
| `kit/inbound_supabase.py` | Supabase rows for a run: one JSON file per table plus the curl upsert for each |
| `kit/inbound_corrections.json` | One-off fixes Sheila or Jay approved in a card thread |
| `supabase/inbound_scorecards.sql` | The table definitions (setter-data, where they lived until Dec 10, 2026; the same tables now live in lab.*) |
| `kit/lab.py` | SMB Lab helpers: the upsert .sql files and the read-only query commands |
| `jose_it`, `jordan_it` in `SETTERS` (`kit/bali_show.py`) | Jose's and Jordan's Incomplete Typeform outbound cards: `python3 run_direct.py <D> jose_it jordan_it`, then `build.py` (labels in `CARDS`, `kit/build.py`) |

## Cards

| Card | Who | KPIs | Draw |
|---|---|---|---|
| Inbound | Jose Rodriguez, Jordan Kempster | 1 handoff steps 100%, 2 no price, 3 no direct-to-closer booking | Yes, weekly; a compliant day needs all 3 |
| Inbound | Nick Lomahan, Justin Wood (Dec 4, 2026; only on days with setter activity, see "New setters") | Same 3 KPIs | No draw |
| Inbound | Dave (David Martin, Close user `user_sByZkVjk2If3ioL4CC26O5JmTWuzzKzDEjr9fzZHJ26`) | Same 3 KPIs | No draw. **No card posted from Dec 1, 2026** (see below) |
| Incomplete Typeform outbound | Jose; Jordan from the Dec 3, 2026 run (Sheila, Dec 2, 2026) | Same tiles as the Welcome Series v5 card | Tracked only, no effect on KPIs or the draw |

## New setters: Nick Lomahan and Justin Wood (Sheila, Dec 4, 2026)

| | Nick Lomahan | Justin Wood |
|---|---|---|
| Role | New inbound setter; will also dial Incomplete Typeform leads | New closer, setting for a week or two in training |
| Close user | Not in Close yet (Dec 4): found by email `nicholas@smbdealhunter.xyz` on each run | `user_iZ0tRsvyofbEwrVF0eFOW3fmFAgGNry2FNfiysFTpYN`, also added to `CLOSERS` |
| Slack (time off) | `U0CPCJGN22G` | `U0CMMQMSQMR` |
| Card starts | His first activity in Close (a call on his calendar, a dial or a text), from Nov 29, 2026 | His first call on a setter link |
| After that | A regular setter: a card every weekday ("No calls", "Day off" as for Jose and Jordan) | A card only on days with setter activity: a setter-link call that day, a set made, or a handoff step due. Other days are not judged, not saved and show "-" in the week. When he only takes closer calls his card stops on its own |
| What counts | Every meeting on his calendar, like Jose and Jordan | Only meetings booked on the two setter links (below) |
| Incomplete Typeform | `nick_it` card to Sheila's DM once he dials those leads; no-dials line only once leads are assigned to him; in the funnel card once he has leads | None |
| Draw | No | No |

- **Setter links vs. closer links** (Sheila's "Calendly Links - Volv" sheet, `1dwAuX4X9oLn8xntUrKURNn49_Xscl3txfF2ODdiw9bg`). Close keeps the Calendly event name in the meeting note ("Event Name"), which is how a setter call is told from a closer call (`SETTER_EVENTS`, `event_name()` in `kit/inbound.py`):
  - Setter links (count): `emorg_intro` "Intro Call With SMB Deal Hunter Pro" (Intro Call Unqualified Apps to Setter) and `wb_intro` "Welcome Call with SMB Deal Hunter Pro" (Welcome Call from Newsletter to Setter).
  - Closer links (never count): `emorg_startnow` "Discovery Call with SMB Deal Hunter Pro", `sdrs_c2_startnow` "... - S2C", `sdrb_c2_startnow` "... - O2C", and anything else on his calendar (personal links, follow-ups).
  - Justin's own closer meetings are never one of his sets. His closer call data is in the call reviewer project, not here.
- Not in Close, or no activity yet: `run_inbound.py` prints verdict "inactive" with the reason; no card, no line, no Supabase rows.
- Messi: from Dec 31, 2026 (Sheila) Nick's price and booking come from Messi's checks like Jose's and Jordan's: Messi's price posts name Nick, and Messi confirmed on Dec 29 that Nick's bookings are checked since Dec 8. Justin's still show "not checked" (`messi=False` in `IN_SETTERS`), never green, until Messi confirms covering Justin's bookings; any Messi alert that names Justin still counts. Then remove `messi=False`.
- Checked Dec 4, 2026 on Yobani Mendoza (a closer who also takes setter-link calls) standing in for Justin: Nov 30 counted 9 people booked on the setter links (Dinesh booked twice, counted once), his Discovery Call and his personal "Intro with Yobani" link left out; Dec 1 and Dec 2, 2 each. Matches Close.

Dave (Sheila, Dec 2, 2026): from the Dec 1, 2026 card on, Dave gets no inbound card and no day-off line in #setter-sync. The routine still runs `run_inbound.py` for him and saves his days to Supabase, so his history continues; it does not render or post his card. Jay and Sheila agreed this Dec 1, 2026.

Jose's and Jordan's outbound cards go to Sheila's own DM (`D0BLE68V517`; from Dec 8, 2026, Sheila, they come from Augustus in Augustus's DM with her, `D0BR6QP5WKF`, see `docs/AUGUSTUS.md`), not the outbound channel (Sheila, Dec 2, 2026, from the Dec 3 run; Jordan's card starts that day). A setter with no Incomplete Typeform dials on the day: no card; the routine sends Sheila one plain line in that DM instead, "No Incomplete Typeform outbound dials were made by Jordan on Tuesday, Nov 24." (Nov 25 to Dec 2, 2026 this went to C0C9VANP6QN tagging Jose, Jay and Sheila.) When Jose or Jordan took the day off, their day-off line goes to that DM instead. Nothing goes to C0C9VANP6QN.

## Top tiles (inbound cards)

- **Inbound sets to a closer today / this week:** inbound sets only. Jose's and Jordan's Incomplete Typeform sets stay on their outbound cards (Jordan's from the Dec 3, 2026 run, Sheila, Dec 2, 2026).
- **Closes / outbound sets since Oct 20** (Jose and Jordan only): every outbound set since they started outbound on Oct 20, Welcome Series and Incomplete Typeform (since Nov 11). A is the closes from those sets.

## Booked, scheduled and live calls (Sheila, Nov 23, 2026)

Three blue tiles under the sets tiles on every inbound card (Jose, Jordan; Dave's are in Supabase only from Dec 1, 2026). Tracked only: no target, no green or red. Counted for the card's day, one per lead, from every call on the setter's own calendar (intro calls and the setter's follow-ups). `call_counts()` in `kit/inbound.py`.

- **Booked:** every lead with a call on the setter's calendar starting that day, canceled or not. A rebooked call counts again on its new day.
- **Scheduled:** booked, minus:
  - calls canceled or asked to be rescheduled **before the call day**;
  - reschedules asked **on the call day before the start time**.
  - A cancel on the call day, or a reschedule asked after the start time, stays in: it is a no-show.
  - A reschedule is: the call canceled with a new call booked for the same lead within 30 minutes; a new call with the setter booked before the old one's start; or a text or email from the lead asking to move it ("reschedule", "push to Monday", "another time", ...). A cancel is: canceled with nothing rebooked, or a message saying they can't make it or want to cancel. Calendly's own emails and quoted earlier messages are skipped. Close keeps no cancel time, so a canceled call's last update stands for it.
- **Live:** the lead joined the Zoom. A live call always counts as scheduled.
- **Zoom data Close missed (Sheila, Dec 9, 2026).** Close keeps one Zoom session per meeting, with who joined. When the setter opens the room, leaves and opens it again, Close can keep only the first, empty session and never pick up the real call (Faizan Hashmani, Nick, Dec 8: Close shows a 17-second session with Nick alone; the call itself, 4:58 to 5:23pm ET, is only in the Zoom recordings, so the card showed 0 live and 0 sets). The lead now counts as having joined when the meeting's Zoom recordings hold a session of 5 minutes or more that starts between 15 minutes before the call and its scheduled end, and that Close's attendee list doesn't cover. A session Close does describe, with only the setter in it, stays a no-show. This feeds the live tile, intro calls taken and sets (`_in_zoom()` in `kit/inbound.py`). An approved correction marking a call live now also counts it for intro calls and sets. Intro calls taken count each Zoom session once, so a call copied onto two lead records of one person counts once. Checked Dec 9 on 637 meetings since Nov 10 (Jose, Jordan, Dave, Nick): the rule changed 3 calls, all real calls Close's Zoom data missed: Faizan Hashmani (Nick, Dec 8, set with Harry Whyte), Anthony Contreras (Jose, Dec 2, set with Tyler Johnson, booked during the call) and Ugoma Achebe (Jose, Nov 16, set with Solomon House, booked during the call).
- **One call per person (Dec 2, 2026):** Close can hold two or three lead records for the same person, each with its own copy of the same booking (Darryl Tyson, Jose, Nov 13: three leads, one 11am call). Calls with the same lead name and start time on the same day count once: live or scheduled if any copy is. It took November's booked calls from 334 to 311 (Dave 188 to 173, Jose 91 to 85, Jordan 55 to 53).
- Checked Nov 20, 2026: Dave 8 booked, 6 scheduled (Paul Caruana texted "I will have to reschedule" at 1pm for 4pm; Scott Nowicki emailed "Going to have to push to Monday" and rebooked before 2:30pm), 3 live. Jose 10, 10, 7 (Mir Karim canceled at 3:01pm for 4pm, nothing rebooked: a no-show).
- Message reading is a word match, so an unusual phrasing can be missed; the card JSON (`calls.rows`) lists each lead and why it was removed.

## What counts as an inbound set

Same rules as the outbound card's sets (`_bookings` in `kit/bali_metrics.py`), plus confirmation that the setter actually set the lead (Sheila: check, double-check, triple-check):

1. The lead booked the setter's 15-minute intro call. It shows in Close as a meeting on the setter's calendar (Calendly booking, Zoom recording attached).
2. The setter talked to the lead on that call (Zoom joined, same check as `zoom_talks()`).
3. The lead then has a closer meeting booked after that call.
4. The setter's closer note and handoff email back it up.

If 1 to 3 hold but the note or the email is missing, it still counts as the setter's set, and the missing step shows as a red miss (Sheila, Nov 20).

**One set per person (Sheila, Dec 9, 2026).** Like one call per person: two lead records for the same person can each hold a copy of the setter's call and the closer booking (Anthony Contreras, Jose, Dec 2). Sets with the same lead name and the same closer-call start count once; the other lead ids go in `dupes`.

Not an inbound set: a lead on the setter's Incomplete Typeform list (an outbound set, on their outbound card; Jose from Nov 20, 2026, Jordan from the Dec 3, 2026 run, Sheila, Dec 2, 2026), or a lead who already had a call with the same closer before the intro call (a reschedule). One set per lead.

**Dec 2, 2026 (Sheila): canceled sets count.** A set whose closer meeting was canceled afterwards stays a set, so the cards show the total. It is tagged canceled when the closer meeting was canceled and the lead has no other closer meeting still on (never showed to a closer call); a rebooked closer call is not a cancel. A canceled set owes the handoff email and closer note on the set day, and no reminder texts. Each day's canceled count is `sets_canceled` in the card JSON and Supabase. Until Dec 2 a canceled closer meeting was not a set (Drew Davis, Jose, Nov 19, was dropped that way). Effect when it went in: November has 6 canceled sets (Jose 3, Jordan 1, Dave 2) out of 50; Jose's and Jordan's had the email and note done, so no verdict changed; Dave's Justin Lippold (Nov 30) shows the email and note missed.

**Nov 26, 2026 (Sheila): no outbound carve-out.** Jose's and Jordan's only outbound is the Incomplete Typeform list, so a lead who booked the setter's intro call, joined the Zoom and booked a closer within 24 hours is the setter's inbound set even if the setter called the lead before. Until then, a setter's dial in the 14 days before the intro made it an outbound set; that dropped Eeshan Ahuja (Jordan, Nov 25: booked his intro Nov 19, no-showed Nov 20, Jordan called to chase him, rebooked, joined Nov 25 and booked Omar Kaddoura 14 minutes later).

- **The Zoom is the conversation, not a phone call.** A lead who booked an intro call, never joined a Zoom with the setter, and booked a closer within 24 hours after a phone conversation with the setter is not counted. It is flagged to Sheila instead (`phone_flags` in the card JSON; the routine lists them in her DM). Sheila: a phone call is more likely outbound.
- **The 24-hour window stays** (Sheila: within 24 hours we know the setter set it; a call booked later is more likely the lead booking on their own). The existing exception stays too: later is fine when the setter sent the lead their own text or email after the Zoom.
- **No double counting:** an inbound set (from Nov 16) is taken out of the "outbound sets since Oct 20" tile, and its close out of the outbound closes.
- Effect when it went in (run for Nov 25): Jordan Nov 25 went from 1 set to 2 (Eeshan Ahuja), and his week from 4 to 5. Jose gained 4 inbound sets in the week of Nov 16 (Robert Stanfield, Annie Chou, Joseph Bailey, Fahim N), which left his outbound tile (53 to 49). That week was before the draw started; Robert Stanfield's missing closer note makes Nov 16 not compliant. Dave unchanged.

## KPI 1: handoff steps

Same as the outbound card (`lead_steps()` in `kit/bali_show.py`): handoff email to the closer and closer note in Close, day-before and day-of texts sent from Close, with the same rules (no day-before text when the call is the next day; no day-of text owed when the lead replied or accepted the invite; none for follow-up closer calls after the first show). Done by the end of the setter's workday. The handoff email counts when it uses the "Setter to Closer Handoff" template, has its subject line, or (Sheila, Nov 26, 2026) is one email from the setter to both the lead and the set's closer that introduces them, naming the closer and the call (`_intro_email()`; runbook, Handoff steps).

Only inbound sets count. Reminders still owed on old Welcome Series outbound sets do not go on the inbound card (Sheila, Nov 20).

## KPI 2: price (Messi, #ai-call-review-test `C0C3JB44155`)

- Nov 23, 2026 (Sheila): fixed. One top-level "Setter Program Price Check · <date>" post per day, the day after, with "no price dropped, all clear" or the alerts. It runs at 5am ET (Sheila, Nov 23; the Nov 22 one posted at 11:05am only because of testing), before the 7am routine. No post for a day means price shows "not checked" for it.

- Messi's setter price job (`d054ebfd6f6c`) checks the previous day's calls for Jose, Jordan, Nick and Justin (Dave too at first): Zoom recordings for inbound, Close call transcripts for outbound.
- **Price gaps, Nick (Sheila, Dec 31, 2026):** when Messi's post says some of Nick's calls had no transcript or couldn't be verified (Dec 17 for example), Nick's price for that day is "not checked", not green (`price.gaps` in the flags file). A price hit that day is still a miss.
- It flags only a concrete dollar amount for the program (Messi learned rule #67). Sheila's approved wording for the price question is not a miss (#66).
- Each alert has the setter, lead, time and exact quote, posted as a new top-level message in the channel.
- On a clean day Messi posts a one-line all-clear (Sheila asked Messi, Nov 20). The card marks price green only when it sees that line. With no alert and no all-clear, it shows "not checked", not green.
- Messi's "Setter Call Script Compliance Report" (red/green per setter) is not used on the card (Sheila, Nov 20).

## KPI 3: direct-to-closer bookings (Messi, #sales-reports `C0C5CGGGE1M`)

- Nov 23, 2026 (Sheila): fixed. A dated parent post each day; in its thread nothing (or "clear") means all clear, an error reply means Sheila must fix the bot, and "New booking alert" replies list "Setter → Closer · call time" with the lead's Close link. Alerts are matched to sets by Close lead id (`_match`, `_booking_by_day` in `kit/inbound.py`). An alert can land days after the booking (Nov 21's thread held Jose's Nov 19 bookings of Shrikar Archak and Drew Davis on Kevin Manuel's own link), so an alert about one of the setter's sets counts on the day the set was made, and every run refreshes the whole week.
- Every direct booking shows the lead's name, the closer and the call time, on the card (under the table) and in the tracker's Why column (Sheila, Nov 23, 2026). The kit looks the name up in Close when Messi's alert only has the Close link. A flagged booking that isn't one of the setter's inbound sets says why in brackets: "not a set: meeting canceled", "not an inbound set: Incomplete Typeform lead, counted on the outbound card" or "not an inbound set".

- Messi posts a dated "DIRECT-TO-CLOSER BOOKING ALERTS" thread each day and adds a reply for each direct booking it finds. It runs every 15 minutes.
- Silence means clean (Sheila, Nov 20). Messi posts a one-liner in the thread when a run errors (Sheila asked Messi, Nov 20). A day with an error line shows "not checked" on the card, not green.
- **Unfinished bookings (Sheila, Dec 31, 2026):** a "Check not finished" bullet is about one booking (usually a missing or duplicate Close lead), not the whole check. The day still counts as checked for every setter; the booking goes in `booking.pending` in the flags file and is listed in Sheila's DM to resolve. It is a miss only if Messi later ties it to a setter. Before this, one unfinished booking made the day "not checked" for everyone (Dec 22, 23, 28 and 29).

## The draw (Sheila, Nov 20, 2026)

- **No draw wording on the scorecards (Sheila, Nov 23, 2026):** whether Jose and Jordan get a draw from December isn't decided, so no card mentions a draw: the inbound cards' heading is "Every set, every step: all of it, every day" and Jose's Incomplete Typeform card says "This card does not count toward your KPIs. Your inbound card has your KPIs." The tracker is unchanged.

- Jose and Jordan are eligible for a week's draw when **every weekday, Monday to Friday, is compliant** on all 3 KPIs. Draw weeks start **Mon Nov 23, 2026**. Dave has no draw.
- **Days off and no-call days (Sheila, Nov 27, 2026).** Replaces "a weekday with no intro calls, no inbound sets and no handoff steps due is not compliant" (Jose took Thanksgiving, Nov 26, off and still got a card with 0 of everything, marked not compliant for "no intro calls").
  - **Day off:** the routine reads #sales-time-off (`C0BNBF35K7D`, the "Sales Time Off" form: first and last day off, inclusive) for Jose, Jordan and Dave and writes them into `flags/<d>.json` ("off"). On a day off the setter gets no card: the routine posts "Jose took Thursday, Nov 26 off - no calls" to #setter-sync (when Jose is off, the same line also goes to Sheila's DM `D0BLE68V517` in place of his outbound card or no-dials line; nothing to `C0C9VANP6QN` from Dec 3, 2026; no line for Dave from Dec 1, 2026). Later cards that week show the day as "-". The tracker says "Day off". A post whose note says half day, morning or afternoon is not a day off. Work comes first (Sheila, Dec 4, 2026): if the setter worked anyway (took an intro call, made a set, did a handoff step, or Messi flagged a price or booking that day), the day is judged as usual and they get their card, whatever #sales-time-off says. If the card data shows none of these, run_inbound makes one quick Close check for that setter and day (two small GETs: any outbound call, Incomplete Typeform dials included, any answered call, or a text sent by hand; inbound voicemails and sequence texts don't count), and any hit also means they worked. Jose filed Thursday, Dec 3 off, forgot to cancel it, and worked that day; he got the day-off line instead of his card. Supabase gets every setter's inbound and Incomplete Typeform outbound rows every day, day off or not (a day with no dials is saved with 0 dials). The Incomplete Typeform outbound card is checked on its own: a setter who made Incomplete Typeform dials on a day they filed off worked, gets their outbound card in Sheila's DM, and gets no day-off line anywhere. A setter with no inbound work and no dials who filed the day off still gets the day-off line. Reminders that fell due on the day off are not counted as misses.
  - **No calls:** a weekday with no intro calls, no sets and no handoff steps due is "No calls": not compliant and not a miss (gray on the card, "No calls" in the tracker). Any missed step, price or booking still makes it not compliant.
  - **Draw week:** a week with a day off or a no-calls day and no other misses shows "Review: day off or no calls" until Sheila or Jay set the week's override. Any not-compliant day still makes it "Not eligible".
- A day Messi's price or booking check didn't come in for is "Not checked" (not compliant, not missed) until Messi reports it or Sheila or Jay override it. Each run refreshes every day of the week so far, so a late Messi report fixes the day on the next run.

## Draw tracker (Sheila, Nov 20, 2026)

**Stopped Dec 2, 2026 (Sheila):** the routine no longer reads or writes this sheet. What follows describes how it worked until then; the tabs keep their last values. The day and week numbers are in Supabase (`inbound_sc_days`, `inbound_sc_weeks`).

Two tabs in the Google Sheet "Setter Draw Tracker" (`1hvHFzqlPJzOq2ght4Ld4iZopX_9RgfYnMbWRuGScOzE`), written by the inbound scorecards routine each run (`kit/inbound_draw.py`; standing approval, Sheila, Nov 20):

- **Inbound Days:** one row per setter per weekday: intro calls, inbound sets, handoff steps due and done, the three KPIs (Met, Missed, None due, Not checked), the day verdict (Compliant, Not compliant, Not checked, Day off, No calls) and why. **P "Override (Sheila/Jay)"** (Compliant or Not compliant) and **Q "Override note"** are Sheila's and Jay's; the routine never writes them. **R "Counts as"** is the override if set, else the verdict.
- **Inbound Weeks:** one row per setter per week: Mon to Fri ("Counts as" from Inbound Days), compliant days of 5, the auto result (Eligible at 5 of 5, Not eligible once any day is not compliant, else In progress). **J "Override (Sheila/Jay)"** (Eligible or Not eligible) and **K "Override note"** are theirs; **L "Eligible for the draw"** is the override if set, else the auto result.
- Both tabs are protected: only Sheila and Jay can edit them. Everyone the sheet is shared with can still view them (10 editors and the smbdealhunter.xyz domain as of Nov 20).
- The routine writes Inbound Days A:O and R, and Inbound Weeks A:I and L, nothing else. Rows are upserted by (date, setter) and (week, setter), so overrides stay on their rows.
- The card's week dots come from the run's own verdicts, not the overrides.
- **Booked, scheduled and live calls** (Sheila, Nov 23, 2026): Inbound Days S:U per day (the routine writes them), Inbound Weeks M:O the week's totals (SUMIFS formulas). Jose and Jordan only; Dave's are in Supabase.

## Supabase (Sheila, Nov 23, 2026)

Every run records everything in SMB Lab, `lab.*` in the call-reviewer project (Sheila, Dec 10, 2026; until then setter-data, `suoblmuvrmyfmuvlhqce`: never write these tables there again). The tables are the same as in `supabase/inbound_scorecards.sql`, with the same columns and keys. `kit/inbound_supabase.py` writes one or more `.sql` upsert files per table (`kit/lab.py`); the routine sends each with `smb_lab_sql`, one call per file (standing approval, Sheila, Nov 23 and Dec 10, 2026). Reads go through the call-reviewer read-only query endpoint.

| Table | One row per |
|---|---|
| `inbound_sc_days` | setter (Jose, Jordan, Dave; Nick and Justin on their active days from Dec 4, 2026) per weekday, plus Saturday and Sunday from the Monday run (verdict "Weekend", never judged; Sheila, Dec 3, 2026): intro calls, sets, sets canceled (Dec 2, 2026), booked/scheduled/live, the three KPIs, verdict and why, Messi's hits, outbound totals |
| `inbound_sc_sets` | inbound set: lead, closer, set and call times, each handoff step, price and booking, canceled (Dec 2, 2026) |
| `inbound_sc_calls` | lead per day on the setter's calendar: scheduled, live, why removed |
| `outbound_sc_days` | Incomplete Typeform card per setter per day it dialed, setter `jose_it` or `jordan_it` (from Dec 3, 2026), `nick_it` (Dec 4, 2026) (key numbers and the full metrics) |
| `outbound_sc_leads` | One row per Incomplete Typeform lead (Sheila, Dec 2, 2026): when it came in, assigned setter, first dial, outbound set to a closer. Written by `run_direct.py <D> none --leads <yesterday>` and re-saved each day for leads from the last 62 days (from Nov 11, 2026). Read by the funnel card in the weekly and monthly setter reviews (`docs/WEEKLY-MANAGEMENT.md`) |
| `inbound_sc_runs` | run: card day, status, summary |
| `inbound_sc_weeks` (view) | setter and team per Mon-Fri week: booked, scheduled, live, show rate (live / scheduled), total sets, sets canceled (Dec 2, 2026) |
| `inbound_sc_feedback` | setter's claim in a card thread, Sheila's or Jay's decision, what changed |

Rows are upserted on their keys, so a rerun or a correction replaces them in place.

## Feedback in the card threads (Sheila, Nov 23, 2026)

- Each run reads the threads on the cards posted in the last 14 days (#setter-sync and the outbound channel). A setter's reply saying a number is wrong, and why, is recorded in `inbound_sc_feedback` as pending.
- It changes nothing unless **Sheila or Jay** reply in that thread agreeing ("your response makes sense"). A setter's word alone never changes a number. A disagreement from Sheila or Jay marks it rejected.
- An approved claim is applied by the routine:
  - a one-off fix about specific leads goes in `kit/inbound_corrections.json` (format above `corrections()` in `kit/inbound.py`: a call's scheduled or live, a set excluded, a handoff step done or missed, a Messi price hit or direct-to-closer booking alert dropped);
  - a change to how something is counted goes in "Approved corrections" below, with the code change in `kit/inbound*.py`.
  - The routine re-runs the affected days, checks the disputed number now matches what was agreed, commits to main, refreshes Supabase and the tracker for those days, and DMs Sheila a line per change. If it can't make the numbers match, it commits nothing and asks Sheila.
- The routine never replies in the card threads.

## Approved corrections

Rules added from approved feedback, newest last (date, setter, what changes, thread, who approved).

- Nov 26, 2026, Jose (card Nov 25): a handoff email the setter writes themselves counts when it is one email to the lead and the set's closer that introduces them (Ravi Patel, 6:54pm, Omar CC'd). Code: commit 314b6a2 (`_intro_email()`). Thread: https://dylanhelen.slack.com/archives/C095GLLCU2U/p1795703234641739 . Approved by Sheila.
- Nov 26, 2026, Jordan (card Nov 25): no outbound carve-out for inbound sets; Eeshan Ahuja counts as Jordan's second Nov 25 set (see "What counts as an inbound set", Nov 26). Code: commit efd3a4a. Thread: https://dylanhelen.slack.com/archives/C095GLLCU2U/p1795703243197339 . Approved by Sheila.
- Dec 9, 2026, Nick (card Dec 8): a recorded Zoom session that Close's Zoom data missed counts as the lead joining (see "Zoom data Close missed"); a call/live correction also counts for intro calls and sets. Faizan Hashmani is Nick's Dec 8 live call and set (also in `kit/inbound_corrections.json`). Approved by Sheila in a Claude session, not a card thread.
- Dec 11, 2026, Jose (card Dec 10): new correction type `booking` / `exclude` drops a Messi direct-to-closer booking alert on one lead, on the day it counts (`_booking_excused()` in `kit/inbound.py`). Tom Flynn, booked on Owen Henderson's own link Dec 10 because the lead asked for the most experienced, most direct closer, is not a booking miss (in `kit/inbound_corrections.json`). Thread: https://dylanhelen.slack.com/archives/C0C5CGGGE1M/p1796939677954759?thread_ts=1796878946.279209&cid=C0C5CGGGE1M (Messi's Dec 10 booking alerts thread in #sales-reports, not a card thread). Approved by Jay and Sheila.
- Dec 22, 2026, Jose and Jordan (cards Dec 21): a booking with Quinn Donelan or Yobani Mendoza is not a direct-to-closer booking, for any setter, in alerts from Dec 21, 2026 on. Both are on the setter calendars as well as the closer calendars. Messi also stopped alerting on them from Dec 22. Code: `_covers_setters()` in `kit/inbound.py`. Threads: https://dylanhelen.slack.com/archives/C095GLLCU2U/p1797949529427539?thread_ts=1797943305.764759&cid=C095GLLCU2U (Jose), https://dylanhelen.slack.com/archives/C095GLLCU2U/p1797949478742799?thread_ts=1797943306.835339&cid=C095GLLCU2U (Jordan). Approved by Sheila.
