# Routine: weekly setter review (Dec 2, 2026, Sheila)

Mondays at 8:00am ET (`CRON_TZ=America/New_York 0 8 * * 1`; Sheila, Dec 2, 2026), a fresh cloud session builds the weekly management view of the inbound setters (Jose, Jordan, Dave) for the week before, from Supabase only, and posts it to #setter-leadership (`C0CD6QC3F08`): one line, "Weekly setter review: <week>", and the card image as a thread reply under it (caption "Inbound call volume and sets"), then the Incomplete Typeform outbound funnel card (`kit/it_funnel.py`, Sheila, Dec 2, 2026) as a second image reply in the same thread (caption "Outbound: Incomplete Typeform outbound dials and sets"; captions added by Sheila, Dec 3, 2026). Layout and rules: `docs/WEEKLY-MANAGEMENT.md`. The weekly card never has a month section (Sheila, Dec 2, 2026): the month goes in its own monthly card, `prompts/monthly-setter-review-routine.md`. Code: `kit/weekly_mgmt.py`.

It runs after the 7am inbound scorecards run, which saves Friday's numbers to Supabase on Monday morning. If Friday's rows aren't there yet, it waits (up to 11:30am ET).

Connectors the routine needs: **Slack** (posts as Sheila) and GitHub access to this repo. Supabase setter-data is reached through the environment's proxy (no connector). No Close, no Calendly, no Google Sheets. Tables read: `inbound_sc_days` (setter card) and `outbound_sc_leads` (funnel card).

Trigger id `trig_01Xyh1Q9q6rfiDM5gb5xZyYa`, created Dec 2, 2026; first run Mon Dec 7, 2026 (covers Nov 30 - Dec 4). It was created without connectors (this session couldn't pass them on): add Slack and GitHub in the claude.ai Routines settings.

Standing approval: "Standing approval: weekly setter review" in Sheila's global CLAUDE.md (installed by her environment's setup script).

Stored prompt, word for word:

```
This is the scheduled task "Weekly setter review". Build the weekly management view of the inbound setters (Jose, Jordan, Dave) for last week and post it to Slack #setter-leadership (C0CD6QC3F08). Follow prompts/weekly-setter-review-routine.md and docs/WEEKLY-MANAGEMENT.md from main of sheila-smbdh/outbound-setter; if this prompt and those docs disagree, the docs win.

Rules:
- The standing approval "Standing approval: weekly setter review" in your global CLAUDE.md covers exactly the writes this run makes: in C0CD6QC3F08, one top-level message and two thread replies, each one card image (the setter card, then the Incomplete Typeform funnel card), once per week; and, only when the run can't post, one Slack DM to Sheila (D0BLE68V517). If that section is missing from your global CLAUDE.md, post nothing anywhere and end by saying the standing approval isn't installed.
- Read only everywhere else: Supabase GETs on inbound_sc_days and outbound_sc_leads (inline curl, one request per command), Slack reads. Never write to Supabase, Close, Calendly, any sheet or the repo. Never delete anything. Never message the setters or anyone else.
- Dates are US Eastern. No em dashes.

1. Repo sheila-smbdh/outbound-setter: if it isn't in the working directory, attach it with add_repo (access "read") and clone it. Run git fetch origin main && git checkout origin/main. Read CLAUDE.md and docs/WEEKLY-MANAGEMENT.md.
2. SEND = today's date in America/New_York (a Monday; on any other day stop and post nothing). From kit/: python3 weekly_mgmt.py plan <SEND>. It prints one curl command; mkdir -p ../wm and run that command from ../wm, exactly as printed (it saves days.json).
3. pip install playwright if missing (no playwright install: the browser is at /opt/pw-browsers/chromium and the kit falls back to it). From kit/: python3 weekly_mgmt.py build ../wm/days.json <SEND> ../wm. It prints JSON with ready, title_line and png.
   - ready false means Friday's numbers aren't in Supabase yet (the 7am inbound scorecards run saves them). Wait 10 minutes and repeat steps 2 and 3, until 11:30am ET. If still not ready then, send Sheila one DM (slack_send_message to D0BLE68V517): "Weekly setter review not posted: Friday's numbers for <missing_last_weekday> aren't in Supabase yet." and stop.
4. Look at the PNG once: it rendered, the title says the right week, and the team numbers match the team values in the JSON.
   Funnel card: from kit/: python3 it_funnel.py plan <SEND>. It prints four curl commands; run each from ../wm as its own command, exactly as printed (they save leads-0.json to leads-3000.json). Then from kit/: python3 it_funnel.py build ../wm <SEND> ../wm. It prints JSON with skip, ready and png.
   - skip true: no funnel card this week (cards start with Nov 29 - Dec 5, sent Dec 7); post only the setter card in step 5.
   - ready false: today's 7am run hasn't saved the leads yet. Wait 10 minutes and repeat the plan and build, until 11:30am ET. If still not ready then, post only the setter card in step 5 and send Sheila one DM (D0BLE68V517): "Weekly setter review: the Incomplete Typeform funnel card wasn't posted, today's leads aren't in Supabase yet."
   - Look at the funnel PNG once: it rendered, the title says the same week (Sunday to Saturday), and the numbers match team and by_setter in the JSON.
5. Post to C0CD6QC3F08. First read the channel (slack_read_channel, last 50 messages). If a top-level message with exactly title_line is already there, read its thread: if it already has every image this run should post (the setter card, and the funnel card unless skipped or not ready), stop: it was posted. Otherwise skip to the first missing upload under that message.
   a. slack_send_message to C0CD6QC3F08 with exactly title_line as the text (for example "Weekly setter review: Nov 30 - Dec 4, 2026"). Keep its ts.
   b. Upload the PNG as a thread reply under it, with the caption "Inbound call volume and sets" (Sheila, Dec 3, 2026): slack_get_file_upload_url (filename weekly-setter-review-<week>.png, content_length = the PNG's size in bytes), then curl -sS -X POST "<the exact upload URL>" -H "Content-Type: image/png" --data-binary @<png>, then slack_complete_file_upload with file_id, channel_id C0CD6QC3F08 and thread_ts = the ts from 5a, and initial_comment exactly "Inbound call volume and sets".
   c. Unless the funnel card was skipped or not ready: upload its PNG the same way, as a second thread reply under the same message, filename it-funnel-<week>.png, with initial_comment exactly "Outbound: Incomplete Typeform outbound dials and sets" (Sheila, Dec 3, 2026).
   If a step fails, post nothing more to C0CD6QC3F08: send Sheila one DM (D0BLE68V517) saying what failed, and send the PNG with SendUserFile.
6. End with one line: the week covered and whether it was posted.
```
