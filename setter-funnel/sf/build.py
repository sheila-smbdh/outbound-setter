# Step 3: build every lead in the study (Aug 1, 2026 to the end of the month pulled) from the saved bookings and the
# call-reviewer sources, applying the counting rules in setter-funnel/RULES.md and every decision saved in
# setter-data public.setter_funnel_decisions. No network calls.
#
#   python3 build.py <W> <YYYY-MM>
#       YYYY-MM is the last cohort month (the month just pulled). Writes:
#         W/leads.csv        the artifact's "leads" dataset (one row per lead per funnel; direct-to-closer leads left out)
#         W/leads_rows.json  setter_funnel_leads rows (the leads above plus the direct-to-closer leads)
#         W/summary.json     per funnel and cohort month: the funnel counts and rates
#         W/open.json        what still needs a look (see ROUTINE.md): no_form, offer_unknown, reason_needed
#       and prints a short JSON summary.
#
# Inputs in W: saved_*.json (plan.py saved), new_bookings.json (if a month was pulled), src_*.json (plan.py sources),
# reasons_new.json (optional: {"<funnel>|<lead_id>": "<reason group>"} for held-but-not-set leads with no reason yet).
import sys, os, json, glob, csv, re, statistics, collections, datetime as dt
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from plan import pages, PAGES

HELD = ('03', '05', '06', '07', '08', '09', '14')
SETTER_EVENTS = (INTRO_EVENT, WELCOME_EVENT)
TD = dt.timedelta


def add_months(d, n):
    m = d.month + n
    return d.replace(year=d.year + (m - 1) // 12, month=(m - 1) % 12 + 1, day=min(d.day, 28))


def src(W, k):
    rows = []
    for f in sorted(glob.glob(os.path.join(W, f'src_{k}_*.json'))):
        d = load(f)
        if not isinstance(d, list): raise SystemExit(f'{f}: query failed: {str(d)[:300]}')
        rows += d
    return rows


def decisions_index(dec):
    D = dict(held_manual={}, held_noform={}, set=set(), no_show=set(), not_live=set(), offer={}, cash={}, alias={})
    for d in dec:
        if d.get('status') != 'settled': continue
        t, v, ev, lead, f = d['decision_type'], d['decision'] or '', d.get('evidence') or '', d['lead_id'], d.get('funnel')
        if t == 'setter_call_held':
            (D['held_noform'] if ev.startswith('No setter form') else D['held_manual'])[lead] = v.startswith('held')
        elif t == 'set' and v == 'set':
            D['set'].add(lead)
        elif t == 'closer_call_held':
            ids = re.findall(r'acti_\w+', ev)
            if ids: D['no_show'].update(ids)
            elif v.startswith('not held'): D['not_live'].add((f, lead))
        elif t == 'offer':
            D['offer'][(f, lead)] = (v, ev)
        elif t == 'cash':
            D['cash'][(f, lead)] = float(re.sub(r'[^\d.]', '', v))
        elif t == 'merged_lead':
            D['alias'][lead] = v           # booked lead id -> surviving lead id
    return D


def build(W, last_ym):
    for t in ('bookings', 'leads', 'decisions'):
        if len(pages(W, t)) >= PAGES * 1000: raise SystemExit(f'{t}: the last page is full; raise PAGES in plan.py')
    lo_d, hi_d = START, month_span(last_ym)[1]
    seen = set(); bk = []
    for b in load(os.path.join(W, 'new_bookings.json'), []) + pages(W, 'bookings'):
        if b['booking_uri'] in seen: continue
        seen.add(b['booking_uri'])
        if lo_d <= etd(b['start_time']) <= hi_d: bk.append(b)
    dec = pages(W, 'decisions'); DI = decisions_index(dec)
    saved_leads = pages(W, 'leads')
    calls, forms, sales = src(W, 'calls'), src(W, 'forms'), src(W, 'sales')
    inv = {v: k for k, v in DI['alias'].items()}
    for c in [c for c in calls if c['lead_id'] in inv]: calls.append(dict(c, lead_id=inv[c['lead_id']]))
    for f in [f for f in forms if f['lead_id'] in inv]: forms.append(dict(f, lead_id=inv[f['lead_id']]))
    for c in calls:
        if c.get('meeting_id') in DI['no_show']: c['outcome'] = 'no_show'
    names = {r['lead_id']: r['lead_name'] for r in saved_leads if r.get('lead_name')}
    names.update({r['lead_id']: r['name'] for r in src(W, 'names') if r.get('name')})
    reasons = {f"{r['funnel']}|{r['lead_id']}": r['no_set_reason'] for r in saved_leads if r.get('no_set_reason')}
    reasons.update(load(os.path.join(W, 'reasons_new.json'), {}))

    def byl(rows):
        g = collections.defaultdict(list)
        for r in rows: g[r['lead_id']].append(r)
        return g
    byl_calls, byl_forms, byl_sales = byl(calls), byl(forms), byl(sales)
    grp = collections.defaultdict(list)
    for b in bk: grp[(b['funnel'], b['lead_id'])].append(b)
    both = {l for (f, l) in grp if ('intro', l) in grp and ('welcome', l) in grp}

    rows = []
    for (fun, lead), bs in grp.items():
        bs.sort(key=lambda b: b['start_time'])
        starts = [ts(b['start_time']) for b in bs]
        first, last = starts[0], starts[-1]
        lo = first.astimezone(ET).date() - TD(days=1)
        hi = last.astimezone(ET).date() + TD(days=2)
        fs = [f for f in byl_forms[lead] if lo <= etd(f['created']) <= hi]
        late_form = False
        if not fs:   # late setter form: up to 7 days after the last booking
            fs = [f for f in byl_forms[lead] if hi < etd(f['created']) <= last.astimezone(ET).date() + TD(days=7)]
            late_form = bool(fs)
        if lead in both:   # each form counts for the funnel whose booking came just before it
            allb = sorted([(ts(b['start_time']), b['funnel']) for b in bk if b['lead_id'] == lead])
            def owner(f):
                prior = [x for x in allb if x[0] <= ts(f['created']) + TD(hours=1)]
                return prior[-1][1] if prior else allb[0][1]
            fs = [f for f in fs if owner(f) == fun]
        fs.sort(key=lambda f: f['created'])
        direct_closers = {c['closer'] for c in byl_calls[lead] if c['source'] == 'direct'}
        held_forms = [f for f in fs if (f['outcome'] or '')[:2] in HELD and f['by_user'] not in direct_closers]
        held = bool(held_forms)
        hi30 = last.astimezone(ET).date() + TD(days=30)
        srows = [c for c in byl_calls[lead] if (c['call_type'] == 'set' or (c['booking_event'] or '').startswith(SETTER_EVENTS))
                 and lo <= etd(c['starts_at']) <= hi30]
        srows_showed = sorted([c for c in srows if c['outcome'] == 'showed'], key=lambda c: c['starts_at'])
        held_by_eod = (not held) and bool(srows_showed)
        held = held or held_by_eod
        if lead in DI['held_noform'] and not fs:
            held_by_eod = False; held = DI['held_noform'][lead]
        if lead in DI['held_manual']:
            held_by_eod = False; held = DI['held_manual'][lead]
        hf = held_forms[0] if held_forms else None
        if hf:
            ft = ts(hf['created']); cand = [s for s in starts if s <= ft + TD(hours=1)]
            held_at = max(cand) if cand else first
        elif held and not srows_showed:
            held_at = first
        elif held_by_eod:
            held_at = ts(srows_showed[0]['starts_at'])
        else:
            held_at = None
        active_hosts = {b['host'] for b in bs if b['status'] != 'canceled'}
        setter_people = (active_hosts | {f['by_user'] for f in held_forms} | {c['closer'] for c in srows_showed}) - {None}
        cc = []
        for c in byl_calls[lead]:
            if c['call_type'] not in ('close', 'follow_up'): continue
            if (c['booking_event'] or '').startswith(SETTER_EVENTS): continue
            st = ts(c['starts_at'])
            if st is None or st < first - TD(hours=1): continue
            cc.append(dict(c, st=st, ba=ts(c['booked_at'])))
        cc.sort(key=lambda c: (c['st'], str(c.get('booked_at')), str(c.get('meeting_id'))))
        manual_set = lead in DI['set']
        sets = []
        for c in cc:
            ba = c['ba']; anchor = held_at or first
            selfset = held and c['closer'] in setter_people and c['source'] != 'direct'
            tag = ' (self-set by %s)' % c['closer'] if selfset else ''
            if selfset and c['st'] > anchor and c['source'] != 'setter_s2c' and not (
                    c['source'] == 'closer_link' and ba is not None and 0 <= (ba - anchor).total_seconds() / 60 <= 75):
                if ba is not None and anchor <= ba <= add_months(anchor, 4):
                    sets.append(dict(c, how='c: self-set by %s, closer call booked %.1f days after setter call (%s)' % (
                        c['closer'], (ba - anchor).total_seconds() / 86400, c['booking_event'])))
                continue
            if c['source'] == 'setter_s2c':
                if ba is None or (anchor <= ba <= anchor + TD(days=30)) or (manual_set and ba <= anchor + TD(days=30)):
                    sets.append(dict(c, how='a: S2C round robin' + tag))
            elif c['source'] in ('closer_link', None, 'unknown') and ba is not None:
                mins = (ba - anchor).total_seconds() / 60
                said03 = any((f['outcome'] or '').startswith('03') for f in fs)
                if 0 <= mins <= 75:
                    sets.append(dict(c, how='b: closer link, booked during setter call (%d min after start)' % mins + tag))
                elif manual_set and 0 < mins <= 14 * 24 * 60 and not sets:
                    sets.append(dict(c, how='b: closer link, booked by the setter after the rescheduled setter call (Close notes)' + tag))
                elif 0 < mins <= 7 * 24 * 60 and said03 and not sets and not any(x['st'] < c['st'] for x in cc):
                    sets.append(dict(c, how='b: closer link, booked %.1f days after setter call; setter form says 03' % (mins / 1440) + tag))
        sets.sort(key=lambda c: c['st'])
        set_ = bool(sets); first_set = sets[0] if sets else None
        sched = [c for c in sets if c['outcome'] not in ('canceled_before_day', 'rescheduled_before_day')]
        after = [c for c in cc if c['st'] >= first_set['st'] - TD(minutes=1) and c['source'] != 'direct'] if set_ else []
        live = [c for c in after if c['outcome'] == 'showed']
        if (fun, lead) in DI['not_live'] or (None, lead) in DI['not_live']: live = []
        offer_calls = [c for c in live if (c['offer'] and c['offer'] != 'Offer Not Presented') or c['price_shared']]
        no_offer_form = [c for c in live if c['offer'] == 'Offer Not Presented']
        direct = [c for c in cc if c['source'] == 'direct']
        sl = sorted([s for s in byl_sales[lead] if s['sale_date'] and s['sale_date'] >= first.astimezone(ET).date().isoformat()],
                    key=lambda s: s['sale_date'])
        sale = sl[0] if sl else None
        anc = held_at or first
        said03_any = any((f['outcome'] or '').startswith('03') for f in held_forms)
        unbooked = bool(held and not set_ and said03_any and not direct and not cc)
        selfclose = bool(sale and held and not set_ and sale['by_user'] in setter_people
                         and sale['sale_date'] <= add_months(anc, 4).date().isoformat())
        setrow = [c for c in byl_calls[lead] if c['call_type'] == 'set' and lo <= etd(c['starts_at']) <= hi]
        if not fs and setrow:
            held = setrow[0]['outcome'] == 'showed' or (setrow[0]['form_outcome'] or '')[:2] in HELD
        cash = float(sale['cash']) if sale and sale['cash'] else None
        if sale and (fun, lead) in DI['cash']: cash = DI['cash'][(fun, lead)]
        r = dict(funnel=fun, lead=lead, name=names.get(lead) or lead[-6:], n_bookings=len(bs),
                 n_canceled=sum(b['status'] == 'canceled' for b in bs), all_canceled=all(b['status'] == 'canceled' for b in bs),
                 hosts=sorted({b['host'] for b in bs}), first=first, held=held, held_at=held_at, held_by_eod=held_by_eod,
                 setter_outcome=(hf or (fs[-1] if fs else {})).get('outcome'), quality=(hf or {}).get('quality'),
                 notes=(hf or {}).get('notes'), setter=(hf or {}).get('by_user'), all_outcomes=[f['outcome'] for f in fs],
                 eod_setrow=bool(setrow), set=set_ or selfclose or unbooked, closer_booked=set_ or selfclose,
                 set_how=[s['how'] for s in sets] + (['c: self-set close by %s, no closer call on record' % sale['by_user']] if selfclose else [])
                 + (['d: setter form says Discovery Call Scheduled, closer call never booked'] if unbooked else []),
                 direct_to_closer=(not held) and bool(direct), direct_after=[(c['booking_event'], c['outcome'], c['st'].isoformat()) for c in direct],
                 scheduled=bool(sched) or selfclose, live=bool(live) or selfclose, live_at=live[0]['st'] if live else None,
                 live_closer=live[0]['closer'] if live else (sale['by_user'] if selfclose else None),
                 offer=bool(offer_calls) or selfclose, offer_src='Close 002 form' if offer_calls else ('Self-set close' if selfclose else None),
                 sale_date=sale['sale_date'] if sale else None, cash=cash,
                 contract=float(sale['contract']) if sale and sale['contract'] else None, sale_closer=sale['by_user'] if sale else None,
                 in_both=lead in both, late_form=late_form)
        # offer: 002 form, then a closed sale, then the saved decisions
        if r['live'] and not r['offer']:
            d = DI['offer'].get((fun, lead)) or DI['offer'].get((None, lead))
            if r['sale_date']: r['offer'] = True; r['offer_src'] = 'Closed sale (a sale proves an offer)'
            elif d and d[0] == 'offer': r['offer'] = True; r['offer_src'] = d[1]
            elif d: r['offer_src'] = ('unknown: ' if d[0] == 'unknown' else '') + d[1]
            elif no_offer_form: r['offer_src'] = 'Close 002 form: Offer Not Presented'
            else: r['offer_src'] = 'unknown: no offer on the closer form, no decision yet'; r['offer_open'] = True
        if r['held'] and not r['set']:
            r['reason'] = reasons.get(f'{fun}|{lead}') or 'MISSING'
        rows.append(r)
    return rows, saved_leads, dec


def write(W, last_ym, rows, saved_leads, dec):
    keep = [r for r in rows if not r['direct_to_closer']]
    removed = [r for r in rows if r['direct_to_closer']]
    # day counts use the UTC date of the call, as the Dec 8, 2026 study did
    days = lambda a, b: (dt.date.fromisoformat(b) - dt.date.fromisoformat(a.isoformat()[:10])).days
    yn = lambda v: 1 if v else 0
    out = []
    for r in sorted(keep, key=lambda r: (r['first'], r['funnel'], r['lead'])):
        no_form = (not r['all_outcomes']) and (not r['all_canceled']) and (not r['eod_setrow']) and (not r['held'])
        offer = ''
        if r['live']: offer = 'yes' if r['offer'] else ('unknown' if (r.get('offer_src') or '').startswith('unknown') else 'no')
        out.append(dict(
            funnel=r['funnel'], lead_id=r['lead'], lead=r['name'], setter_call_date=r['first'].astimezone(ET).date().isoformat(),
            bookings=r['n_bookings'], canceled_bookings=r['n_canceled'], only_canceled=yn(r['all_canceled']),
            setter_host=', '.join(r['hosts']), held=yn(r['held']), setter=r['setter'] or '', setter_outcome=r['setter_outcome'] or '',
            lead_quality=r['quality'] or '', no_setter_form=yn(no_form), set=yn(r['set']), closer_booked=yn(r['closer_booked']),
            set_how='; '.join(r['set_how']), scheduled=yn(r['scheduled']), closer_live=yn(r['live']), closer=r['live_closer'] or '',
            closer_call_date=r['live_at'].isoformat()[:10] if r['live_at'] else '', offer=offer, offer_source=(r.get('offer_src') or '') if r['live'] else '',
            sale_date=r['sale_date'] or '', cash=int(r['cash']) if r['cash'] else '', contract=int(r['contract']) if r['contract'] else '',
            days_setter_to_sale=days(r['held_at'] or r['first'], r['sale_date']) if r['sale_date'] else '',
            days_closer_to_sale=days(r['live_at'], r['sale_date']) if r['sale_date'] and r['live_at'] else '',
            no_set_reason=r.get('reason') or '',
            setter_note=((r['notes'] or '').replace('\n', ' ').strip()[:400]) if (r['held'] and not r['set']) else ''))
    cols = list(out[0].keys())
    with open(os.path.join(W, 'leads.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(out)
    today = dt.date.today().isoformat()
    num = lambda v: None if v in ('', None) else float(v)
    db = [dict(funnel=x['funnel'], lead_id=x['lead_id'], lead_name=x['lead'], setter_call_date=x['setter_call_date'],
               bookings=x['bookings'], canceled_bookings=x['canceled_bookings'], only_canceled=bool(x['only_canceled']),
               setter_host=x['setter_host'] or None, held=bool(x['held']), setter=x['setter'] or None, setter_outcome=x['setter_outcome'] or None,
               lead_quality=x['lead_quality'] or None, no_setter_form=bool(x['no_setter_form']), is_set=bool(x['set']),
               closer_booked=bool(x['closer_booked']), set_how=x['set_how'] or None, closer_scheduled=bool(x['scheduled']),
               closer_held=bool(x['closer_live']), closer=x['closer'] or None, closer_call_date=x['closer_call_date'] or None,
               offer=x['offer'] or None, offer_source=x['offer_source'] or None, sale_date=x['sale_date'] or None,
               cash=num(x['cash']), contract=num(x['contract']), days_setter_to_sale=num(x['days_setter_to_sale']),
               days_closer_to_sale=num(x['days_closer_to_sale']), no_set_reason=x['no_set_reason'] or None,
               setter_note=x['setter_note'] or None, removed_direct_to_closer=False, pulled_on=today) for x in out]
    for r in removed:
        db.append({**{k: None for k in db[0]}, **dict(
            funnel=r['funnel'], lead_id=r['lead'], lead_name=r['name'], setter_call_date=r['first'].astimezone(ET).date().isoformat(),
            setter_outcome=', '.join(o for o in r['all_outcomes'] if o) or None, sale_date=r['sale_date'], cash=r['cash'],
            held=False, is_set=False, closer_booked=False, closer_scheduled=False, closer_held=False, removed_direct_to_closer=True,
            pulled_on=today, setter_note='Self-booked closer calls: ' + '; '.join(f'{o} {s[:10]}' for _, o, s in r['direct_after']))})
    dump(db, os.path.join(W, 'leads_rows.json'))
    # summary per funnel x cohort month
    S = {}
    for fun in ('intro', 'welcome'):
        for ym in sorted({x['setter_call_date'][:7] for x in out}) + ['all']:
            R = [x for x in out if x['funnel'] == fun and (ym == 'all' or x['setter_call_date'][:7] == ym)]
            n = lambda k: sum(1 for x in R if x[k] in (1, 'yes'))
            sales = [x for x in R if x['sale_date']]
            c2s = [x['days_closer_to_sale'] for x in sales if x['days_closer_to_sale'] != '']
            cash = sum(x['cash'] or 0 for x in sales)
            S[f'{fun}|{ym}'] = dict(leads=len(R), held=n('held'), set=n('set'), closer_booked=n('closer_booked'), scheduled=n('scheduled'),
                                    closer_held=n('closer_live'), offer=n('offer'), sales=len(sales), cash=cash,
                                    cash_per_lead=round(cash / len(R)) if R else None,
                                    med_closer_to_sale=statistics.median(c2s) if c2s else None,
                                    reasons=collections.Counter(x['no_set_reason'] for x in R if x['no_set_reason']).most_common())
    dump(S, os.path.join(W, 'summary.json'))
    # open items
    ym_lo, ym_hi = month_span(last_ym)
    decided_held = {d['lead_id'] for d in dec if d['decision_type'] == 'setter_call_held'}
    open_ = dict(no_form=[], offer_unknown=[], reason_needed=[], open_decisions=[d for d in dec if d.get('status') != 'settled'])
    for r in keep:
        base = dict(funnel=r['funnel'], lead_id=r['lead'], lead=r['name'], setter_call_date=r['first'].astimezone(ET).date().isoformat())
        no_form = (not r['all_outcomes']) and (not r['all_canceled']) and (not r['eod_setrow']) and (not r['held'])
        if no_form and ym_lo <= r['first'].astimezone(ET).date() <= ym_hi and r['lead'] not in decided_held:
            open_['no_form'].append(dict(base, hosts=r['hosts'], starts=[x.isoformat() for x in [r['first']]]))
        if r.get('offer_open'):
            open_['offer_unknown'].append(dict(base, closer=r['live_closer'], closer_call=r['live_at'].isoformat()[:10]))
        if r.get('reason') == 'MISSING':
            open_['reason_needed'].append(dict(base, setter=r['setter'], setter_outcome=r['setter_outcome'], notes=r['notes'] or ''))
    dump(open_, os.path.join(W, 'open.json'))
    return out, S, open_


if __name__ == '__main__':
    W, last_ym = sys.argv[1], sys.argv[2]
    rows, saved_leads, dec = build(W, last_ym)
    out, S, open_ = write(W, last_ym, rows, saved_leads, dec)
    print(json.dumps(dict(leads=len(out), removed_direct_to_closer=sum(r['direct_to_closer'] for r in rows),
                          by_funnel={k: {kk: v[kk] for kk in ('leads', 'held', 'set', 'closer_held', 'offer', 'sales', 'cash')}
                                     for k, v in S.items() if k.endswith('|all')},
                          open={k: len(v) for k, v in open_.items()}), indent=1))
