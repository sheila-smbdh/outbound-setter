# Step 4: what the run writes, built from W after build.py. No network calls.
#
#   python3 outputs.py upserts <W>
#       Writes the SMB Lab upsert files (W/up_bookings_NN.sql, up_decisions_NN.sql, up_leads_NN.sql), only for rows that
#       are new or changed since the saved copy (a lead row changes when a later closer call, offer or sale lands).
#       Run each file with the SMB Lab connector, smb_lab_sql, sql = the file's exact contents, one call per file.
#   python3 outputs.py page <W> <YYYY-MM> <SALES_THROUGH YYYY-MM-DD>
#       Writes the artifact files (sources.csv, flags.csv) and the Slack texts: dm_open.txt (Sheila's review list)
#       and leadership.txt (the #setter-leadership post). Prints JSON with the page's text changes to make.
import sys, os, json, csv, glob, datetime as dt
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from plan import pages

ART_URL = 'https://claude.ai/artifact/CKdSMPPn7jMYyDVvCAry3w'
MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']


COLS = {
    'bookings': ['booking_uri', 'funnel', 'lead_id', 'merged_from', 'lead_name', 'host', 'status', 'start_time', 'booked_at',
                 'canceled_by', 'canceled_at', 'google_event_id', 'close_meeting_status', 'pulled_on'],
    'decisions': ['decision_id', 'lead_id', 'funnel', 'lead_name', 'decision_type', 'decision', 'evidence', 'decided_by',
                  'decided_on', 'status'],
    'leads': ['funnel', 'lead_id', 'lead_name', 'setter_call_date', 'bookings', 'canceled_bookings', 'only_canceled', 'setter_host',
              'held', 'setter', 'setter_outcome', 'lead_quality', 'no_setter_form', 'is_set', 'closer_booked', 'set_how',
              'closer_scheduled', 'closer_held', 'closer', 'closer_call_date', 'offer', 'offer_source', 'sale_date', 'cash',
              'contract', 'days_setter_to_sale', 'days_closer_to_sale', 'no_set_reason', 'setter_note',
              'removed_direct_to_closer', 'pulled_on'],
}
MAX_SQL = 60000     # bytes of SQL per smb_lab_sql call


def lit(v):
    if v is None or v == '': return 'NULL'
    if isinstance(v, bool): return 'true' if v else 'false'
    if isinstance(v, (int, float)): return repr(float(v)) if isinstance(v, float) else str(v)
    return "'" + str(v).replace("'", "''") + "'"


def norm(v):
    """Compare a saved value (as the read-only endpoint returns it) with a built one."""
    if v is None or v == '': return None
    if isinstance(v, bool): return v
    try: return round(float(v), 4)
    except (TypeError, ValueError): pass
    s = str(v)
    return s[:10] if len(s) >= 10 and s[4] == '-' and s[7] == '-' and s[:4].isdigit() else s


def sql_files(W, name, rows):
    table, key = LAB_TABLES[name]
    cols = COLS[name]; keys = [k.strip() for k in key.split(',')]
    head = f"insert into {table} ({', '.join(cols)}) values\n"
    tail = (f"\non conflict ({', '.join(keys)}) do update set "
            + ', '.join(f'{c} = excluded.{c}' for c in cols if c not in keys) + ';')
    files, chunk = [], []
    def flush():
        if not chunk: return
        fn = f'up_{name}_{len(files):02d}.sql'
        with open(os.path.join(W, fn), 'w') as f:
            f.write(head + ',\n'.join(chunk) + tail + f'\nselect count(*) from {table};\n')
        files.append(fn); chunk.clear()
    size = 0
    for r in rows:
        v = '(' + ', '.join(lit(r.get(c)) for c in cols) + ')'
        if size + len(v) > MAX_SQL: flush(); size = 0
        chunk.append(v); size += len(v) + 2
    flush()
    return files


def upserts(W):
    """Only what is new or changed since the saved copy, so each month writes as little as possible."""
    P = lambda n: os.path.join(W, n)
    rows = load(P('leads_rows.json'))
    name = {r['lead_id']: r['lead_name'] for r in rows}
    out = {}
    saved_b = {b['booking_uri'] for b in pages(W, 'bookings')}
    nb = [dict(b, lead_name=name.get(b['lead_id'])) for b in load(P('new_bookings.json'), []) if b['booking_uri'] not in saved_b]
    out['bookings'] = sql_files(W, 'bookings', nb)
    # saved_decisions_zz_new.json matches the saved_decisions_* glob: leave it out, or new decisions look saved already
    saved_d = {d['decision_id']: d for f in sorted(glob.glob(P('saved_decisions_*.json'))) if not f.endswith('_zz_new.json')
               for d in load(f, [])}
    nd = []
    for d in load(P('saved_decisions_zz_new.json'), []):
        d = dict(d, lead_name=d.get('lead_name') or name.get(d['lead_id']) or name.get(d['decision']))
        o = saved_d.get(d['decision_id'])
        if not o or any(norm(o.get(c)) != norm(d.get(c)) for c in COLS['decisions'] if c != 'lead_name'): nd.append(d)
    out['decisions'] = sql_files(W, 'decisions', nd)
    saved_l = {(r['funnel'], r['lead_id']): r for r in pages(W, 'leads')}
    changed = [r for r in rows if (r['funnel'], r['lead_id']) not in saved_l or
               any(norm(saved_l[(r['funnel'], r['lead_id'])].get(c)) != norm(r.get(c)) for c in COLS['leads'] if c != 'pulled_on')]
    out['leads'] = sql_files(W, 'leads', changed)
    print(json.dumps(dict(new_bookings=len(nb), new_or_changed_decisions=len(nd), new_or_changed_leads=len(changed),
                          unchanged_leads=len(rows) - len(changed), files=out), indent=1))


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
