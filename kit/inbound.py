# Inbound setter scorecards (Sheila, Nov 20, 2026): Jose, Jordan and Dave. See docs/INBOUND-SCORECARD.md.
# Runs after bali_metrics.py, bali_cover.py and bali_show.py in the same namespace (run_inbound.py does that), GET only.
# Entry point: run_inbound(D, key, flags_dir) -> dict for inbound_build.py.
#
# An inbound set (Sheila, Nov 20, 2026): the lead booked the setter's intro call (a meeting on the setter's own calendar),
# joined the Zoom (Close's Zoom integration shows someone besides the setter in the room, _zoom() in bali_cover.py, or a
# recorded session Close's data missed, _in_zoom(), Dec 9, 2026), and
# a closer meeting was booked within 24 hours after that Zoom started (or later, when the setter sent the lead a text or
# email of their own after the Zoom and within 14 days before the booking). Not an inbound set: a lead on the setter's
# Incomplete Typeform list (an outbound set, on their outbound card; Jose from Nov 20, Jordan from Dec 3, 2026, Sheila), or a lead who already had a closer meeting with the
# same person before the intro call (a reschedule). One set per lead.
# Dec 2, 2026 (Sheila): a set whose closer meeting was canceled afterwards still counts (the card shows the total). It is
# tagged canceled when that meeting was canceled and the lead has no other closer meeting still on (never showed to a
# closer call); it owes the handoff email and closer note on the set day, and no reminder texts (lead_steps skips
# canceled meetings). Until Dec 2 a canceled closer meeting was not a set.
# Nov 26, 2026 (Sheila): the setter's calls before the intro no longer make it an outbound set (Eeshan Ahuja, Jordan,
# Nov 25: booked his intro Nov 19, no-showed Nov 20, Jordan called to chase him, rebooked, joined Nov 25, booked Omar).
# Only the Zoom counts as talking to the lead. A lead who booked an intro, never joined a Zoom, and booked a closer
# within 24 hours after a phone conversation with the setter is not counted: it is flagged for Sheila (phone_flags). The closer note and handoff email are checked as handoff steps: a set missing either
# still counts, and the missing step shows red.
#
# Price and direct-to-closer bookings come from Messi in Slack. The routine reads them and writes flags/<D>.json:
#   {"date": "YYYY-MM-DD",
#    "price":   {"checked": true, "hits": [{"setter": "dave", "lead": "...", "time": "3:15pm", "quote": "..."}]},
#    "booking": {"checked": true, "hits": [{"setter": "jose", "lead": "...", "lead_id": "lead_...", "closer": "...", "time": "..."}]}}
# A booking hit goes in the file of the day Messi posted it; _booking_by_day moves it to the day the set was made.
# checked false (or no file) means the check didn't run for that day: the card shows "not checked", never green.
# Dec 31, 2026 (Sheila), two optional keys:
#   "price": {"gaps": ["nick"]}: Messi's post came in but says some of this setter's calls couldn't be verified (no
#     transcript), so that setter's price shows "not checked" instead of green. A price hit is still a miss.
#   "booking": {"pending": [{"closer": "...", "time": "...", "reason": "..."}]}: bookings Messi couldn't finish checking.
#     For Sheila's DM only: they never make the day "not checked" and never count as a miss.

import os

IN_SETTERS = dict(
    jose=dict(name='Jose', user='user_msFtSHmZcoRAYvHX8aGrnygBzOy4u1GnLrRSFfIdcgk', draw=True, outbound=True),
    jordan=dict(name='Jordan', user='user_3IrYZLUcCBZrg2mb49wCybrxGBFTCxa5eqTHhE1ApuC', draw=True, outbound=True),
    dave=dict(name='Dave', user='user_sByZkVjk2If3ioL4CC26O5JmTWuzzKzDEjr9fzZHJ26', draw=False, outbound=False),
    # Dec 4, 2026 (Sheila): two new people taking inbound setter calls. Neither has a draw or Welcome Series outbound.
    # Nick Lomahan, new inbound setter: not in Close yet, so user stays None until resolve_users() (bali_show.py) finds
    # him by email. No card and nothing saved until his first activity in Close (gate 'first': his first dial, text, or
    # call on his calendar); from that day he is a regular setter (No calls, Day off, every weekday).
    nick=dict(name='Nick', user=None, email='nicholas@smbdealhunter.xyz', full='Nick Lomahan', draw=False, outbound=False,
              gate='first', slack='U0CPCJGN22G', aliases=('nick lomahan', 'nicholas lomahan', 'nicholas')),
    # Justin Wood, new closer, sets for a week or two in training. Only calls booked on the two setter links count
    # (events: the Calendly event name Close keeps in the meeting note); his closer calls (Discovery Call links) never do.
    # Gate 'daily': a card and Supabase rows only for days he has setter activity (a setter-link call that day, a set,
    # or a handoff step due); once he only takes closer calls, his card stops on its own.
    justin=dict(name='Justin', user='user_iZ0tRsvyofbEwrVF0eFOW3fmFAgGNry2FNfiysFTpYN', email='justin@smbdealhunter.xyz',
                full='Justin Wood', draw=False, outbound=False, gate='daily', events='setter', slack='U0CMMQMSQMR',
                aliases=('justin wood',), messi=False))
# messi=False: Messi's daily price and direct-booking checks don't cover this setter yet, so their price and booking
# show "not checked" (never green) even when Messi's all-clear post is in; Messi's alerts about them still count. Set it
# to True (or remove it) once Messi's posts name them (Sheila to ask Messi, Dec 4, 2026). Removed for Nick Dec 31, 2026
# (Sheila): Messi's price posts name Nick, and Messi confirmed Nick's bookings are checked since Dec 8. Justin still has it.
# The setter booking links (Sheila's "Calendly Links - Volv" sheet, Dec 4, 2026): emorg_intro "Intro Call Unqualified
# Apps to Setter" and wb_intro "Welcome Call from Newsletter to Setter". The three closer links (emorg_startnow, sdrs_c2,
# sdrb_c2) are "Discovery Call with SMB Deal Hunter Pro" (plus " - S2C", " - O2C"): a closer call, never a setter call.
SETTER_EVENTS = ('intro call with smb deal hunter pro', 'welcome call with smb deal hunter pro')
EVENTS = None    # while a setter with events='setter' is selected: only meetings booked on the setter links count
NEW_FROM = dt.date(2026, 11, 29)   # first activity is looked for from here (both were added to Close Nov 29 or later)
IN_FROM = dt.date(2026, 11, 16)    # inbound handoff steps count from this week (Mon Nov 16, 2026)
IN_LOOK = 21                       # days back for sets whose reminders fall in the week
IN_WINDOW = dt.timedelta(hours=24)
CORR = []


def _monday(d): return d - dt.timedelta(days=d.weekday())


def event_name(x):
    """The Calendly event name Close keeps in a meeting's note ("Event Name\\n<name>"), lower case, or ''."""
    m = re.search(r'Event Name\s*\n\s*(.+)', x.get('note') or '')
    return ' '.join(m.group(1).lower().split()) if m else ''


def _setter_mtg(x):
    """A meeting that counts as a setter call: any meeting, or, for a setter with events='setter' (Justin), only one
    booked on a setter link (Dec 4, 2026)."""
    return EVENTS is None or event_name(x) in EVENTS


_FIRST = {}
def first_activity(key):
    """The ET day of the setter's first activity in Close from NEW_FROM (Dec 4, 2026): a setter call on their calendar
    (its start day), and for gate 'first' also their first dial or text. None when there is none yet."""
    if key in _FIRST: return _FIRST[key]
    cfg = IN_SETTERS[key]; U = cfg['user']; ts = []
    since = day_bounds(NEW_FROM)[0].astimezone(UTC).strftime('%Y-%m-%dT%H:%M:%SZ')
    ev = SETTER_EVENTS if cfg.get('events') == 'setter' else None
    for x in get_all('/activity/meeting/', {'user_id': U, 'date_created__gte': since}):
        if x.get('user_id') == U and x.get('lead_id') and x.get('starts_at') and (ev is None or event_name(x) in ev):
            ts.append(pt(x['starts_at']))
    if cfg.get('gate') == 'first':
        for ep in ('/activity/call/', '/activity/sms/'):
            ts += [pt(x['date_created']) for x in get_all(ep, {'user_id': U, 'date_created__gte': since, '_fields': 'id,user_id,date_created'})
                   if x.get('user_id') == U]
    _FIRST[key] = etd(min(ts)) if ts else None
    return _FIRST[key]


def _inactive(D, key, reason):
    """No card and nothing saved for this setter today (Dec 4, 2026): not in Close yet, or no setter activity yet."""
    cfg = IN_SETTERS[key]
    return dict(key=key, name=cfg['name'], date=D.isoformat(), draw=cfg['draw'], active=False, inactive_reason=reason,
                days=[], today=None, day_off=False, sets_today=0, sets_week=0, sets_canceled_today=0, rows=[], ledger=[],
                phone_flags=[], calls_taken=0, calls=dict(booked=0, scheduled=0, live=0, rows=[]))


def did_work_in_close(key, d):
    """Dec 4, 2026 (Sheila): a quick check, run only on a day the setter filed off in #sales-time-off, for whether they
    actually worked in Close: any outbound call (Incomplete Typeform dials included), any answered call, or any text
    they sent by hand (not a sequence). Two small GETs. Inbound voicemails and sequence texts don't count."""
    U = IN_SETTERS[key].get('user')
    if not U: return False
    a, b = day_bounds(d); q = dict(user_id=U, date_created__gte=a.astimezone(UTC).strftime('%Y-%m-%dT%H:%M:%SZ'),
                                   date_created__lt=b.astimezone(UTC).strftime('%Y-%m-%dT%H:%M:%SZ'))
    for c in get_all('/activity/call/', dict(q, _fields='id,user_id,direction,duration')):
        if c.get('user_id') == U and (c.get('direction') == 'outbound' or (c.get('duration') or 0) > 0): return True
    for m in get_all('/activity/sms/', dict(q, _fields='id,user_id,direction,sequence_id')):
        if m.get('user_id') == U and m.get('direction') == 'outbound' and not m.get('sequence_id'): return True
    return False


def _flags(flags_dir, d):
    p = os.path.join(flags_dir, f'{d.isoformat()}.json') if flags_dir else None
    f = json.load(open(p)) if p and os.path.exists(p) else {}
    out = {}
    for k in ('price', 'booking'):
        x = f.get(k) or {}
        out[k] = dict(checked=bool(x.get('checked')), hits=list(x.get('hits') or []),
                      gaps=[str(g).strip().lower() for g in (x.get('gaps') or [])])
    # time off (Sheila, Nov 27, 2026): setters with a full day off on d, from #sales-time-off (C0BNBF35K7D)
    out['off'] = [(o.get('setter') if isinstance(o, dict) else o or '').strip().lower() for o in (f.get('off') or [])]
    return out


def _flags_for(flags_dir, d, key):
    """_flags for one setter: not checked when Messi doesn't cover them yet (messi=False, Dec 4, 2026), or when Messi's
    price post says some of their calls couldn't be verified (gaps, Dec 31, 2026)."""
    f = _flags(flags_dir, d)
    if IN_SETTERS[key].get('messi', True) is False:
        for k in ('price', 'booking'): f[k]['checked'] = False
    if key in f['price']['gaps']: f['price']['checked'] = False
    return f


def _mine(hits, key):
    cfg = IN_SETTERS[key]; nm = cfg['name'].lower()
    if cfg.get('full'):   # Dec 4, 2026: Nick and Justin by full name too ("Nick" alone could be Nick Vaughan)
        names = {key, cfg['full'].lower(), *cfg.get('aliases', ())}
        return [h for h in hits if ' '.join((h.get('setter') or '').lower().split()) in names]
    return [h for h in hits if (h.get('setter') or '').strip().lower() in (key, nm) or
            (h.get('setter') or '').strip().lower().startswith(nm + ' ')]


def _ln(s): return re.sub(r'[^a-z ]', '', (s or '').lower()).strip()


def _price_kept(hits, d):
    """Messi's price hits for day d, minus those an approved correction drops (what "price", field "exclude")."""
    drop = [c for c in CORR if c.get('what') == 'price' and c.get('field') == 'exclude' and c.get('value')
            and c.get('day') == d.isoformat()]
    return [h for h in hits if not any(_match(h, c.get('lead_id') or '', c.get('lead') or '') for c in drop)]


def _match(h, lead_id, name):
    """A Messi hit is about this lead: same Close lead id (booking alerts carry the Close link), or the same name."""
    if h.get('lead_id'): return h['lead_id'] == lead_id
    a, b = _ln(h.get('lead')), _ln(name)
    return bool(a) and (a in b or b in a)


# Dec 22, 2026 (Sheila, Jose's and Jordan's Dec 21 card threads): Quinn Donelan and Yobani Mendoza are on the setter
# calendars as well as the closer calendars, so a booking with either is not a direct-to-closer booking.
COVER_CLOSERS = ('quinn donelan', 'yobani mendoza')
COVER_FROM = dt.date(2026, 12, 21)


def _covers_setters(h, found):
    """A direct-booking alert, found on or after COVER_FROM, whose closer also takes setter calls: never a miss."""
    return found >= COVER_FROM and _ln(h.get('closer')) in COVER_CLOSERS


def _booking_by_day(flags_dir, key, first, D, ledger, it_leads=frozenset()):
    """Messi's direct-booking alerts for this setter, by the day they count on (Sheila, Nov 23, 2026). An alert lands
    in the thread of the day Messi found it, which can be days after the booking (Nov 21's thread held Jose's Nov 19
    bookings), so an alert about one of the setter's sets counts on the day that set was made; any other alert counts
    on its thread's day."""
    out = collections.defaultdict(list); seen = set()
    last = max(D, dt.datetime.now(ET).date())   # alerts found after D (up to the run day) can be about D's sets
    for i in range((last - first).days + 1):
        d = first + dt.timedelta(days=i)
        for h in _mine(_flags(flags_dir, d)['booking']['hits'], key):
            if _covers_setters(h, d): continue
            k = (h.get('lead_id') or _ln(h.get('lead')), h.get('time') or '', h.get('closer') or '')
            if k in seen: continue
            seen.add(k)
            s = next((s for s in ledger if _match(h, s['lead_id'], s['name'])), None)
            # the lead's name on every alert, so it can be traced (Sheila, Nov 23, 2026): Close's name when Messi's
            # alert only carries the Close link
            if h.get('lead_id') and not h.get('lead'):
                r_, e_ = _q(proxy_execute, 'GET', f"/lead/{h['lead_id']}/", 'close', query_params={'_fields': 'display_name'})
                h['lead'] = ((r_ or {}).get('data') or {}).get('display_name') or ''
            if s:
                if not _booking_excused(h, etd(s['set_t']), d): out[etd(s['set_t'])].append(h)
                continue
            bd, dead = _booked_day(h, d)
            # the note shown in brackets after the booking (Sheila, Nov 23, 2026)
            h['not_a_set'] = ('not an inbound set: Incomplete Typeform lead, counted on the outbound card'
                              if h.get('lead_id') in it_leads else 'not a set: meeting canceled' if dead else 'not an inbound set')
            if not _booking_excused(h, bd or d, d): out[bd or d].append(h)
    return out


def _booking_excused(h, day, found):
    """An approved correction drops this direct-booking alert (what "booking", field "exclude"; Dec 11, 2026, Sheila):
    same lead (lead_id or name, like _match) and the day the alert counts on, or the day Messi found it."""
    return any(c.get('what') == 'booking' and c.get('field') == 'exclude' and c.get('value')
               and c.get('day') in (day.isoformat(), found.isoformat())
               and _match(h, c.get('lead_id') or '', c.get('lead') or '') for c in CORR)


def _booked_day(h, d):
    """The ET day the flagged closer meeting was booked, from Close, for an alert that isn't one of the setter's sets
    (Sheila, Nov 23, 2026: Drew Davis, Jose, Nov 19: booked on Kevin Manuel's own link, flagged in Nov 21's thread, and
    the meeting was canceled afterwards, so it is no set; the booking still counts on Nov 19). Canceled meetings count.
    The meeting with the named closer booked on or before the alert's day, the latest one: (its ET day, canceled or
    not), or (None, False) when Close has none."""
    if not h.get('lead_id'): return None, False
    first = _ln(h.get('closer')).split(' ')[0] if h.get('closer') else ''
    ms = [x for x in _q(get_all, '/activity/meeting/', {'lead_id': h['lead_id']}) if x.get('user_id') in CLOSERS
          and pt(x['date_created']) < day_bounds(d)[1] and (not first or first in _ln(x.get('user_name')))]
    if not ms: return None, False
    x = max(ms, key=lambda x: pt(x['date_created']))
    return etd(pt(x['date_created'])), _dead_meeting(x)


def _set_name(x):
    """The lead's name from a closer meeting's title (\"<lead> and <closer>\"), without Close's \"Canceled: \" prefix."""
    t = (x.get('title') or '').split(' and ')[0].strip()
    return t[len('canceled:'):].strip() if t.lower().startswith('canceled:') else t


def inbound_sets(D, U, start, it_leads):
    """Inbound sets whose closer meeting was booked from day `start` through D, for setter user U.
    Returns [dict(lead_id, name, set_t, closer, intro_t)] sorted by set time."""
    a0 = day_bounds(start - dt.timedelta(days=2))[0]; b = day_bounds(D)[1]
    utc = lambda t: t.astimezone(UTC).strftime('%Y-%m-%dT%H:%M:%SZ')
    intro = get_all('/activity/meeting/', {'user_id': U, 'date_created__gte': utc(a0 - dt.timedelta(days=14)),
                                           'date_created__lt': utc(b)})
    joined = collections.defaultdict(list)          # lead -> [(zoom start, intro meeting created)]
    for y in intro:
        if y.get('user_id') != U or not y.get('lead_id') or _dead_meeting(y) or not _setter_mtg(y): continue
        z = _in_zoom(y)
        if z and z[2] and z[0] < b: joined[y['lead_id']].append((z[0], pt(y['date_created'])))
    out = []
    for l, zs in joined.items():
        if l in it_leads: continue                  # Incomplete Typeform lead: an outbound set (the setter's outbound card)
        lm = _q(get_all, '/activity/meeting/', {'lead_id': l})
        for y in lm: y['_t'] = pt(y['date_created'])
        # canceled too (Dec 2, 2026); never the setter's own closer call (Justin, a closer, Dec 4, 2026)
        cl = sorted([x for x in lm if x.get('user_id') in CLOSERS and x.get('user_id') != U], key=lambda x: x['_t'])
        if not cl: continue
        oc = _q(get_all, '/activity/call/', {'lead_id': l, '_fields': 'id,date_created,direction,user_id,call_method'})
        msgs = None
        for x in cl:
            if not (day_bounds(start)[0] <= x['_t'] < b): continue
            ok = [(zt, it) for zt, it in zs if zt <= x['_t'] + dt.timedelta(minutes=5)]
            if not ok: continue
            zt, it = max(ok)
            if x['_t'] - zt > IN_WINDOW:            # booked later: needs the setter's own text or email after the Zoom
                if msgs is None:
                    msgs = [pt(m.get('date_sent') or m['date_created']) for m in
                            _q(get_all, '/activity/sms/', {'lead_id': l, '_fields': 'id,date_created,date_sent,direction,user_id,sequence_id,status'}) +
                            _q(get_all, '/activity/email/', {'lead_id': l, '_fields': 'id,date_created,date_sent,direction,user_id,sequence_id,status'})
                            if m.get('user_id') == U and m.get('direction') in ('outbound', 'outgoing') and not m.get('sequence_id')
                            and m.get('status') in ('sent', 'delivered', 'inbox')]
                if not any(zt < t < x['_t'] and x['_t'] - t <= HANDOFF for t in msgs): continue
            first_intro = min(i for _, i in zs)
            if any(y.get('user_id') in CLOSERS and y['_t'] < first_intro and same_person(y, x) for y in lm):
                break                               # already had a closer meeting with this person: a reschedule
            dead = lambda y: (y.get('title') or '').lower().startswith('canceled') or _dead_meeting(y)
            canceled = dead(x) and not any(y.get('user_id') in CLOSERS and not dead(y) and y['_t'] >= x['_t'] for y in lm)
            out.append(dict(lead_id=l, name=_set_name(x) or l, set_t=x['_t'],
                            closer=x.get('user_name') or '', intro_t=zt, meeting=x, canceled=canceled))
            break                                   # one set per lead
    # Phone-only (Sheila, Nov 26, 2026): flag, don't count. The lead booked an intro on the setter's calendar, never joined
    # a Zoom, and a closer meeting was booked within 24 hours after a phone conversation with the setter.
    phone = []
    booked = collections.defaultdict(list)
    for y in intro:
        if y.get('user_id') == U and y.get('lead_id') and y['lead_id'] not in joined and y['lead_id'] not in it_leads \
                and not (y.get('title') or '').lower().startswith('canceled') and _setter_mtg(y):
            booked[y['lead_id']].append(pt(y['date_created']))
    for l, its in booked.items():
        lm = _q(get_all, '/activity/meeting/', {'lead_id': l})
        for y in lm: y['_t'] = pt(y['date_created'])
        if any(y.get('user_id') == U and _setter_mtg(y) and (z := _in_zoom(y)) and z[2] for y in lm): continue
        cl = sorted([x for x in lm if x.get('user_id') in CLOSERS and x.get('user_id') != U and not _dead_meeting(x)
                     and day_bounds(start)[0] <= x['_t'] < b and x['_t'] > min(its)], key=lambda x: x['_t'])
        if not cl: continue
        oc = _q(get_all, '/activity/call/', {'lead_id': l})
        conv = _conversations(oc, [])
        for x in cl:
            if any(y.get('user_id') in CLOSERS and y['_t'] < min(its) and same_person(y, x) for y in lm): break
            ct = [t for t in conv if min(its) < t <= x['_t'] and x['_t'] - t <= IN_WINDOW]
            if ct:
                phone.append(dict(lead_id=l, name=(x.get('title') or '').split(' and ')[0].strip() or l, set_t=x['_t'],
                                  closer=x.get('user_name') or '', call_t=max(ct)))
                break
    # Dec 9, 2026 (Sheila): one set per person, like one call per person (Dec 2). Two lead records for the same person can
    # each hold a copy of the setter's call and the closer booking (Anthony Contreras, Jose, Dec 2): same lead name and
    # same closer-call start is one set; the other lead ids go in 'dupes'.
    one = {}
    for s in sorted(out, key=lambda s: s['set_t']):
        k = (' '.join((s['name'] or '').lower().split()), s['meeting'].get('starts_at'))
        if k in one: one[k].setdefault('dupes', []).append(s['lead_id'])
        else: one[k] = s
    out = list(one.values())
    return sorted(out, key=lambda s: s['set_t']), sorted(phone, key=lambda s: s['set_t'])


# Booked, scheduled and live calls on the setter's own calendar (Sheila, Nov 23, 2026). Tracked tiles, no target.
# For the call day D, counted by lead (one per lead per day):
#   Booked: every lead with a call on the setter's calendar that starts on D, canceled or not. Every call on their
#     calendar counts (intro calls and the setter's follow-ups). A rebooked call counts again on its new day.
#   Scheduled: booked, minus calls canceled or asked to be rescheduled before D, minus reschedules asked on D before the
#     start time. A cancel on D, or a reschedule asked after the start, stays in: it is a no-show.
#     A reschedule is the call canceled with a new call booked for the same lead within RESCHED_GAP of the cancel, or a
#     text or email from the lead asking to move it (RESCHED_RE). A cancel is the call canceled with nothing rebooked,
#     or a message saying they can't make it or want to cancel (CANCEL_RE). Close has no cancel time, so a canceled
#     call's last update (date_updated) stands for it.
#   Live: the lead joined the Zoom (_in_zoom). A live call always counts as scheduled.
RESCHED_GAP = dt.timedelta(minutes=30)
RESCHED_RE = re.compile(r"resched|re-sched|another (day|time)|different (day|time)|other (day|time)|later (date|time)|"
                        r"\bmove (it|the call|our call|the meeting|our meeting|to)\b|\bpush (it|the call|our call|back|to)\b|"
                        r"(can|could) we (do|move|push|switch|change)", re.I)
CAL_MAIL = re.compile(r"^\s*(new event|accepted|declined|updated|canceled|cancelled|invitation|event accepted|event canceled)", re.I)


def _own_words(txt):
    """The lead's own words in an email: quoted earlier messages ("On ... wrote:", "> ...") cut off."""
    txt = re.split(r"\n\s*On .{0,200}?wrote:|\n>", txt or '', maxsplit=1, flags=re.S)[0]
    return txt[:1500]
CANCEL_RE = re.compile(r"\bcancel|can'?t make|cannot make|won'?t (be able to )?make|not (be )?able to make|"
                       r"unable to (make|attend|join)|no longer (interested|able|available)", re.I)


# Approved corrections (Sheila, Nov 23, 2026): when a setter disputes a number in their card's Slack thread and Sheila or
# Jay agree, the routine records a one-off fix in kit/inbound_corrections.json (a rule change goes in the docs and the
# code instead). Each entry: {"setter", "day", "lead_id", "lead", "what", "field", "value", "reason", "thread",
# "approved_by"}. what = "call" (field: scheduled | live, value true/false), "set" (field: exclude, value true: not
# the setter's set), "step" (field: email | note | day_before | morning_of, value true/false: done or missed) or
# "price" (field: exclude, value true: drop Messi's price hit on this lead that day, e.g. a setter's own self-set
# closing call, where quoting the fee is allowed; matched by lead_id or name, like _match) or "booking" (field: exclude,
# value true: drop Messi's direct-to-closer booking alert on this lead, counted on that day, e.g. a closer-specific link
# the lead asked for; Dec 11, 2026, Sheila: Tom Flynn, Jose, Dec 10).
def corrections(key):
    p = os.path.join(os.path.dirname(os.path.abspath(globals().get('__file__', 'kit/inbound.py'))), 'inbound_corrections.json')
    for p in (p, os.path.join('kit', 'inbound_corrections.json'), 'inbound_corrections.json'):
        if os.path.exists(p):
            return [c for c in json.load(open(p)) if c.get('setter') == key]
    return []


# Dec 9, 2026 (Sheila): when Close's Zoom data misses the real call. Close keeps one Zoom session per meeting, with who
# joined it. When the setter opens the room, leaves, and opens it again, Close can keep only the first, empty session and
# never pick up the second (Faizan Hashmani, Nick, Dec 8: a 17-second session with Nick alone in Close; the real call,
# 4:58 to 5:23pm ET, only in the Zoom recordings). _in_zoom() is _zoom() for the inbound cards, with two additions:
#   1. Recording: the lead counts as having joined when the meeting's Zoom recordings hold a session of REC_MIN or more
#      that starts between 15 minutes before the call's start and its scheduled end, and that Close's attendee list
#      doesn't cover (a different session). A session Close does describe, with only the setter in it, stays a no-show.
#   2. An approved correction (what "call", field "live", value true) for the lead on the call's day: the call is live
#      for the sets and intro calls too, not only the blue tiles.
REC_MIN = dt.timedelta(minutes=5)


def _in_zoom(x):
    z = _zoom(x)
    if (z and z[2]) or not x.get('starts_at'): return z
    s0 = pt(x['starts_at']); e0 = s0 + dt.timedelta(seconds=x.get('duration') or 900)
    segs = set()
    for i in x.get('integrations') or []:
        if (i or {}).get('integration_name') != 'zoom': continue
        for art in i.get('artifacts') or []:
            ad = (art or {}).get('artifact_data') or {}
            if ad.get('starts_at') and ad.get('ends_at'): segs.add((pt(ad['starts_at']), pt(ad['ends_at'])))
    for a, b in sorted(segs):
        if b - a < REC_MIN or not (s0 - dt.timedelta(minutes=15) <= a <= e0): continue
        if z and a < z[1] and z[0] < b: continue     # Close describes this session: its attendee list stands
        return a, b, ['(Zoom recording; Close has no attendee list)']
    for c in CORR:
        if c.get('what') == 'call' and c.get('field') == 'live' and c.get('value') and c.get('lead_id') == x.get('lead_id') \
                and c.get('day') == etd(s0).isoformat():
            return s0, e0, ['(approved correction)']
    return z


def setter_meetings(D, U, back=90):
    """Every meeting on the setter's own calendar created in the `back` days up to the end of D (with a lead and a start)."""
    a, b = day_bounds(D)
    utc = lambda t: t.astimezone(UTC).strftime('%Y-%m-%dT%H:%M:%SZ')
    ms = get_all('/activity/meeting/', {'user_id': U, 'date_created__gte': utc(a - dt.timedelta(days=back)),
                                        'date_created__lt': utc(b)})
    return [x for x in ms if x.get('user_id') == U and x.get('lead_id') and x.get('starts_at') and _setter_mtg(x)]


def call_counts(D, U, ms=None):
    a, b = day_bounds(D)
    if ms is None: ms = setter_meetings(D, U)
    ms = [x for x in ms if pt(x['date_created']) < b]
    byl = collections.defaultdict(list)
    for x in ms:
        if a <= pt(x['starts_at']) < b: byl[x['lead_id']].append(x)
    rows = []
    for l, xs in byl.items():
        name = (xs[0].get('title') or '').replace('Canceled:', '').split(' and ')[0].strip()
        live = any((z := _in_zoom(x)) and z[2] for x in xs)
        alive = [x for x in xs if not _dead_meeting(x)]
        start = min(pt(x['starts_at']) for x in (alive or xs))
        why = None
        if not alive:          # every call that day canceled
            x = max(xs, key=lambda x: pt(x.get('date_updated') or x['date_created']))
            ct = pt(x.get('date_updated') or x['date_created'])
            lm = _q(get_all, '/activity/meeting/', {'lead_id': l})
            rebooked = any(y.get('id') != x.get('id') and abs(pt(y['date_created']) - ct) <= RESCHED_GAP
                           and y.get('user_id') == U and _setter_mtg(y) for y in lm)
            if etd(ct) < D: why = 'rescheduled before the call day' if rebooked else 'canceled before the call day'
            elif rebooked and ct < start: why = 'rescheduled before the call'
        if why is None and not live and alive:   # moved on the calendar: a new call booked with the setter before this one
            lm = _q(get_all, '/activity/meeting/', {'lead_id': l})
            nb = [pt(y['date_created']) for y in lm if y.get('user_id') == U and _setter_mtg(y) and y.get('starts_at') and pt(y['starts_at']) >= b
                  and not _dead_meeting(y) and min(pt(x['date_created']) for x in alive) < pt(y['date_created']) < start]
            if nb: why = 'rescheduled before the call day' if etd(min(nb)) < D else 'rescheduled before the call'
        if why is None and not live:   # a text or email asking to cancel or move it
            booked_t = min(pt(x['date_created']) for x in xs)
            msgs = [(pt(m.get('date_sent') or m['date_created']), (m.get('text') or m.get('body_text') or m.get('subject') or ''))
                    for m in _q(get_all, '/activity/sms/', {'lead_id': l, '_fields': 'id,date_created,date_sent,direction,text'})
                    if m.get('direction') == 'inbound'] + \
                   [(pt(m.get('date_sent') or m['date_created']), _own_words(m.get('body_text')))
                    for m in _q(get_all, '/activity/email/', {'lead_id': l, '_fields': 'id,date_created,date_sent,direction,subject,body_text'})
                    if m.get('direction') == 'incoming' and not CAL_MAIL.match(m.get('subject') or '')]   # not calendar notices
            for t, txt in sorted(msgs):
                if not (booked_t <= t < start): continue
                if t < a and (RESCHED_RE.search(txt) or CANCEL_RE.search(txt)):
                    why = 'asked to cancel or move it before the call day (message)'; break
                if a <= t and RESCHED_RE.search(txt):
                    why = 'asked to reschedule before the call (message)'; break
        sched = live or why is None
        row = dict(lead=name or l, lead_id=l, start=start.astimezone(ET).strftime('%-I:%M%p').lower(),
                   booked=True, scheduled=sched, live=live, removed=None if sched else why)
        for c in CORR:   # approved corrections (Sheila or Jay) for this lead and day
            if c.get('what') == 'call' and c.get('lead_id') == l and c.get('day') == D.isoformat() and c.get('field') in ('scheduled', 'live'):
                row[c['field']] = bool(c['value']); row['corrected'] = c.get('reason')
                if row['live']: row['scheduled'] = True
                row['removed'] = None if row['scheduled'] else (row['removed'] or c.get('reason'))
        rows.append(row)
    # Dec 2, 2026 (Sheila): one call per person. Close can hold two or three lead records for the same person, each with
    # its own copy of the same calendar booking (Darryl Tyson, Jose, Nov 13: three leads, one 11am call). Rows with the
    # same name and start time are one call: live or scheduled if any copy is; the other lead ids go in 'dupes'.
    one = {}
    for r in rows:
        k = (' '.join((r['lead'] or '').lower().split()), r['start'])
        if k not in one: one[k] = r; continue
        m = one[k]; m.setdefault('dupes', []).append(r['lead_id'])
        m['live'] = m['live'] or r['live']; m['scheduled'] = m['scheduled'] or r['scheduled'] or m['live']
        if m['scheduled']: m['removed'] = None
    rows = sorted(one.values(), key=lambda r: r['lead'])
    return dict(booked=len(rows), scheduled=sum(r['scheduled'] for r in rows), live=sum(r['live'] for r in rows),
                rows=rows)


def run_inbound(D, key, flags_dir=None, now=None):
    global BALI, STEPS_FROM, HANDOFF_MIN, SETTER, CLOSES_FROM, EVENTS
    cfg = IN_SETTERS[key]
    if not cfg.get('user'): resolve_users(IN_SETTERS)   # Dec 4, 2026: Nick isn't in Close yet
    U = cfg['user']; now = now or dt.datetime.now(UTC)
    EVENTS = SETTER_EVENTS if cfg.get('events') == 'setter' else None
    FROM = IN_FROM
    if cfg.get('gate'):   # Dec 4, 2026 (Sheila): Nick and Justin start with their first activity in Close
        if not U: return _inactive(D, key, 'not in Close yet')
        f = first_activity(key)
        if not f or f > D: return _inactive(D, key, 'no setter activity in Close yet')
        FROM = max(IN_FROM, f)
    res = dict(key=key, name=cfg['name'], date=D.isoformat(), draw=cfg['draw'], active=True)
    # outbound tile (Jose and Jordan): closes / outbound sets since they started outbound (Oct 20), every list
    if cfg['outbound']:
        use_setter(key)
        osets = closer_sets(D); ocl = closes_to_date(D); since = CLOSES_FROM.isoformat()
    # Dec 2, 2026 (Sheila): Jordan's Incomplete Typeform sets leave his inbound card too, from the Dec 3 run (Jose's since Nov 20)
    # Dec 4, 2026: Nick's too (he will dial Incomplete Typeform leads)
    it_leads = list_leads(U, AB_USER_FIELD) if key in ('jose', 'jordan', 'nick') else set()
    BALI = U; SETTER = dict(key=key, name=cfg['name']); STEPS_FROM = FROM
    if cfg['outbound']:
        # Nov 26, 2026 (Sheila): an inbound set (from Nov 16) is not also an outbound set, and its close is not an
        # outbound close
        ins, _ = inbound_sets(D, U, IN_FROM, it_leads)
        in_ids = {x['lead_id'] for x in ins}; in_names = {_ln(x['name']) for x in ins}
        osets = [x for x in osets if x[1] not in in_ids]
        ocl = [r for r in ocl if _ln(r.get('lead')) not in in_names]
        res['outbound'] = dict(sets=len(osets), closes=len(ocl), since=since, closes_names=[r.get('lead') for r in ocl])
    mon = _monday(D); start = max(min(mon, D) - dt.timedelta(days=IN_LOOK), IN_FROM - dt.timedelta(days=IN_LOOK))
    global CORR
    CORR = corrections(key)
    sets, phone = inbound_sets(D, U, start, it_leads)
    res['phone_flags'] = [dict(lead_id=x['lead_id'], name=x['name'], closer=x['closer'], set_day=etd(x['set_t']).isoformat(),
                               call_at=x['call_t'].isoformat(), booked_at=x['set_t'].isoformat()) for x in phone]
    drop = {(c['lead_id'], c.get('day')) for c in CORR if c.get('what') == 'set' and c.get('field') == 'exclude' and c.get('value')}
    sets = [x for x in sets if (x['lead_id'], etd(x['set_t']).isoformat()) not in drop and (x['lead_id'], None) not in drop]
    # handoff steps for every set: email and note on the set day; reminders on their due days (lead_steps in bali_show.py).
    # Inbound: the handoff email counts when it goes out by the end of the set day (Sheila, Nov 19, 2026), not within an hour.
    ledger = []
    for s in sets:
        r = lead_show(s['lead_id'], s['set_t'], D, now)
        HANDOFF_MIN = max(60, int((day_bounds(etd(s['set_t']))[1] - s['set_t']).total_seconds() // 60))
        st = lead_steps(s['lead_id'], s['name'], s['set_t'], r['meetings'], D, r.get('showed_at'))
        for dl in s.get('dupes') or []:   # one set per person (Dec 9, 2026): a step done on any copy of the lead counts
            r2 = lead_show(dl, s['set_t'], D, now)
            done2 = {(y['step'], y['due']) for y in lead_steps(dl, s['name'], s['set_t'], r2['meetings'], D, r2.get('showed_at')) if y.get('done')}
            for y in st:
                if (y['step'], y['due']) in done2: y['done'] = True
        for c in CORR:   # approved corrections to a handoff step
            if c.get('what') == 'step' and c.get('lead_id') == s['lead_id']:
                for y in st:
                    if y['step'] == c.get('field') and (not c.get('day') or y['due'].isoformat() == c['day']):
                        y['done'] = bool(c['value'])
        s['steps'] = st; s['call'] = None
        live = [x for x in r['meetings'] if not _dead(x) and _start(x) >= s['set_t']]
        if live: s['call'] = _start(live[0])
        ledger.append(s)
    HANDOFF_MIN = 60
    # intro calls taken per day this week: Zooms on the setter's calendar that a lead joined
    a, b = day_bounds(D); zoom_by_day = collections.defaultdict(list)
    for y in get_all('/activity/meeting/', {'user_id': U, 'date_created__gte': (day_bounds(mon)[0] - dt.timedelta(days=IN_LOOK)).astimezone(UTC).strftime('%Y-%m-%dT%H:%M:%SZ'),
                                             'date_created__lt': b.astimezone(UTC).strftime('%Y-%m-%dT%H:%M:%SZ')}):
        if y.get('user_id') != U or _dead_meeting(y) or not _setter_mtg(y): continue
        z = _in_zoom(y)
        # one Zoom per session (Dec 9, 2026): copies of the same call on two lead records of one person count once
        if z and z[2] and day_bounds(mon)[0] <= z[0] < b and not any(w[0] == z[0] and w[1] == z[1] for w in zoom_by_day[etd(z[0])]):
            zoom_by_day[etd(z[0])].append(z)
    # each weekday Mon..D: sets, handoff steps due, price and booking flags, verdict.
    # Nov 27, 2026 (Sheila): a day the setter took off (#sales-time-off) is "pto": no card, "-" in the week, "Day off" in
    # the tracker. A weekday with no intro calls, no sets and no steps due is "none" ("No calls"), not "not compliant".
    # Neither is compliant or a miss; Sheila or Jay decide the draw week in the tracker.
    days = []
    book_by_day = _booking_by_day(flags_dir, key, start, D, ledger, it_leads)
    week_ms = setter_meetings(D, U)
    for i in range((D - mon).days + 1):
        d = mon + dt.timedelta(days=i)
        # Dec 3, 2026 (Sheila): a Saturday or Sunday is kept only when it is D itself (the Monday run saves both for the
        # Sunday-to-Saturday setter review). Its calls and sets are counted; it is never judged ("weekend").
        weekend = d.weekday() > 4
        if weekend and d != D: continue
        due = [x for s in ledger for x in s['steps'] if x['due'] == d]
        fl = _flags_for(flags_dir, d, key)
        ph = _price_kept(_mine(fl['price']['hits'], key), d); bh = book_by_day.get(d, [])
        n_sets = sum(1 for s in ledger if etd(s['set_t']) == d)
        n_canc = sum(1 for s in ledger if etd(s['set_t']) == d and s.get('canceled'))
        hand_ok = all(x['done'] for x in due)
        calls = len(zoom_by_day.get(d, []))
        idle = not calls and not n_sets and not due
        pto = key in fl['off']
        # Dec 4, 2026 (Sheila): check whether the setter worked before trusting #sales-time-off. Jose filed Dec 3 off,
        # forgot to cancel it, and took 3 intro calls and did 2 handoff steps: he got a day-off line instead of his card.
        # Any work that day (an intro call taken, a set, a handoff step done, or a Messi flag) means it is judged as usual.
        worked = bool(calls or n_sets or ph or bh or any(x['done'] for x in due))
        if pto and not worked and d >= FROM and not weekend: worked = did_work_in_close(key, d)   # only on a filed day off
        if d < FROM: v = 'off'
        elif weekend: v = 'weekend'
        elif pto and not worked: v = 'pto'
        elif ph or bh or not hand_ok: v = 'no'
        elif idle: v = 'none'
        elif not fl['price']['checked'] or not fl['booking']['checked']: v = 'unchecked'
        else: v = 'yes'
        cc = call_counts(d, U, week_ms) if d >= FROM else None   # booked, scheduled, live (Sheila, Nov 23, 2026)
        # Dec 4, 2026 (Sheila): Justin (gate 'daily') counts only on days he took setter calls: a setter-link call that
        # day, a set, or a handoff step due. Any other day is 'off' (no card, nothing saved), so his closer days stay out.
        if cfg.get('gate') == 'daily' and v != 'off' and not (n_sets or due or calls or (cc and cc['booked'])): v = 'off'
        days.append(dict(date=d.isoformat(), dow=d.strftime('%a'), verdict=v, sets=n_sets, sets_canceled=n_canc, steps_due=len(due), calls=calls, idle=idle, pto=pto,
                         booked=cc['booked'] if cc else None, scheduled=cc['scheduled'] if cc else None,
                         live=cc['live'] if cc else None, call_rows=cc['rows'] if cc else [],
                         steps_done=sum(x['done'] for x in due), price=ph, booking=bh,
                         price_checked=fl['price']['checked'], booking_checked=fl['booking']['checked'],
                         missed=[f"{STEP_SHORT_IN[x['step']]} for {x['lead']}" for x in due if not x['done']]))
    today = days[-1] if days and days[-1]['date'] == D.isoformat() else None
    res['days'] = days; res['today'] = today
    if today is None or today['verdict'] == 'off':   # Dec 4, 2026: no setter activity on D (Justin): no card for D
        res['active'] = False; res['inactive_reason'] = 'no setter calls that day'
    # day off on D (Sheila, Nov 27, 2026): the routine posts "<name> took <day> off - no calls" instead of this card
    res['day_off'] = bool(today and today['verdict'] == 'pto')
    res['sets_today'] = sum(1 for s in ledger if etd(s['set_t']) == D)
    res['sets_week'] = sum(1 for s in ledger if mon <= etd(s['set_t']) <= D)
    res['sets_canceled_today'] = sum(1 for s in ledger if etd(s['set_t']) == D and s.get('canceled'))
    # table rows: sets made on D, then earlier sets with a reminder due on D
    flags = _flags_for(flags_dir, D, key)
    ph = _price_kept(_mine(flags['price']['hits'], key), D); bh = book_by_day.get(D, [])
    rows = []
    for s in ledger:
        sd_ = etd(s['set_t'])
        due_d = [x for x in s['steps'] if x['due'] == D]
        if sd_ != D and not any(x['step'] in ('day_before', 'morning_of') for x in due_d): continue
        cell = {}
        for k in ('email', 'note', 'day_before', 'morning_of'):
            xs = [x for x in s['steps'] if x['step'] == k]
            x = next((y for y in xs if y['due'] == D), None) or (xs[0] if xs else None)
            if x is None: cell[k] = 'later' if k in ('day_before', 'morning_of') else 'na'
            elif x['due'] > D: cell[k] = 'later'
            elif x['due'] == D: cell[k] = 'ok' if x['done'] else 'miss'
            else: cell[k] = 'ok_prev' if x['done'] else 'miss_prev'
        row = dict(lead=s['name'], lead_id=s['lead_id'], group='today' if sd_ == D else 'earlier',
                   call=_when(s['call']) if s['call'] else '', cells=cell)
        if sd_ == D:
            p = [h for h in ph if _match(h, s['lead_id'], s['name'])]
            b_ = [h for h in bh if _match(h, s['lead_id'], s['name'])]
            row['price'] = 'miss' if p else ('ok' if flags['price']['checked'] else 'unchecked')
            row['price_time'] = (p[0].get('time') or '') if p else ''
            row['booking'] = 'miss' if b_ else ('ok' if flags['booking']['checked'] else 'unchecked')
        rows.append(row)
    rows.sort(key=lambda r: (r['group'] != 'today', r['lead']))
    res['rows'] = rows
    # every inbound set in the look-back window, for Supabase (inbound_sc_sets)
    res['ledger'] = [dict(lead_id=x['lead_id'], name=x['name'], closer=x['closer'], set_at=x['set_t'].isoformat(),
                          set_day=etd(x['set_t']).isoformat(), canceled=bool(x.get('canceled')), call_at=x['call'].isoformat() if x.get('call') else None,
                          steps=[dict(step=y['step'], due=y['due'].isoformat(), done=y['done']) for y in x['steps']])
                     for x in ledger]
    # leads Messi flagged that aren't sets on the table (price came up on a call that didn't book)
    today_rows = [r for r in rows if r['group'] == 'today']
    res['price_other'] = [h for h in ph if not any(_match(h, r['lead_id'], r['lead']) for r in today_rows)]
    res['booking_other'] = [h for h in bh if not any(_match(h, r['lead_id'], r['lead']) for r in today_rows)]
    res['price'] = dict(checked=flags['price']['checked'], hits=ph)
    res['booking'] = dict(checked=flags['booking']['checked'], hits=bh)
    zz = zoom_by_day.get(D, [])
    res['calls_taken'] = len(zz)
    res['calls'] = call_counts(D, U, week_ms)   # booked, scheduled and live calls (Sheila, Nov 23, 2026)
    clk = lambda t: t.astimezone(ET).strftime('%-I:%M%p').lower()
    res['span'] = f"{clk(min(z[0] for z in zz))} to {clk(max(z[1] for z in zz))} ET" if zz else ''
    BALI = SETTERS['bali']['user'] if 'bali' in SETTERS else BALI
    return res


def _when(t):
    t = t.astimezone(ET); h = t.strftime('%-I') + (t.strftime(':%M') if t.minute else '') + t.strftime('%p').lower()
    return t.strftime('%a ') + h


STEP_SHORT_IN = dict(email='handoff email', note='closer note', day_before='day-before text', morning_of='day-of text')
