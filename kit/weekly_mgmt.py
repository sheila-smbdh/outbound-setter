# Weekly and monthly management views of the inbound setters (Sheila, Dec 2, 2026): one PNG, built from Supabase only.
# Layout approved Dec 2, 2026 (mockup v7): docs/WEEKLY-MANAGEMENT.md. No network calls in this file.
#
#   python3 weekly_mgmt.py plan <SEND> [--month]       prints the Supabase GET (inline curl) for the rows it needs
#   python3 weekly_mgmt.py build <days.json> <SEND> <out_dir> [--month]
#       writes the card's .html/.png and prints JSON: ready, title_line, png, ...
#
# Weekly (default): SEND is the Monday the card goes out; it covers the week before, Sunday to Saturday (Sheila, Dec 3,
#   2026; was Mon to Fri), vs. the week before that. A week belongs to the month its Thursday falls in ("Week N of <Month>").
#   Saturday and Sunday rows come from the Monday 7am inbound scorecards run (Dec 3, 2026), saved with Friday's.
# Monthly (--month): SEND is the day it goes out (the first weekday of a month); it covers the whole calendar month
#   before SEND's month, every day, vs. the calendar month before that. ready waits for the month's last weekday.
import sys, json, datetime as dt, collections, pathlib, re, asyncio, calendar

HERE = pathlib.Path(__file__).parent
from lab import read_cmd, load_rows   # Dec 10, 2026 (Sheila): reads lab.inbound_sc_days in call-reviewer
SETTERS = [('jose', 'Jose'), ('jordan', 'Jordan'), ('dave', 'Dave'), ('nick', 'Nick'), ('justin', 'Justin')]
# Dec 4, 2026 (Sheila): Nick Lomahan (new inbound setter) and Justin Wood (new closer, setting for a week or two) are
# in the team totals and get a row, only when they have rows in the period or the one before (Supabase has rows for
# them only on days they took setter calls). They never hold the card back: ready waits for the CORE setters only.
CORE = ('jose', 'jordan', 'dave')
COLS = 'day,setter,booked_calls,scheduled_calls,live_calls,inbound_sets,sets_canceled,verdict'


def mon(d): return d - dt.timedelta(days=d.weekday())
def wk_month(s): t = s + dt.timedelta(days=4); return (t.year, t.month)   # s = the week's Sunday; t = its Thursday


def month_span(y, m): return dt.date(y, m, 1), dt.date(y, m, calendar.monthrange(y, m)[1])


def last_weekday(d):
    while d.weekday() > 4: d -= dt.timedelta(days=1)
    return d


def frame(send, monthly):
    if monthly:
        a, b = month_span(*((send.replace(day=1) - dt.timedelta(days=1)).timetuple()[:2]))
        pa, pb = month_span(*((a - dt.timedelta(days=1)).timetuple()[:2]))
        return dict(cur=(a, b), prev=(pa, pb), first=pa, need=last_weekday(b))
    last = mon(send) - dt.timedelta(days=8); prev = last - dt.timedelta(days=7)   # Sundays
    ym = wk_month(last); n = 1; w = last - dt.timedelta(days=7)
    while wk_month(w) == ym: n += 1; w -= dt.timedelta(days=7)
    return dict(cur=(last, last + dt.timedelta(days=6)), prev=(prev, prev + dt.timedelta(days=6)), first=prev,
                need=last + dt.timedelta(days=5), n=n, ym=ym)


def plan(send, monthly):
    f = frame(send, monthly)
    sql = (f"select {COLS} from lab.inbound_sc_days where day >= '{f['first'].isoformat()}' "
           f"and day <= '{f['cur'][1].isoformat()}' order by day, setter")
    print(read_cmd(sql, 'days.json', '../wm'))


def rng(a, b, yr=True):
    s = f"{a.strftime('%b')} {a.day}–{b.day if b.month == a.month else b.strftime('%b ') + str(b.day)}"
    return s + (f", {b.year}" if yr else '')


TILES = [('booked', 'Booked calls', None),
         ('scheduled', 'Scheduled calls', 'booked calls − day‑before cancellations/ reschedules'),
         ('live', 'Live calls', None), ('rate', 'Show rate', 'live ÷ scheduled'),
         ('sets', 'Sets', 'to a closer'), ('canceled', 'Sets canceled', 'call never happened with closer')]


def build(days_p, send, out_dir, monthly):
    rows = load_rows(days_p); f = frame(send, monthly)
    (a, b), (pa, pb) = f['cur'], f['prev']

    def agg(lo, hi):
        out = collections.defaultdict(lambda: dict(booked=0, scheduled=0, live=0, sets=0, canceled=0))
        for r in rows:
            if not lo <= dt.date.fromisoformat(r['day']) <= hi: continue
            for k in (r['setter'], 'team'):
                x = out[k]; x['booked'] += r['booked_calls'] or 0; x['scheduled'] += r['scheduled_calls'] or 0
                x['live'] += r['live_calls'] or 0; x['sets'] += r['inbound_sets'] or 0; x['canceled'] += r['sets_canceled'] or 0
        for x in out.values(): x['rate'] = x['live'] / x['scheduled'] if x['scheduled'] else None
        return out

    L, P = agg(a, b), agg(pa, pb)
    has_prev = any(pa <= dt.date.fromisoformat(r['day']) <= pb for r in rows)
    # ready: the period's last weekday is in for all three setters. The Monday 7am inbound scorecards run saves Friday,
    # Saturday and Sunday in the same upsert (Dec 3, 2026), so a failed weekend pull never holds the card back
    have = {(r['day'], r['setter']) for r in rows}
    missing = [k for k in CORE if (f['need'].isoformat(), k) not in have]
    shown = [(k, nm) for k, nm in SETTERS if k in CORE or k in L or (has_prev and k in P)]
    vs = pa.strftime('%B') if monthly else 'the week before'

    def chg(m, x, y):
        if x is None: return ''
        if y is None: return f'<div class="d na">no {vs} data</div>' if monthly else '<div class="d na">no data the week before</div>'
        if m == 'rate':
            if x['rate'] is None or y['rate'] is None: return '<div class="d na">–</div>'
            d = round(100 * x['rate']) - round(100 * y['rate']); txt = f"{'+' if d > 0 else '−'}{abs(d)} pts"
        else:
            d = x[m] - y[m]; txt = f"{'+' if d > 0 else '−'}{abs(d)}"
            if y[m]: txt += f" ({'+' if d >= 0 else '−'}{abs(round(100 * d / y[m]))}%)"
        if d == 0: return '<div class="d na">no change</div>'
        return f'<div class="d {"up" if d > 0 else "dn"}">{txt}</div>'

    def val(m, x):
        if x is None: return '–'
        v = x[m]; return '–' if v is None else (f'{round(100 * v)}%' if m == 'rate' else f'{v:,}')

    def cells(x, y, cmp=None, big=False):
        out = ''
        for m, lab, sub in TILES:
            kind = 'set' if m in ('sets', 'canceled') else 'call'
            d = chg(m, x, y) if m != 'canceled' and (cmp is None or m in cmp) else ''
            out += f'<div class="tl {kind}{" big" if big else ""}"><div class="n">{val(m, x)}</div>{d}</div>'
        return out

    span = rng(a, b)
    vs_txt = f"vs. {vs}" if monthly else "vs. the week before"
    Pt = P.get('team') if has_prev else None
    g = '<div class="bs"><div></div>' + ''.join(
        f'<div class="hd"><div class="k">{lab}</div>' + (f'<div class="s">{sub}</div>' if sub else '') + '</div>' for m, lab, sub in TILES)
    g += f'<div class="sec"><b>Team</b> ({span} {vs_txt}) <i>{", ".join(sorted(nm for _, nm in shown))}</i></div>'
    g += '<div class="nm">Team</div>' + cells(L.get('team'), Pt, big=True)
    g += f'<div class="sec"><b>By setter</b> ({span} {vs_txt})</div>'
    for k, nm in shown:
        g += f'<div class="nm">{nm}</div>' + cells(L.get(k), P.get(k) if has_prev else None, cmp=('rate', 'sets'))
    g += '</div>'

    if monthly:
        eyebrow = 'Inbound setters · monthly management view'
        h1 = f"Month of {a.strftime('%B')} <span>({span})</span>"
        title = f"Monthly setter review: {a.strftime('%B')} {a.year}"
        stem = f"monthly-mgmt-{a.strftime('%Y-%m')}"
        foot = ("Show rate = live ÷ scheduled. Sets include sets whose closer call was later canceled (sets canceled: the "
                "closer call never happened). The whole calendar month, every day.")
    else:
        mname = dt.date(*f['ym'], 1).strftime('%B')
        eyebrow = 'Inbound setters · weekly management view'
        h1 = f"Week {f['n']} of {mname} <span>({span})</span>"
        title = (f"Weekly setter review: {a.strftime('%b')} {a.day} - "
                 + (f"{b.day}" if b.month == a.month else f"{b.strftime('%b')} {b.day}") + f", {b.year}")
        stem = f"weekly-mgmt-{a.isoformat()}"
        foot = ("Show rate = live ÷ scheduled. Sets include sets whose closer call was later canceled (sets canceled: the "
                "closer call never happened). Weeks run Sunday to Saturday; a week belongs to the month its Thursday falls in.")

    css = "".join(re.findall(r"<style>.*?</style>", (HERE / "template.html").read_text(), re.S)).replace(
        "__FONT__", (HERE / "manrope.b64").read_text().strip())
    css += """<style>
.card{max-width:980px;gap:16px}
h1{font-size:26px} h1 span{color:var(--ink2);font-weight:700}
.tl.call{background:color-mix(in srgb,var(--accent) 9%,var(--card))}
.tl.set{background:color-mix(in srgb,#7a3fb0 10%,var(--card))}
.tl.call .n{color:var(--accent)} .tl.set .n{color:#6a33a0}
.d{font-size:12px;font-weight:800;line-height:1.25;margin-top:2px}
.d.up{color:var(--good)} .d.dn{color:var(--bad)} .d.na{color:var(--ink3)}
.ft{font-size:11px;color:var(--ink3);margin:0}
.bs{display:grid;grid-template-columns:62px repeat(6,minmax(0,1fr));gap:6px 8px;align-items:stretch}
.bs .hd{padding:0 12px 2px;align-self:start}
.bs .hd .k{font-size:11px;font-weight:800;letter-spacing:.03em;white-space:nowrap;text-transform:uppercase;color:var(--ink2);line-height:1.2}
.bs .hd .s{font-size:10.5px;color:var(--ink3);line-height:1.2;margin-top:2px}
.bs .sec{grid-column:1/-1;border-top:1px solid var(--line);padding-top:12px;margin-top:8px;font-size:14px;color:var(--ink2)}
.bs .sec b{color:var(--ink);font-size:15px} .bs .sec i{font-style:normal;color:var(--ink3);font-size:12.5px;margin-left:6px}
.bs .nm{font-size:14px;font-weight:800;align-self:center}
.bs .tl{display:flex;flex-direction:column;justify-content:center;padding:7px 12px;min-height:56px;border-radius:12px}
.bs .tl .n{font-size:22px;font-weight:800;line-height:1.1;font-variant-numeric:tabular-nums}
.bs .tl.big{min-height:72px} .bs .tl.big .n{font-size:30px}
</style>"""
    page = f"""<!doctype html><html data-theme="light"><head><meta charset="utf-8"><title>Setter review</title>{css}</head><body>
<div class="card" id="c"><div><div class="eyebrow">{eyebrow}</div>
<h1>{h1}</h1><div class="meta">Sent {send.strftime('%A')}, {send.strftime('%b')} {send.day}, {send.year}</div></div>
{g}
<p class="ft">{foot}</p>
</div></body></html>"""
    od = pathlib.Path(out_dir); od.mkdir(parents=True, exist_ok=True)
    hp = od / f"{stem}.html"; hp.write_text(page); png = od / f"{stem}.png"
    asyncio.run(_shot(str(hp.resolve()), str(png)))
    print(json.dumps(dict(ready=not missing, missing_last_weekday=missing, last_weekday=f['need'].isoformat(),
                          covers=[a.isoformat(), b.isoformat()], title_line=title, png=str(png),
                          team=dict(L.get('team') or {}), has_prev=has_prev), indent=1, default=str))


async def _shot(src, png):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        try: b = await p.chromium.launch()
        except Exception: b = await p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        pg = await b.new_page(viewport={"width": 1010, "height": 900}, device_scale_factor=2, color_scheme="light")
        await pg.goto("file://" + src); await pg.wait_for_timeout(400)
        await pg.locator("#c").screenshot(path=png)
        await b.close()


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if x != '--month']; monthly = '--month' in sys.argv
    if args[0] == 'plan': plan(dt.date.fromisoformat(args[1]), monthly)
    else: build(args[1], dt.date.fromisoformat(args[2]), args[3], monthly)
