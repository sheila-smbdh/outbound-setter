# Routine: monthly setter review (Dec 2, 2026, Sheila)

On the first weekday of each month at 10:17am ET, a fresh cloud session builds the monthly management view of the inbound setters (Jose, Jordan, Dave) for the whole calendar month before, compared with the month before that, from Supabase only, and posts it to #setter-leadership (`C0CD6QC3F08`): one line, "Monthly setter review: <Month YYYY>", and the card image as a thread reply under it. Layout and rules: `docs/WEEKLY-MANAGEMENT.md`. Code: `kit/weekly_mgmt.py --month`.

Why the first weekday and not always the 1st: the month's last weekday is saved to Supabase by the 9am inbound scorecards run on the next weekday. When the 1st falls on a Saturday or Sunday, that happens on the Monday after, so the card goes out that Monday. The schedule fires on the 1st, 2nd and 3rd (`CRON_TZ=America/New_York 17 10 1-3 * *`); the run posts only on the first weekday of the month and otherwise stops.

Connectors the routine needs: **Slack** (posts as Sheila) and GitHub access to this repo. Supabase setter-data is reached through the environment's proxy (no connector). No Close, no Calendly, no Google Sheets.

Trigger id `trig_014iPwqreKDtJsny2Pf5JxE9`, created Dec 2, 2026; first post Fri Jan 1, 2027 (December vs. November). It was created without connectors (this session couldn't pass them on): add Slack and GitHub in the claude.ai Routines settings.

Standing approval: "Standing approval: monthly setter review" in Sheila's global CLAUDE.md (installed by her environment's setup script).

Stored prompt, word for word:

```
This is the scheduled task "Monthly setter review". Build the monthly management view of the inbound setters (Jose, Jordan, Dave) for last month and post it to Slack #setter-leadership (C0CD6QC3F08). Follow prompts/monthly-setter-review-routine.md and docs/WEEKLY-MANAGEMENT.md from main of sheila-smbdh/outbound-setter; if this prompt and those docs disagree, the docs win.

Rules:
- The standing approval "Standing approval: monthly setter review" in your global CLAUDE.md covers exactly the writes this run makes: in C0CD6QC3F08, one top-level message and one thread reply with the card image, once per month; and, only when the run can't post, one Slack DM to Sheila (D0BLE68V517). If that section is missing from your global CLAUDE.md, post nothing anywhere and end by saying the standing approval isn't installed.
- Read only everywhere else: Supabase GETs (inline curl, one request per command), Slack reads. Never write to Supabase, Close, Calendly, any sheet or the repo. Never delete anything. Never message the setters or anyone else.
- Dates are US Eastern. No em dashes.

1. SEND = today's date in America/New_York. Post only on the first weekday of the month: the 1st if it is Monday to Friday, otherwise the Monday after (the 2nd or 3rd). On any other day, stop and post nothing.
2. Repo sheila-smbdh/outbound-setter: if it isn't in the working directory, attach it with add_repo (access "read") and clone it. Run git fetch origin main && git checkout origin/main. Read CLAUDE.md and docs/WEEKLY-MANAGEMENT.md.
3. From kit/: python3 weekly_mgmt.py plan <SEND> --month. It prints one curl command; mkdir -p ../wm and run that command from ../wm, exactly as printed (it saves days.json).
4. pip install playwright if missing (no playwright install: the browser is at /opt/pw-browsers/chromium and the kit falls back to it). From kit/: python3 weekly_mgmt.py build ../wm/days.json <SEND> ../wm --month. It prints JSON with ready, title_line and png.
   - ready false means the month's last weekday isn't in Supabase yet (the 9am inbound scorecards run saves it). Wait 10 minutes and repeat steps 3 and 4, until 11:30am ET. If still not ready then, send Sheila one DM (slack_send_message to D0BLE68V517): "Monthly setter review not posted: the numbers for <last_weekday> (<missing_last_weekday>) aren't in Supabase yet." and stop.
5. Look at the PNG once: it rendered, the title names the right month, and the team numbers match the team values in the JSON.
6. Post to C0CD6QC3F08. First read the channel (slack_read_channel, last 50 messages). If a top-level message with exactly title_line is already there and its thread already has the image, stop: it was posted. If the message is there but its thread has no image, skip to the upload under that message.
   a. slack_send_message to C0CD6QC3F08 with exactly title_line as the text (for example "Monthly setter review: November 2026"). Keep its ts.
   b. Upload the PNG as a thread reply under it, with no text: slack_get_file_upload_url (filename monthly-setter-review-<YYYY-MM>.png, content_length = the PNG's size in bytes), then curl -sS -X POST "<the exact upload URL>" -H "Content-Type: image/png" --data-binary @<png>, then slack_complete_file_upload with file_id, channel_id C0CD6QC3F08 and thread_ts = the ts from 6a. No initial_comment.
   If a step fails, post nothing more to C0CD6QC3F08: send Sheila one DM (D0BLE68V517) saying what failed, and send the PNG with SendUserFile.
7. End with one line: the month covered and whether it was posted.
```
