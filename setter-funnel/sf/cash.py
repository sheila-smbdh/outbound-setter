# Cash cross-check (rules: "Cash and time to close"): each sale that is new since the last saved build, in Close's 004
# form, against the Sales Tracker (call-reviewer public.pacing_deals) and #cash-collected (call-reviewer cash.post).
#
#   python3 cash.py plan <W>              after build.py: writes q_cash.json and prints its curl (run from W)
#   python3 cash.py check <W>             writes W/cash_new.json: one row per new sale, status "Match" when both copies
#                                         have a row within 3 days with the same amount and the buyer's last name, else
#                                         "Check" with the candidates. Settle each "Check" by hand (rules: a post a day
#                                         later or under another first name is still a match; for a real difference look
#                                         up cash.payment / cash.refund and the closer's EOD), then edit status and note.
#   python3 cash.py csv <W> <prev.csv>    appends cash_new.json to the artifact's current cash_check.csv -> W/cash_check.csv
import sys, os, json, csv, datetime as dt
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from plan import pages

COLS = ['lead', 'funnel', 'cash_close', 'cash_sheet', 'cash_slack', 'sale_date', 'status', 'note', 'setter_call_date']


def new_sales(W):
    old = {(r['funnel'], r['lead_id']): (r.get('sale_date'), r.get('cash')) for r in pages(W, 'leads')}
    out = []
    for r in load(os.path.join(W, 'leads_rows.json')):
        if not r.get('sale_date') or not r.get('cash'): continue
        o = old.get((r['funnel'], r['lead_id']))
        if o and o[0] == r['sale_date'] and o[1] is not None and float(o[1]) == float(r['cash']): continue
        out.append(r)
    return out


def last_name(n): return (n or '').replace(',', ' ').split()[-1].lower() if (n or '').split() else ''


def plan(W):
    S = new_sales(W)
    if not S: print('# no new sales'); return
    ds = [dt.date.fromisoformat(r['sale_date']) for r in S]
    lo, hi = (min(ds) - dt.timedelta(days=3)).isoformat(), (max(ds) + dt.timedelta(days=4)).isoformat()
    names = sorted({last_name(r['lead_name']) for r in S if last_name(r['lead_name'])})
    amts = sorted({int(float(r['cash']) * 100) for r in S})
    like = ','.join("'%" + n.replace("'", "''") + "%'" for n in names) or "'%'"
    q = ("select 'post' src, buyer, posted_at::date::text d, amount_cents/100.0 amt, closer, payment_id from cash.post "
         f"where posted_at >= '{lo}' and posted_at < '{hi}' and (buyer ilike any(array[{like}]) or amount_cents in ({','.join(map(str, amts))})) "
         "union all select 'pace', buyer_name, close_date_et::text, cash, closer_raw, null from public.pacing_deals "
         f"where close_date_et >= '{lo}' and close_date_et < '{hi}' and (buyer_name ilike any(array[{like}]) or cash*100 in ({','.join(map(str, amts))})) "
         "order by 2, 1")
    dump({'query': q}, os.path.join(W, 'q_cash.json'))
    print(f'curl -s -X POST "{CALL_REVIEWER_SQL}" -H "Content-Type: application/json" -d @q_cash.json -o cash_src.json')


def check(W):
    C = load(os.path.join(W, 'cash_src.json'))
    if not isinstance(C, list): raise SystemExit(f'cash query failed: {str(C)[:300]}')
    out = []
    for r in new_sales(W):
        d0 = dt.date.fromisoformat(r['sale_date']); ln = last_name(r['lead_name'])
        near = [c for c in C if abs((dt.date.fromisoformat(c['d']) - d0).days) <= 3]
        named = [c for c in near if ln and ln in (c['buyer'] or '').lower()]
        pick = lambda s: next((c for c in named if c['src'] == s), None)
        pace, post = pick('pace'), pick('post')
        cash = float(r['cash'])
        ok = pace and post and float(pace['amt']) == cash and float(post['amt']) == cash
        out.append(dict(lead=r['lead_name'], funnel=r['funnel'], cash_close=int(cash),
                        cash_sheet=int(float(pace['amt'])) if pace else '', cash_slack=int(float(post['amt'])) if post else '',
                        sale_date=r['sale_date'], status='Match' if ok else 'Check', note='',
                        setter_call_date=r['setter_call_date'], lead_id=r['lead_id'],
                        candidates=[] if ok else [c for c in near if c in named or float(c['amt']) == cash]))
    dump(out, os.path.join(W, 'cash_new.json'))
    print(json.dumps(dict(new_sales=len(out), match=sum(o['status'] == 'Match' for o in out),
                          to_check=[(o['lead'], o['cash_close'], o['sale_date']) for o in out if o['status'] != 'Match'])))


def to_csv(W, prev):
    rows = list(csv.DictReader(open(prev)))
    new = load(os.path.join(W, 'cash_new.json'))
    if any(o['status'] == 'Check' for o in new): raise SystemExit('settle every "Check" row first')
    keyed = {(r['lead'], r['funnel']): r for r in rows}
    for o in new: keyed[(o['lead'], o['funnel'])] = {k: o[k] for k in COLS}
    with open(os.path.join(W, 'cash_check.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(keyed.values())
    print(f'{len(keyed)} rows ({len(new)} new or updated)')


if __name__ == '__main__':
    cmd, W = sys.argv[1], sys.argv[2]
    {'plan': lambda: plan(W), 'check': lambda: check(W), 'csv': lambda: to_csv(W, sys.argv[3])}[cmd]()
