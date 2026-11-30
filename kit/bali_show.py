
# Show rate and the three handoff steps for Bali's daily scorecard (Sheila, Oct 13, 2026).
# Runs in the Composio workbench AFTER bali_metrics.py and bali_cover.py (uses their helpers).
# Entry point: run_show(D, m) adds m['show'] and returns m. The daily run calls m = run_show(D, run_cover(D)).
#
# Show rate (strict, Sheila Oct 13): leads who showed / leads Bali set to a closer, one per lead (a closer's later
# meeting with the same lead is the same set). Reschedules wait: a lead with a closer meeting still ahead is pending
# and counts on the date of that meeting. No-shows, cancels (lead or closer side) and reschedule requests with no
# new meeting booked count as not showed. A past meeting with no outcome logged yet is left out and listed.
# Main number: leads whose meeting fell in the 7 days ending D. Under it: every lead set since Sep 16.
# Handoff steps (from Oct 13, 2026): 1) the "Setter to Closer Handoff" email right after booking (or its subject line, or,
# from Nov 26, 2026, any one email to the lead and the closer that introduces them: _intro_email); 2) a reminder the
# day before the call; 3) a personal reminder the morning of the call when the lead hasn't responded.
# Step 4 (Sheila, Oct 15, 2026): a closer note in Close with the lead's background, written by the end of the booking day.
DISC_TYPE = 'actitype_4mIZqROw9obY6LQWDvGdtn'                   # closer's "002) Discovery Call" activity
DISC_OUT = 'custom.cf_d6Xh2R1rxhHkMoo76I3O19HJCVbdrmeSczYD1bpV1IK'  # its Call Outcome field
NOT_SHOWED = ('no show', 'cancel', 'reschedule request')
SHOWED_OPP = ('next 7 days', 'in month closing', 'long term', 'split pay', 'offer not presented', 'won')
NOSHOW_OPP = ('no show/cancel', 'reschedule request')
HANDOFF_TMPL = 'tmpl_GfFgB6tt3nD6WaAsfgT3R8ZyuRvR8x9PtryCNr2oDN2'   # "Setter to Closer Handoff"
HANDOFF_SUBJ = 'your smb deal hunter discovery call with'
HANDOFF_MIN = 60          # step 1 counts when the handoff email goes out within 60 min of the booking
STEPS_FROM = dt.date(2026, 10, 13)   # Sheila introduced the three steps on Oct 13, 2026
SHOW_TARGET = 90
PRE_DISC_TYPE = 'actitype_7eSCr8m78jZ35sh13poUg8'      # Bali's "001) Pre-Discovery Call" form
PRE_DISC_NOTES = 'custom.cf_Pu5ktC6m2Ad9Gu0UEpe3UtfXOvg9RoZmojurmx7G5GJ'   # its "Pre-Discov Call Notes" field
NOTE_MIN_CHARS = 40       # step 4: a closer note needs at least this much text (HTML tags stripped)
_SETS = {}
# Oct 21, 2026 (Sheila): one card per setter. 'since' = first day their Welcome Series dials count (sets so far, closes,
# show rate); handoff steps count from max(Oct 13, since).
# Work hours for speed to lead (Sheila, Oct 22, 2026): 8 hours each, in the setter's own time zone. A list of
# (from date, time zone, start, end, label); the last entry whose date is on or before D applies.
# Bali said 7am-5pm PT (10 hours), so his 8 come from when he actually dials (Sep 28 to Oct 21: 89% of his calls fell
# in 9am-5pm PT). Jose gave no hours, so his come from his dialing too (91% in 10:30am-6:30pm ET).
# Jordan: 9am-4:30pm MT plus his extra hour, counted to 5pm MT; from Nov 1 he works Central time, same hours.
SETTERS = dict(
    bali=dict(name='Bali', user='user_c0wPSKtEPsqkIh08OnjiGaj6XHeFBjGSp2jyVxAggDl', since=dt.date(2026, 9, 16),
              hours=[(dt.date(2026, 9, 16), 'America/Los_Angeles', '09:00', '17:00', 'PT')]),
    # merge_ab (Sheila, Nov 11, 2026): the setter's Abandoned Typeform leads count on their Welcome Series card
    # speed_min (Sheila, Nov 16, 2026): speed to lead within 20 minutes for Jose and Jordan (the draw KPI); default 15
    jose=dict(name='Jose', speed_min=20, user='user_msFtSHmZcoRAYvHX8aGrnygBzOy4u1GnLrRSFfIdcgk', since=dt.date(2026, 10, 20), merge_ab=True,
              hours=[(dt.date(2026, 10, 20), 'America/New_York', '10:30', '18:30', 'ET')]),
    # Nov 20, 2026 (Sheila): Jose's Incomplete Typeform outbound card, his only outbound since the inbound switch.
    # ab_only: only his "Incomplete Typeform User" leads (ONLY in bali_metrics.py). Tracked only, no draw (build.py CARDS).
    jose_it=dict(name='Jose', speed_min=20, user='user_msFtSHmZcoRAYvHX8aGrnygBzOy4u1GnLrRSFfIdcgk', since=dt.date(2026, 11, 11), ab_only=True,
                 hours=[(dt.date(2026, 10, 20), 'America/New_York', '10:30', '18:30', 'ET')]),
    jordan=dict(name='Jordan', speed_min=20, user='user_3IrYZLUcCBZrg2mb49wCybrxGBFTCxa5eqTHhE1ApuC', since=dt.date(2026, 10, 20), merge_ab=True,
                hours=[(dt.date(2026, 10, 20), 'America/Denver', '09:00', '17:00', 'MT'),
                       (dt.date(2026, 11, 1), 'America/Chicago', '09:00', '17:00', 'CT')]))
SETTER = dict(key='bali', **SETTERS['bali'])

def use_setter(key):
    """Point every helper at one setter: their Close user (BALI), their list (LIST) and their start dates.
    Call before run_cover / run_show / week, and again before switching setters."""
    global BALI, LIST, EXCLUDE, CLOSES_FROM, STEPS_FROM, SETTER, AB_MERGE, AB_LIST, ONLY
    s = SETTERS[key]
    BALI = s['user']; LIST = list_leads(s['user']); CLOSES_FROM = s['since']
    ab = list_leads(s['user'], AB_USER_FIELD)
    AB_MERGE = bool(s.get('merge_ab') or s.get('ab_only')); AB_LIST = ab if AB_MERGE else set(); ONLY = None
    if s.get('ab_only'):   # Nov 20, 2026 (Sheila): Incomplete Typeform leads only (Jose's outbound card)
        LIST = set(ab); EXCLUDE = None; ONLY = set(ab)
    elif AB_MERGE:   # Nov 11, 2026 (Sheila): Jose's and Jordan's Abandoned Typeform leads count on their card
        LIST = LIST | ab; EXCLUDE = None
    else:          # Oct 28, 2026 (Sheila): Bali's Abandoned Typeform leads stayed off his card (they had their own)
        EXCLUDE = ab
    STEPS_FROM = max(dt.date(2026, 10, 13), s['since']); SETTER = dict(key=key, **s)
    _SETS.clear()

def closer_sets(D):
    """Every closer call from Bali's pickups, Sep 16 through D, per day: [(date, lead_id, name, meeting)].
    Same rule as _bookings in bali_metrics.py (memoized: closer_sets_to_date below uses it too)."""
    if D in _SETS: return _SETS[D]
    data = load(D, back=(D - CLOSES_FROM).days)
    byl = _byl(data['calls']); out = []
    for i in range((D - CLOSES_FROM).days + 1):
        d = CLOSES_FROM + dt.timedelta(days=i); a, b = day_bounds(d)
        cl, _, names = _bookings(d, data, byl)
        for l in cl:
            x = sorted([y for y in data['meetings'] if y.get('lead_id') == l and a <= y['_t'] < b
                        and y.get('user_id') in CLOSERS], key=lambda y: y['_t'])
            nm = (x[0].get('title') or '').split(' and ')[0].strip() if x else l
            out.append((d, l, nm, x[0] if x else None))
    _SETS[D] = out
    return out

def closer_sets_to_date(D):
    """Replaces the bali_cover.py version with the same output, built from closer_sets (no second Close pull)."""
    out = [dict(date=d.isoformat(), name=nm) for d, l, nm, x in closer_sets(D)]
    return dict(count=len(out), since=CLOSES_FROM.isoformat(), list=out)

def _start(x): return pt(x['starts_at']) if x.get('starts_at') else x['_t']
def _dead(x): return (x.get('status') or '') in ('canceled', 'declined-by-lead', 'declined-by-org') or \
    (x.get('title') or '').lower().startswith('canceled')

def lead_show(l, set_t, D, now):
    """One lead's show status as of now, for meetings up to the end of D.
    Returns dict(status=showed|missed|pending|unlogged, date=ET date it counts on, meetings=[...])."""
    endD = day_bounds(D)[1]
    ms = [x for x in _q(get_all, '/activity/meeting/', {'lead_id': l}) if x.get('user_id') in CLOSERS]
    for x in ms: x['_t'] = pt(x['date_created'])
    ms = sorted([x for x in ms if x['_t'] >= set_t - dt.timedelta(minutes=1)], key=_start)
    ca = [c for c in _q(get_all, '/activity/custom/', {'lead_id': l})
          if c.get('custom_activity_type_id') == DISC_TYPE and pt(c['date_created']) >= set_t]
    osc = [o for o in _q(get_all, '/activity/status_change/opportunity/', {'lead_id': l}) if pt(o['date_created']) >= set_t]
    ev_show = [pt(c['date_created']) for c in ca if (c.get(DISC_OUT) or '').strip().lower() not in NOT_SHOWED and c.get(DISC_OUT)]
    ev_show += [pt(o['date_created']) for o in osc if (o.get('new_status_label') or '').lower().startswith(SHOWED_OPP)]
    past = [x for x in ms if _start(x) < endD]
    if ev_show:
        t = min(ev_show)
        att = [x for x in ms if _start(x) <= t] or past or ms
        # showed_at: start of the first discovery call the lead attended (Sheila, Nov 18, 2026: closer meetings that
        # start after it are follow-ups, and lead_steps owes the setter no reminders for them)
        return dict(status='showed', date=etd(_start(att[-1])) if att else etd(t), meetings=ms,
                    showed_at=_start(att[-1]) if att else t)
    ahead = [x for x in ms if _start(x) >= endD and not _dead(x)]
    if ahead: return dict(status='pending', date=etd(_start(ahead[0])), meetings=ms)
    if not past: return dict(status='pending', date=None, meetings=ms)
    last = past[-1]
    ev_no = any((c.get(DISC_OUT) or '').strip().lower() in NOT_SHOWED for c in ca) or \
        any((o.get('new_status_label') or '').lower().startswith(NOSHOW_OPP) for o in osc) or \
        (last.get('status') or '') in ('canceled', 'declined-by-lead') or (last.get('title') or '').lower().startswith('canceled')
    # 'declined-by-org' alone (the closer's calendar declined) is not proof the lead didn't show: it stays unlogged
    return dict(status='missed' if ev_no else 'unlogged', date=etd(_start(last)), meetings=ms)

def _sent_at(x):
    """When an email or text actually went out. A scheduled one is created in Close when the setter schedules it
    (often the evening before) and sent later, so its send time, not date_created, decides which day it counts on
    (Sheila, Oct 28, 2026: a morning-of text scheduled the night before counts as the morning-of reminder)."""
    for k in ('date_sent', 'date_scheduled'):
        if x.get(k): return pt(x[k])
    return pt(x['date_created'])

def _touch(l):
    """Bali's outbound emails, texts and calls on a lead, the lead's inbound emails and texts, and when the lead accepted
    a calendar invite (an incoming email whose subject starts "Accepted:", Google Calendar's reply to the closer that
    Close logs on the lead; Sheila, Nov 16, 2026)."""
    em = _q(get_all, '/activity/email/', {'lead_id': l, '_fields': 'id,date_created,date_sent,date_scheduled,direction,user_id,subject,template_id,status,to,cc,bcc,body_text'})
    sm = _q(get_all, '/activity/sms/', {'lead_id': l, '_fields': 'id,date_created,date_sent,date_scheduled,direction,user_id,status'})
    ca = _q(get_all, '/activity/call/', {'lead_id': l, '_fields': 'id,date_created,direction,user_id,call_method'})
    sent = lambda s: s.get('status') not in ('draft', 'error', 'failed', 'scheduled', 'outbox')   # not sent yet: left out
    mine = [_sent_at(x) for x in em if x.get('user_id') == BALI and x.get('direction') == 'outgoing' and sent(x)]
    mine += [_sent_at(x) for x in sm if x.get('user_id') == BALI and x.get('direction') == 'outbound' and sent(x)]
    mine += [pt(x['date_created']) for x in ca if x.get('user_id') == BALI and x.get('direction') == 'outbound'
             and x.get('call_method') != 'external']
    handoff = [_sent_at(x) for x in em if x.get('user_id') == BALI and x.get('direction') == 'outgoing' and sent(x)
               and (x.get('template_id') == HANDOFF_TMPL or HANDOFF_SUBJ in (x.get('subject') or '').lower())]
    inbound = [pt(x['date_created']) for x in em if x.get('direction') == 'incoming'
               and not re.match(r'(new event|accepted|declined|updated|canceled|invitation)', (x.get('subject') or '').lower())]
    inbound += [pt(x['date_created']) for x in sm if x.get('direction') == 'inbound']
    accepted = [pt(x['date_created']) for x in em if x.get('direction') == 'incoming'
                and (x.get('subject') or '').strip().lower().startswith('accepted:')]
    intro = [x for x in em if x.get('user_id') == BALI and x.get('direction') == 'outgoing' and sent(x)]   # 3rd check
    return sorted(mine), sorted(handoff), sorted(inbound), sorted(accepted), intro

CO_DOMAIN = '@smbdealhunter.xyz'
_CLOSER_MAIL = {}
def _closer_mail():
    """Closer user id -> (their Close login email, first name), from the org's users. Fetched once per run."""
    if not _CLOSER_MAIL:
        for u in _q(get_all, '/user/', {}):
            if u.get('id') in CLOSERS and u.get('email'):
                _CLOSER_MAIL[u['id']] = (u['email'].strip().lower(), (u.get('first_name') or '').strip().lower())
    return _CLOSER_MAIL

def _addr(a):
    m = re.search(r'<([^>]+)>', a or ''); return (m.group(1) if m else (a or '')).strip().lower()

def _intro_email(x, closers):
    """Third way the handoff email counts (Sheila, Nov 26, 2026), on top of the template and the subject line: the
    setter sent one email to both the lead and the closer, and its content introduces the lead to the closer. In
    code: the lead (an address outside smbdealhunter.xyz) and the closer booked on this set are both on To, CC or
    BCC, and the subject or body names that closer and the call (call, meeting or Zoom). Jose's Nov 25 email to
    Ravi Patel, CC Omar, with his own subject line, was marked missed before this."""
    to = {_addr(a) for k in ('to', 'cc', 'bcc') for a in (x.get(k) or [])}
    if not any(a and not a.endswith(CO_DOMAIN) for a in to): return False
    names = [fn for u, (em, fn) in _closer_mail().items() if u in closers and em in to and fn]
    if not names: return False
    t = ((x.get('subject') or '') + ' ' + _strip(x.get('body_text') or '')).lower()
    return bool(re.search(r'\b(call|meeting|zoom)\b', t)) and any(re.search(r'\b' + re.escape(n) + r'\b', t) for n in names)

def _strip(s): return re.sub(r'<[^>]+>', ' ', s or '').strip()

def _closer_note(l, set_t):
    """Step 4 (Sheila, Oct 15, 2026): Bali wrote the lead's background in Close for the closer: a note, a call note or
    the notes field of his \"001) Pre-Discovery Call\" form, 40+ characters, from 24 hours before the booking to the
    end of the booking day (ET)."""
    lo = set_t - dt.timedelta(hours=24); hi = day_bounds(etd(set_t))[1]
    ok = lambda x: x.get('user_id') == BALI and lo <= pt(x['date_created']) < hi
    texts = [x.get('note') for x in _q(get_all, '/activity/note/', {'lead_id': l}) if ok(x)]
    texts += [x.get('note') for x in _q(get_all, '/activity/call/', {'lead_id': l, '_fields': 'id,date_created,user_id,note'}) if ok(x)]
    texts += [x.get(PRE_DISC_NOTES) for x in _q(get_all, '/activity/custom/', {'lead_id': l})
              if x.get('custom_activity_type_id') == PRE_DISC_TYPE and x.get('status') != 'draft' and ok(x)]
    return any(len(_strip(s)) >= NOTE_MIN_CHARS for s in texts)

def lead_steps(l, nm, set_t, meetings, D, showed_at=None):
    """The three handoff steps for one set lead, each with the ET date it was due. Only steps due Oct 13 or later,
    and through D. A step that isn't owed (call booked for the next day or the same day) is left out.
    showed_at: when the lead's first discovery call that showed started (lead_show). Closer meetings that start after
    it are follow-ups the closer confirms, so they owe no setter reminders (Sheila, Nov 18, 2026). Meetings up to and
    including that call, such as a rebook after a no-show, still do."""
    mine, handoff, inbound, accepted, intro = _touch(l); out = []
    if STEPS_FROM <= etd(set_t) <= D:
        lo, hi = set_t - dt.timedelta(minutes=10), set_t + dt.timedelta(minutes=HANDOFF_MIN)
        ok = any(lo <= t <= hi for t in handoff)
        if not ok:   # 3rd check (Sheila, Nov 26, 2026): one email to the lead and this set's closer that introduces them
            closers = {m.get('user_id') for m in meetings if m.get('date_created') and lo <= pt(m['date_created']) <= hi}
            closers = closers or {m.get('user_id') for m in meetings}
            ok = any(lo <= _sent_at(x) <= hi and _intro_email(x, closers) for x in intro)
        out.append(dict(step='email', due=etd(set_t), done=ok, lead=nm))
        out.append(dict(step='note', due=etd(set_t), done=_closer_note(l, set_t), lead=nm))   # Oct 15, 2026
    rem = {}                                        # reminders owed, by the ET day they are due
    for x in meetings:
        if _dead(x): continue
        if showed_at and _start(x) > showed_at: continue   # follow-up after the discovery call showed (Nov 18, 2026)
        s = _start(x); S = etd(s); booked = etd(x['_t'])
        info = dict(booked=booked.isoformat(), call=S.isoformat())
        # Day-before reminder: owed only when the call was booked 2+ days ahead. A call set for the next day (or the
        # same day) gets the morning-of reminder only, so the lead isn't contacted too often (Sheila, Nov 11, 2026).
        if booked < S - dt.timedelta(days=1):
            P = S - dt.timedelta(days=1); pa, pb = day_bounds(P)
            if STEPS_FROM <= P <= D:
                rem.setdefault(P, []).append(dict(step='day_before', due=P, done=any(pa <= t < pb for t in mine), lead=nm, **info))
        if booked < S:                              # morning-of reminder owed if he hasn't responded
            sa = day_bounds(S)[0]
            last = max([t for t in mine if t < sa] or [x['_t']])
            replied = any(last <= t < sa for t in inbound)
            # Nov 16, 2026 (Sheila): a lead who accepted the calendar invite (after this booking, before the call day)
            # owes no morning-of reminder either
            acc = any(x['_t'] <= t < sa for t in accepted)
            if not replied and not acc and STEPS_FROM <= S <= D:
                rem.setdefault(S, []).append(dict(step='morning_of', due=S, done=any(sa <= t < s for t in mine), lead=nm, **info))
    # One reminder per lead per day (Sheila, Nov 11, 2026). A lead with two live closer meetings (a second booking or a
    # reschedule the closer hasn't declined yet) was counted, and missed, twice: Lisa Song, Jordan, Solomon House on
    # Fri Nov 6 and Sat Nov 7. When both a morning-of and a day-before reminder fall on the same day, the morning-of one
    # is kept; it is done if any of that kind was done.
    for P in sorted(rem):
        xs = rem[P]; keep = [r for r in xs if r['step'] == 'morning_of'] or xs
        out.append(dict(keep[0], done=any(r['done'] for r in keep)))
    return out

def run_show(D, m, now=None):
    if not m.get('dialed'): return m
    now = now or dt.datetime.now(UTC)
    sets = closer_sets(D); seen = {}; rows = []; steps = []
    for d, l, nm, x in sets:
        if l in seen: continue                      # one set per lead: a later closer meeting is the same set
        seen[l] = 1
        set_t = x['_t'] if x else day_bounds(d)[0]
        r = lead_show(l, set_t, D, now)
        if r['status'] in ('showed', 'missed') and r['date'] and r['date'] > D:
            r['status'] = 'pending'                 # the meeting falls after D: not counted yet on this card
        rows.append(dict(lead=nm, lead_id=l, set=d.isoformat(), status=r['status'],
                         date=r['date'].isoformat() if r['date'] else None))
        steps += lead_steps(l, nm, set_t, r['meetings'], D, r.get('showed_at'))
    lo = (D - dt.timedelta(days=6)).isoformat(); hi = D.isoformat()
    win = [r for r in rows if r['date'] and lo <= r['date'] <= hi and r['status'] in ('showed', 'missed')]
    alln = [r for r in rows if r['status'] in ('showed', 'missed')]
    st = {}
    for k in ('email', 'note', 'day_before', 'morning_of'):
        s7 = [s for s in steps if s['step'] == k and lo <= s['due'].isoformat() <= hi]
        sd = [s for s in s7 if s['due'] == D]
        # due_on_day / done_on_day: the steps owed on D itself, for the "on <day>" check at the top of the show
        # rate tile (Sheila, Nov 6, 2026)
        st[k] = dict(due=len(s7), done=sum(s['done'] for s in s7),
                     due_on_day=len(sd), done_on_day=sum(s['done'] for s in sd),
                     missed_on_day=[s['lead'] for s in sd if not s['done']],
                     missed_7d=[s['lead'] for s in s7 if not s['done']])
    m['show'] = dict(
        target=SHOW_TARGET, window=[lo, hi],
        n7=len(win), showed7=sum(r['status'] == 'showed' for r in win),
        missed7=[r['lead'] for r in win if r['status'] == 'missed'],
        n_all=len(alln), showed_all=sum(r['status'] == 'showed' for r in alln),
        pending=[r['lead'] for r in rows if r['status'] == 'pending'],
        unlogged=[r['lead'] for r in rows if r['status'] == 'unlogged'],
        steps=st, steps_from=STEPS_FROM.isoformat(), rows=rows,
        # every step counted in the 7-day window, for checking a card by lead (not shown on the card)
        step_rows=[dict(s, due=s['due'].isoformat()) for s in steps if lo <= s['due'].isoformat() <= hi])
    m['setter'] = dict(key=SETTER['key'], name=SETTER['name'], since=CLOSES_FROM.isoformat())
    return m

# Weekly funnel on Jose's Monday Incomplete Typeform card (Sheila, Nov 30, 2026). The Monday card (day D = Friday) also
# shows the week that just ended, Sunday D-5 to Saturday D+1, as a funnel, each step a subset of the one before:
#   1 came in: every lead that entered the Incomplete Typeform bucket (AB_SEQ) that week, whoever's list it is on;
#   2 in his hours: of those, the ones on the setter's list that came in during his work hours (SETTERS 'hours',
#     Monday to Friday; days off from #sales-time-off left out);
#   3 dialed: of those, the ones he called after they came in, by the end of Saturday;
#   4 set: of those, the ones he set to a closer (closer_sets, same rule as every card) by the end of Saturday.
# Leads that came in outside his hours are counted on the side (came in, dialed, set). Entry time = first entry into
# the bucket; a lead that entered before the week is not new that week.
WEEK_FUNNEL = ('jose_it',)

def week_funnel(start, end, off=()):
    """start = Sunday, end = Saturday (dates). off = the setter's days off that week (dates). Returns the funnel dict."""
    a = day_bounds(start)[0]; b = day_bounds(end)[1]
    subs = get_all('/sequence_subscription/', {'sequence_id': AB_SEQ}, stop=lambda x: pt(x['date_created']) < a - dt.timedelta(days=30))
    first = {}
    for s in subs:
        if not s.get('lead_id'): continue
        t = pt(s['date_created'])
        if s['lead_id'] not in first or t < first[s['lead_id']]: first[s['lead_id']] = t
    came = {l: t for l, t in first.items() if a <= t < b}
    mine = {l: t for l, t in came.items() if ONLY is None or l in ONLY}
    def in_hours(t):
        d = etd(t)
        if d.weekday() >= 5 or d in off: return False
        wa, wb, _ = work_window(d)
        return wa <= t < wb
    inh = {l for l, t in mine.items() if in_hours(t)}
    data = load(end, back=(end - start).days + 1)
    byl = _byl(data['calls'])
    dialed = {l for l in mine if any(came[l] - dt.timedelta(minutes=1) <= c['_t'] < b for c in byl.get(l, []))}
    sets = {}
    for d, l, nm, x in closer_sets(end):
        if l in mine and d >= etd(came[l]) and l not in sets: sets[l] = nm
    out_h = set(mine) - inh
    _, _, lab = work_window(start + dt.timedelta(days=1))
    return dict(start=start.isoformat(), end=end.isoformat(), hours=lab, days_off=sorted(x.isoformat() for x in off),
                complete=dt.datetime.now(UTC) >= b,
                came_in=len(came), mine=len(mine), in_hours=len(inh), dialed=len(inh & dialed), set=len(inh & set(sets)),
                set_names=[sets[l] for l in sets if l in inh],
                outside=dict(came_in=len(out_h), dialed=len(out_h & dialed), set=len(out_h & set(sets)),
                             set_names=[sets[l] for l in sets if l in out_h]))
