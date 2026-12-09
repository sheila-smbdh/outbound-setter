# Step 4: what the run writes, built from W after build.py. No network calls: it prints the inline curls to run.
#
#   python3 outputs.py upserts <W>
#       Writes the setter-data upsert files and prints one curl per file (run from W, one at a time):
#       up_bookings.json (the month's new bookings), up_decisions.json (decisions made in this run),
#       up_leads_NN.json (every lead row, 500 a file; rows are keyed on funnel + lead_id, so older months refresh too).
#   python3 outputs.py page <W> <YYYY-MM> <SALES_THROUGH YYYY-MM-DD>
#       Writes the artifact files (sources.csv, flags.csv) and the Slack texts: dm_open.txt (Sheila's review list)
#       and leadership.txt (the #setter-leadership post). Prints JSON with the page's text changes to make.
import sys, os, json, csv, datetime as dt
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from plan import pages

ART_URL = 'https://claude.ai/artifact/CKdSMPPn7jMYyDVvCAry3w'
MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']


def post(table, fn, conflict):
    return (f'curl -s -X POST "{SETTER_DATA}/{table}?on_conflict={conflict}" -H "Content-Type: application/json" '
            f'-H "Prefer: resolution=merge-duplicates,return=minimal" --data-binary @{fn} -w "%{{http_code}}\\n"')


def upserts(W):
    P = lambda n: os.path.join(W, n)
    rows = load(P('leads_rows.json'))
    name = {r['lead_id']: r['lead_name'] for r in rows}
    cmds = []
    nb = load(P('new_bookings.json'), [])
    if nb:
        dump([dict(b, lead_name=name.get(b['lead_id'])) for b in nb], P('up_bookings.json'))
        cmds.append(post('setter_funnel_bookings', 'up_bookings.json', 'booking_uri'))
    nd = load(P('saved_decisions_zz_new.json'), [])
    if nd:
        dump([dict(d, lead_name=d.get('lead_name') or name.get(d['lead_id']) or name.get(d['decision'])) for d in nd], P('up_decisions.json'))
        cmds.append(post('setter_funnel_decisions', 'up_decisions.json', 'decision_id'))
    for i in range(0, len(rows), 500):
        fn = f'up_leads_{i // 500:02d}.json'
        dump(rows[i:i + 500], P(fn)); cmds.append(post('setter_funnel_leads', fn, 'funnel,lead_id'))
    print('\n'.join(cmds))


def pct(a, b): return f'{round(100 * a / b)}%' if b else 'n/a'
def money(v): return f'${v:,.0f}' if v is not None else 'n/a'


def page(W, ym, through):
    P = lambda n: os.path.join(W, n)
    S, O = load(P('summary.json')), load(P('open.json'))
    a, b = month_span(ym)
    y, m = map(int, ym.split('-')); mname = f'{MON[m - 1]} {y}'
    thr = dt.date.fromisoformat(through); thr_txt = f'{thr.strftime("%b")} {thr.day}, {thr.year}'
    end_txt = f'{b.strftime("%b")} {b.day}, {b.year}'
    # sources.csv: the study's rules, with the current date range
    src = [l for l in csv.reader(open(os.path.join(os.path.dirname(__file__), '..', 'sources_template.csv')))]
    with open(P('sources.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        for row in src: w.writerow([c.replace('{END}', end_txt) for c in row])
    # flags.csv: what is still open
    with open(P('flags.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, ['flag', 'funnel', 'lead', 'lead_id', 'setter_call_date', 'detail']); w.writeheader()
        for d in O['open_decisions']:
            w.writerow(dict(flag=f"Open: {d['decision_type'].replace('_', ' ')}", funnel=d.get('funnel') or 'both', lead=d.get('lead_name') or '',
                            lead_id=d['lead_id'], setter_call_date='', detail=d.get('evidence') or ''))
    # Sheila's review list
    L = [f'Intro vs Welcome setter funnel, {mname} pull: for you to check']
    if not O['open_decisions']:
        L.append('Nothing needs your call this month. Reply "post" in the run session and I will refresh the page and post to #setter-leadership.')
    else:
        L.append('Reply in the run session, one line per lead (for example "Jane Doe: held"). Then I refresh the page and post to #setter-leadership.')
        for d in O['open_decisions']:
            L.append(f"- {d.get('lead_name') or d['lead_id']} ({d.get('funnel') or 'both'}), {d['decision_type'].replace('_', ' ')}: {d.get('evidence') or ''}")
    open(P('dm_open.txt'), 'w').write('\n'.join(L) + '\n')
    # leadership post
    def line(fun):
        x, t = S.get(f'{fun}|{ym}'), S.get(f'{fun}|all')
        if not x: return f'{fun.title()}: no leads booked in {MON[m - 1]}.'
        return (f"{fun.title()}: {x['leads']} leads booked, {pct(x['held'], x['leads'])} showed to the setter call, "
                f"{pct(x['set'], x['held'])} of held calls set, {x['sales']} sales so far ({money(x['cash_per_lead'])} per lead). "
                f"All months since Aug 2026: {pct(t['set'], t['held'])} set rate, {money(t['cash_per_lead'])} per lead.")
    txt = (f'Intro vs Welcome setter funnel: {mname} added\n{line("intro")}\n{line("welcome")}\n'
           f'{MON[m - 1]} is new, so its sales are still coming in (sales counted through {thr_txt}). Full funnel, month by month: {ART_URL}')
    if '—' in txt: raise SystemExit('no em dashes')
    open(P('leadership.txt'), 'w').write(txt + '\n')
    print(json.dumps(dict(month=mname, sales_through=thr_txt, range_end=end_txt, open_for_sheila=len(O['open_decisions']),
                          page_text=dict(title=f'Intro vs Welcome setter funnel: Aug 2026–{b.strftime("%b")} {b.year} cohort',
                                         leads_dataset_title=f'Leads, Aug 2026–{b.strftime("%b")} {b.year} setter cohort',
                                         sales_through=f'Sales counted through {thr_txt}', trends_heading=f'Trends, August to {MON[m - 1]}')), indent=1))


if __name__ == '__main__':
    cmd, W = sys.argv[1], sys.argv[2]
    {'upserts': lambda: upserts(W), 'page': lambda: page(W, sys.argv[3], sys.argv[4])}[cmd]()
