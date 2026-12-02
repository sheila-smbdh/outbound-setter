# Routine: weekly setter review (Dec 2, 2026, Sheila)

Mondays at 8:00am ET (`CRON_TZ=America/New_York 0 8 * * 1`; Sheila, Dec 2, 2026), a fresh cloud session builds the weekly management view of the inbound setters (Jose, Jordan, Dave) for the week before, from Supabase only, and posts it to #setter-leadership (`C0CD6QC3F08`): one line, "Weekly setter review: <week>", and the card image as a thread reply under it. Layout and rules: `docs/WEEKLY-MANAGEMENT.md`. The weekly card never has a month section (Sheila, Dec 2, 2026): the month goes in its own monthly card, `prompts/monthly-setter-review-routine.md`. Code: `kit/weekly_mgmt.py`.

It runs after the 7am inbound scorecards run, which saves Friday's numbers to Supabase on Monday morning. If Friday's rows aren't there yet, it waits (up to 11:30am ET).

Connectors the routine needs: **Slack** (posts as Sheila) and GitHub access to this repo. Supabase setter-data is reached through the environment's proxy (no connector). No Close, no Calendly, no Google Sheets.

Trigger id `trig_01Xyh1Q9q6rfiDM5gb5xZyYa`, created Dec 2, 2026; first run Mon Dec 7, 2026 (covers Nov 30 - Dec 4). It was created without connectors (this session couldn't pass them on): add Slack and GitHub in the claude.ai Routines settings.

Standing approval: "Standing approval: weekly setter review" in Sheila's global CLAUDE.md (installed by her environment's setup script).

Stored prompt, word for word:

```
This is the scheduled task "Weekly setter review". Build the weekly management view of the inbound setters (Jose, Jordan, Dave) for last week and post it to Slack #setter-leadership (C0CD6QC3F08). Follow prompts/weekly-setter-review-routine.md and docs/WEEKLY-MANAGEMENT.md from main of sheila-smbdh/outbound-setter; if this prompt and those docs disagree, the docs win.

Rules:
- The standing approval "Standing approval: weekly setter review" in your global CLAUDE.md covers exactly the writes this run makes: in C0CD6QC3F08, one top-level message and one thread reply with the card image, once per week; and, only when the run can't post, one Slack DM to Sheila (D0BLE68V517). If that section is missing from your global CLAUDE.md, post nothing anywhere and end by saying the standing approval isn't installed.
- Read only everywhere else: Supabase GETs (inline curl, one request per command), Slack reads. Never write to Supabase, Close, Calendly, any sheet or the repo. Never delete anything. Never message the setters or anyone else.
- Dates are US Eastern. No em dashes.

1. Repo sheila-smbdh/outbound-setter: if it isn't in the working directory, attach it with add_repo (access "read") and clone it. Run git fetch origin main && git checkout origin/main. Read CLAUDE.md and docs/WEEKLY-MANAGEMENT.md.
2. SEND = today's date in America/New_York (a Monday; on any other day stop and post nothing). From kit/: python3 weekly_mgmt.py plan <SEND>. It prints one curl command; mkdir -p ../wm and run that command from ../wm, exactly as printed (it saves days.json).
3. pip install playwright if missing (no playwright install: the browser is at /opt/pw-browsers/chromium and the kit falls back to it). From kit/: python3 weekly_mgmt.py build ../wm/days.json <SEND> ../wm. It prints JSON with ready, title_line and png.
   - ready false means Friday's numbers aren't in Supabase yet (the 7am inbound scorecards run saves them). Wait 10 minutes and repeat steps 2 and 3, until 11:30am ET. If still not ready then, send Sheila one DM (slack_send_message to D0BLE68V517): "Weekly setter review not posted: Friday's numbers for <missing_last_weekday> aren't in Supabase yet." and stop.
4. Look at the PNG once: it rendered, the title says the right week, and the team numbers match the team values in the JSON.
5. Post to C0CD6QC3F08. First read the channel (slack_read_channel, last 50 messages). If a top-level message with exactly title_line is already there and its thread already has the image, stop: it was posted. If the message is there but its thread has no image, skip to the upload under that message.
   a. slack_send_message to C0CD6QC3F08 with exactly title_line as the text (for example "Weekly setter review: Nov 30 - Dec 4, 2026"). Keep its ts.
   b. Upload the PNG as a thread reply under it, with no text: slack_get_file_upload_url (filename weekly-setter-review-<week>.png, content_length = the PNG's size in bytes), then curl -sS -X POST "<the exact upload URL>" -H "Content-Type: image/png" --data-binary @<png>, then slack_complete_file_upload with file_id, channel_id C0CD6QC3F08 and thread_ts = the ts from 5a. No initial_comment.
   If a step fails, post nothing more to C0CD6QC3F08: send Sheila one DM (D0BLE68V517) saying what failed, and send the PNG with SendUserFile.
6. End with one line: the week covered and whether it was posted.
```
