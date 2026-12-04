# Daily setter scorecards straight from the Close API (Sheila, Nov 4, 2026), no Composio workbench.
# Usage, from kit/:  python3 run_direct.py 2026-11-03 [jose jordan] --out ..
# Bali left the team (Sheila, Nov 11, 2026): no daily card for him; pass 'bali' by name only for an old day.
# Writes metrics-<key>.json for each setter (dialed False = no calls that day), then render with build.py.
import sys, os, json, datetime as dt, argparse, time

ap = argparse.ArgumentParser()
ap.add_argument('date'); ap.add_argument('keys', nargs='*', default=['jose', 'jordan'])
ap.add_argument('--out', default='..')
# Dec 2, 2026 (Sheila): --leads Y (yesterday, ET) also writes it-leads.json, one row per Incomplete Typeform lead that came in
# from LEADS_START through Y, for Supabase public.outbound_sc_leads (the weekly/monthly funnel card, kit/it_funnel.py).
ap.add_argument('--leads'); ap.add_argument('--leads-start', default='2026-11-11')
a = ap.parse_args()
here = os.path.dirname(os.path.abspath(__file__))
G = {'__name__': 'kit', 'dt': dt, 'json': json}
exec(open(os.path.join(here, 'close_direct.py')).read(), G)
for f in ['bali_metrics.py', 'bali_cover.py', 'bali_show.py', 'bali_slack.py']:
    exec(compile(open(os.path.join(here, f)).read(), f, 'exec'), G)
D = dt.date.fromisoformat(a.date); res = {}
G['resolve_users']()   # Dec 4, 2026: nick_it has no Close user until Nick is added to Close
for key in [k for k in a.keys if k != 'none']:   # 'none': only the --leads step
    t0 = time.time()
    if not G['SETTERS'][key].get('user'):   # not in Close yet (Nick): no card, no no-dials line
        res[key] = dict(dialed=False, in_close=False, assigned=0); continue
    G['use_setter'](key)
    m = G['run_show'](D, G['run_cover'](D))
    m['slack_check'] = {'skipped': 'not sent'}
    p = os.path.join(a.out, f'metrics-{key}.json')
    json.dump(m, open(p, 'w'), default=str)
    res[key] = dict(dialed=m.get('dialed'), dials=m.get('dials'), people=m.get('people_dialed'),
                    file=p, seconds=round(time.time() - t0))
    # Dec 4, 2026 (Sheila): Nick's no-dials line only once he has Incomplete Typeform leads assigned to him
    if key == 'nick_it': res[key]['assigned'] = len(G['ONLY'] or ())
print(json.dumps(res, indent=1))

if a.leads:
    # One row per Incomplete Typeform lead (entered AB_SEQ) from LEADS_START (Nov 11, 2026, when the Incomplete Typeform card started: earlier leads can still be dialed or set in a card's week, Sheila, Dec 2, 2026) through Y.
    # came_in_at: first entry into the list on/after LEADS_START. setter: Close field Incomplete Typeform User (jose,
    # jordan, or None). Dialed: first outbound call by the assigned setter at/after came_in_at, any hour. Set: the first
    # outbound set to a closer credited to the assigned setter on/after came_in_day, same rule as the daily Incomplete
    # Typeform card (closer_sets). Re-saved every day, so dials and sets made after a lead came in fill in later.
    # Only the assigned setter's own calls and sets are read: a dial by the other setter does not count.
    t0 = time.time(); Y = dt.date.fromisoformat(a.leads)
    # Re-save only leads that came in within the last 62 days (covers the month and the month before for the monthly
    # card); older rows stay in Supabase as last saved.
    S0 = max(dt.date.fromisoformat(a.leads_start), Y - dt.timedelta(days=62))
    pt, etd, day_bounds, get_all = G['pt'], G['etd'], G['day_bounds'], G['get_all']
    _load, _cache = G['load'], {}
    def _cached(D, back=16):
        k = (G['SETTER']['key'], D, back)
        if k not in _cache: _cache[k] = _load(D, back)
        return _cache[k]
    G['load'] = _cached
    lo = day_bounds(S0)[0]; hi = day_bounds(Y)[1]
    subs = get_all('/sequence_subscription/', {'sequence_id': G['AB_SEQ']}, stop=lambda x: pt(x['date_created']) < lo - dt.timedelta(days=3))
    came = {}
    for x in subs:
        t = pt(x['date_created']); l = x.get('lead_id')
        if l and lo <= t < hi and (l not in came or t < came[l]): came[l] = t
    rows = {l: dict(lead_id=l, lead_name=None, came_in_at=t.isoformat(), came_in_day=etd(t).isoformat(), setter=None,
                    first_dial_at=None, first_dial_by=None, set_at=None, set_by=None, closer=None) for l, t in came.items()}
    for key, nm in (('jose_it', 'jose'), ('jordan_it', 'jordan'), ('nick_it', 'nick')):   # Nick from Dec 4, 2026
        if not G['SETTERS'][key].get('user'): continue   # not in Close yet
        G['use_setter'](key); mine = G['ONLY'] & set(rows)
        for l in mine: rows[l]['setter'] = nm
        data = G['load'](Y, back=(Y - G['CLOSES_FROM']).days)
        for c in sorted(data['calls'], key=lambda c: c['_t']):
            r = rows.get(c['lead_id'])
            if r and r['setter'] == nm and r['first_dial_at'] is None and c['_t'] >= came[c['lead_id']]:
                r['first_dial_at'] = c['_t'].isoformat(); r['first_dial_by'] = nm
        for d, l, lname, x in sorted(G['closer_sets'](Y), key=lambda z: z[0]):
            r = rows.get(l)
            if r and r['setter'] == nm and r['set_at'] is None and d >= etd(came[l]):
                r['set_at'] = (x['_t'] if x else day_bounds(d)[0]).isoformat(); r['set_by'] = nm
                r['closer'] = (x or {}).get('user_name'); r['lead_name'] = lname
    p = os.path.join(a.out, 'it-leads.json'); json.dump(list(rows.values()), open(p, 'w'), default=str)
    v = list(rows.values())
    print(json.dumps(dict(leads=dict(file=p, through=Y.isoformat(), start=S0.isoformat(), rows=len(v),
        by_setter={k: sum(1 for r in v if r['setter'] == k) for k in ('jose', 'jordan', 'nick', None)},
        dialed=sum(1 for r in v if r['first_dial_at']), sets=sum(1 for r in v if r['set_at']),
        seconds=round(time.time() - t0))), indent=1, default=str))
