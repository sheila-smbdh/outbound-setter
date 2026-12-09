# Step 1 of a monthly pull: the month's Intro and Welcome setter-call bookings from Calendly, matched to Close leads.
#
#   python3 bookings.py events <YYYY-MM> <W> <file> [<file> ...]
#       Reads saved Calendly list_events pages (the connector's JSON, as saved to tool-results, or written by hand
#       for a page shown inline) and writes W/events.jsonl: the Intro and Welcome bookings that start in the month (ET).
#   python3 bookings.py plan <YYYY-MM> <W>
#       Writes W/q_tm.json (Close meetings for those calendars, from call-reviewer public.truth_meetings) and prints
#       the inline curl to run from W.
#   python3 bookings.py match <YYYY-MM> <W>
#       Matches each booking to its Close meeting (Google event id, else calendar + host + start time), then to the
#       lead. Prints JSON: the bookings it could not match (look up their invitee email with the Calendly connector's
#       list_event_invitees and add them to W/invitees.json as {"<first 8 of the event uuid>": "<email>"}), and the
#       query files to run (q_email.json for those emails, q_alive.json to find merged leads).
#       Run again after each lookup. When nothing is left it writes W/new_bookings.json (setter_funnel_bookings rows).
#       An email that is on no Close lead: find the lead by hand in Close (search by the invitee's name, inline curl GET)
#       and add it to W/manual_leads.json as {"<first 8>": "<lead_id>"}. A merged lead that has no surviving lead
#       (or one already settled by a merged_lead decision): {"<first 8>": "keep"}.
#       check_in_close: lead ids that close_raw doesn't have as live leads (its lead snapshot can lag days behind).
#       GET each from the Close API first (inline curl GET /lead/<id>/?_fields=id); put the ids that exist in
#       W/alive_close.json as a list and run match again. Only ids Close answers 404 for are merged leads.
#
# Merged Close leads (rules): a matched lead_id that no longer exists in Close is followed to the surviving lead by the
# invitee email; the old id goes in merged_from. For duplicate leads with the same email, the one with activity wins
# (q_email returns each lead's activity count).
import sys, json, glob, os, datetime as dt, collections
sys.path.insert(0, os.path.dirname(__file__))
from common import *


def extract(ym, W, files):
    lo, hi = utc_bounds(ym)
    out = {}
    for f in files:
        txt = open(f).read().strip()
        d = json.loads(txt)
        if isinstance(d, list) and d and isinstance(d[0], dict) and 'text' in d[0]:   # MCP content blocks
            d = json.loads(d[0]['text'])
        for e in d.get('collection', []):
            et = (e.get('event_type') or '')
            fun = next((v for k, v in EVENT_TYPE.items() if k in et), None)
            if not fun: continue
            st = ts(e['start_time'])
            if not (ts(lo) <= st < ts(hi)): continue
            mem = e.get('event_memberships') or []
            host = (mem[0].get('user_name') if mem else None) or (e.get('hosts') or [None])[0] or 'deleted'
            canc = e.get('cancellation') or e.get('cancel') or {}
            out[e['uri']] = dict(uri=e['uri'], funnel=fun, status=e['status'], start_time=e['start_time'],
                                 created_at=e.get('created_at'), host=host,
                                 gcal=(e.get('calendar_event') or {}).get('external_id'),
                                 cancel_by=canc.get('canceler_type'), cancel_at=canc.get('created_at'))
    with open(os.path.join(W, 'events.jsonl'), 'w') as f:
        for e in sorted(out.values(), key=lambda e: e['start_time']): f.write(json.dumps(e) + '\n')
    c = collections.Counter((e['funnel'], e['status']) for e in out.values())
    print(json.dumps(dict(events=len(out), by_funnel_status={f'{a} {b}': n for (a, b), n in sorted(c.items())})))


def plan(ym, W):
    lo, hi = utc_bounds(ym)
    q = ("select provider_event_id g, id, lead_id, user_name, event_name, status, starts_at, date_created "
         f"from public.truth_meetings where starts_at >= '{lo}' and starts_at < '{hi}' "
         f"and event_name in ('{INTRO_EVENT}','{WELCOME_EVENT}')")
    dump({'query': q}, os.path.join(W, 'q_tm.json'))
    print(f'curl -s -X POST "{CALL_REVIEWER_SQL}" -H "Content-Type: application/json" -d @q_tm.json -o tm.json')


def match(ym, W):
    P = lambda n: os.path.join(W, n)
    se = [json.loads(l) for l in open(P('events.jsonl'))]
    tm = load(P('tm.json'))
    inv = load(P('invitees.json'), {})
    emails = load(P('email_leads.json'), [])
    alive = load(P('alive.json'), None)
    checked = load(P('alive_close.json'), None)
    in_close = set(checked or [])   # lead ids confirmed live by a Close API GET (close_raw can lag)
    manual = load(P('manual_leads.json'), {})   # {"<first 8 of the event uuid>": "<lead_id>" or "keep"}, found by hand in Close
    byg = {t['g']: t for t in tm if t.get('g')}
    k = lambda n, h, s: (n, h, str(s)[:16].replace(' ', 'T'))
    byk, byk2 = {}, {}
    for t in tm:
        byk.setdefault(k(t['event_name'], t['user_name'], t['starts_at']), []).append(t)
        byk2.setdefault((t['event_name'], str(t['starts_at'])[:16].replace(' ', 'T')), []).append(t)
    # email -> lead (the one with the most activity when several)
    el = {}
    for r in sorted(emails, key=lambda r: -(r.get('n_act') or 0)):
        el.setdefault(r['email'].lower(), r['lead_id'])
    need_email, out = [], []
    for e in se:
        nm = EVENT_NAME[e['funnel']]
        t = byg.get(e['gcal']) or (byk.get(k(nm, e['host'], e['start_time'])) or [None])[0]
        if not t and e['host'] == 'deleted':
            c = byk2.get((nm, e['start_time'][:16])) or []
            if len(c) == 1: t = c[0]
        if t and e['host'] == 'deleted': e['host'] = t['user_name']
        key8 = e['uri'].split('/')[-1][:8]
        lead = t['lead_id'] if t else None
        if not lead and manual.get(key8, 'keep') != 'keep':
            lead = manual[key8]
        if not lead:
            em = inv.get(key8)
            lead = el.get(em.lower()) if em else None
            if not lead: need_email.append(dict(uri=e['uri'], key=key8, funnel=e['funnel'], start=e['start_time'],
                                                host=e['host'], have_email=bool(em))); continue
        out.append(dict(e, lead_id=lead, close_status=t['status'] if t else None, merged_from=None))
    queries = []
    ems = sorted(set(v.lower() for v in inv.values()))
    if ems:
        q = ("select e.email, c.lead_id, (select count(*) from close_raw.current a where a.lead_id = c.lead_id and a.kind <> 'lead') n_act "
             "from close_raw.current c, lateral (select distinct lower(x->>'email') email from jsonb_array_elements(c.body->'contacts') ct, "
             "jsonb_array_elements(ct->'emails') x) e where c.kind = 'lead' and e.email in (" + sql_list(ems) + ")")
        dump({'query': q}, P('q_email.json')); queries.append('q_email.json -> email_leads.json')
    leads = sorted({b['lead_id'] for b in out})
    dump({'query': "select lead_id from close_raw.current where kind = 'lead' and lead_id in (" + sql_list(leads) + ")"}, P('q_alive.json'))
    queries.append('q_alive.json -> alive.json')
    dead = []
    if alive is not None:
        live = {r['lead_id'] for r in alive} | in_close
        for b in out:
            key8 = b['uri'].split('/')[-1][:8]
            if b['lead_id'] not in live and (manual.get(key8) == 'keep' or manual.get(key8) == b['lead_id']): continue
            if b['lead_id'] not in live and manual.get(key8, '').startswith('lead_') and manual[key8] != b['lead_id']:
                b['merged_from'], b['lead_id'] = b['lead_id'], manual[key8]; continue
            if b['lead_id'] not in live:
                em = inv.get(key8)
                new = el.get(em.lower()) if em else None
                if new and new in live | {r['lead_id'] for r in emails}:
                    b['merged_from'], b['lead_id'] = b['lead_id'], new
                else:
                    dead.append(dict(uri=b['uri'], key=b['uri'].split('/')[-1][:8], lead_id=b['lead_id'], have_email=bool(em)))
    done = not need_email and alive is not None and not dead
    check = sorted({d['lead_id'] for d in dead}) if checked is None else []
    if done:
        today = dt.date.today().isoformat()
        rows = [dict(booking_uri=b['uri'], funnel=b['funnel'], lead_id=b['lead_id'], merged_from=b['merged_from'],
                     lead_name=None, host=b['host'], status=b['status'], start_time=b['start_time'], booked_at=b['created_at'],
                     canceled_by=b['cancel_by'], canceled_at=b['cancel_at'], google_event_id=b['gcal'],
                     close_meeting_status=b['close_status'], pulled_on=today) for b in out]
        dump(rows, P('new_bookings.json'))
    print(json.dumps(dict(done=done, matched=len(out), events=len(se), need_invitee_email=need_email,
                          check_in_close=check, merged_lead_needs_email=dead if checked is not None else [], run_from_W=[
                              f'curl -s -X POST "{CALL_REVIEWER_SQL}" -H "Content-Type: application/json" -d @{q.split(" ")[0]} -o {q.split(" ")[-1]}'
                              for q in queries]), indent=1))


if __name__ == '__main__':
    cmd, ym, W = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(W, exist_ok=True)
    {'events': lambda: extract(ym, W, sys.argv[4:]), 'plan': lambda: plan(ym, W), 'match': lambda: match(ym, W)}[cmd]()
