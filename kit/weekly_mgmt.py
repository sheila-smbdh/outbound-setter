# Weekly management view of the inbound setters (Sheila, Dec 2, 2026): one PNG, built from Supabase only.
# Layout approved Dec 2, 2026 (mockup v7): docs/WEEKLY-MANAGEMENT.md. No network calls in this file.
#
#   python3 weekly_mgmt.py plan <SEND>                 prints the Supabase GET (inline curl) for the rows it needs
#   python3 weekly_mgmt.py build <days.json> <SEND> <out_dir>
#       writes weekly-mgmt-<week Monday>.html/.png and prints JSON: ready, week, title_line, png, month_end
#
# SEND is the Monday the card goes out. The card covers the week before (Mon to Fri).
# A week belongs to the month its Thursday falls in. Month totals are the weeks of that month.
import sys, json, datetime as dt, collections, pathlib, re, asyncio, html

HERE = pathlib.Path(__file__).parent
BASE = 'https://suoblmuvrmyfmuvlhqce.supabase.co/rest/v1'
SETTERS = [('jose', 'Jose'), ('jordan', 'Jordan'), ('dave', 'Dave')]
E = html.escape


def mon(d): return d - dt.timedelta(days=d.weekday())
def wk_month(m): t = m + dt.timedelta(days=3); return (t.year, t.month)


def month_weeks(ym):
    """Mondays of the weeks that belong to month ym (by their Thursday)."""
    d = mon(dt.date(ym[0], ym[1], 1)) - dt.timedelta(days=7); out = []
    for _ in range(8):
        if wk_month(d) == ym: out.append(d)
        d += dt.timedelta(days=7)
    return out


def frame(send):
    last = mon(send) - dt.timedelta(days=7)
    ym = wk_month(last)
    m1 = dt.date(ym[0], ym[1], 1); pmd = m1 - dt.timedelta(days=1); pym = (pmd.year, pmd.month)
    weeks = month_weeks(ym); pweeks = month_weeks(pym)
    month_end = wk_month(last + dt.timedelta(days=7)) != ym
    return dict(last=last, prev=last - dt.timedelta(days=7), ym=ym, pym=pym, weeks=weeks, pweeks=pweeks,
                n=weeks.index(last) + 1, month_end=month_end, first=min(pweeks[0], last - dt.timedelta(days=7)))


def plan(send):
    f = frame(send)
    fri = f['last'] + dt.timedelta(days=4)
    url = (f"{BASE}/inbound_sc_days?select=day,setter,booked_calls,scheduled_calls,live_calls,inbound_sets,sets_canceled,verdict"
           f"&day=gte.{f['first'].isoformat()}&day=lte.{fri.isoformat()}&order=day,setter")
    print(f'curl -s "{url}" -o days.json')


def rng(w, yr=True, end=None):
    e = end or w + dt.timedelta(days=4)
    s = f"{w.strftime('%b')} {w.day}–{e.day if e.month == w.month else e.strftime('%b ') + str(e.day)}"
    return s + (f", {e.year}" if yr else '')


def build(days_p, send, out_dir):
    rows = json.load(open(days_p)); f = frame(send)
    last, prev = f['last'], f['prev']; fri = last + dt.timedelta(days=4)

    def agg(spans):
        a = collections.defaultdict(lambda: dict(booked=0, scheduled=0, live=0, sets=0, canceled=0))
        for r in rows:
            d = dt.date.fromisoformat(r['day'])
            if not any(w <= d <= w + dt.timedelta(days=4) for w in spans): continue
            for k in (r['setter'], 'team'):
                x = a[k]; x['booked'] += r['booked_calls'] or 0; x['scheduled'] += r['scheduled_calls'] or 0
                x['live'] += r['live_calls'] or 0; x['sets'] += r['inbound_sets'] or 0; x['canceled'] += r['sets_canceled'] or 0
        for x in a.values(): x['rate'] = x['live'] / x['scheduled'] if x['scheduled'] else None
        return a

    # ready: Friday's rows are in for all three setters (the 9am Monday scorecard run saves them)
    have = {(r['day'], r['setter']) for r in rows}
    missing = [k for k, _ in SETTERS if (fri.isoformat(), k) not in have]
    L, P = agg([last]), agg([prev])
    MON, PMON = agg(f['weeks']), agg(f['pweeks'])
    has_prev_month = any(dt.date.fromisoformat(r['day']) >= f['pweeks'][0] and dt.date.fromisoformat(r['day']) < f['weeks'][0] for r in rows)
    mname = dt.date(*f['ym'], 1).strftime('%B'); pname = dt.date(*f['pym'], 1).strftime('%B')

    def chg(m, a, b, vs):
        if b is None or a is None: return f'<div class="d na">no {vs} data</div>'
        if m == 'rate':
            if a['rate'] is None or b['rate'] is None: return '<div class="d na">–</div>'
            d = round(100 * a['rate']) - round(100 * b['rate']); txt = f"{'+' if d > 0 else '−'}{abs(d)} pts"
        else:
            d = a[m] - b[m]; txt = f"{'+' if d > 0 else '−'}{abs(d)}"
            if b[m]: txt += f" ({'+' if d >= 0 else '−'}{abs(round(100 * d / b[m]))}%)"
        if d == 0: return '<div class="d na">no change</div>'
        return f'<div class="d {"up" if d > 0 else "dn"}">{txt}</div>'

    def val(m, x):
        if x is None: return '–'
        v = x[m]; return '–' if v is None else (f'{round(100 * v)}%' if m == 'rate' else f'{v:,}')

    TILES = [('booked', 'Booked calls', None),
             ('scheduled', 'Scheduled calls', 'booked calls − day‑before cancellations/ reschedules'),
             ('live', 'Live calls', None), ('rate', 'Show rate', 'live ÷ scheduled'),
             ('sets', 'Sets', 'to a closer'), ('canceled', 'Sets canceled', 'call never happened with closer')]

    def cells(a, b, vs, cmp=None, big=False):
        out = ''
        for m, lab, sub in TILES:
            kind = 'set' if m in ('sets', 'canceled') else 'call'
            d = chg(m, a, b, vs) if m != 'canceled' and (cmp is None or m in cmp) else ''
            out += f'<div class="tl {kind}{" big" if big else ""}"><div class="n">{val(m, a)}</div>{d}</div>'
        return out

    g = '<div class="bs"><div></div>' + ''.join(
        f'<div class="hd"><div class="k">{lab}</div>' + (f'<div class="s">{sub}</div>' if sub else '') + '</div>' for m, lab, sub in TILES)
    g += f'<div class="sec"><b>Team</b> ({rng(last)} vs. the week before) <i>Dave, Jordan, Jose</i></div>'
    g += '<div class="nm">Team</div>' + cells(L.get('team'), P.get('team'), 'the week before', big=True)
    g += f'<div class="sec"><b>By setter</b> ({rng(last)} vs. the week before)</div>'
    for k, nm in SETTERS:
        g += f'<div class="nm">{nm}</div>' + cells(L.get(k), P.get(k), 'the week before', cmp=('rate', 'sets'))
    if f['month_end']:
        span = rng(f['weeks'][0], end=f['weeks'][-1] + dt.timedelta(days=4))
        g += f'<div class="sec"><b>Month of {mname}</b> ({span} vs. month of {pname}) <i>Team: Dave, Jordan, Jose</i></div>'
        g += (f'<div class="nm">{dt.date(*f["ym"], 1).strftime("%b")}</div>'
              + cells(MON.get('team'), PMON.get('team') if has_prev_month else None, pname, big=True))
    g += '</div>'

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
    page = f"""<!doctype html><html data-theme="light"><head><meta charset="utf-8"><title>Weekly setter review</title>{css}</head><body>
<div class="card" id="c"><div><div class="eyebrow">Inbound setters · weekly management view</div>
<h1>Week {f['n']} of {mname} <span>({rng(last)})</span></h1><div class="meta">Sent Monday, {send.strftime('%b')} {send.day}, {send.year}</div></div>
{g}
<p class="ft">Show rate = live ÷ scheduled. Sets include sets whose closer call was later canceled (sets canceled: the closer call never happened). A week belongs to the month its Thursday falls in.</p>
</div></body></html>"""
    od = pathlib.Path(out_dir); od.mkdir(parents=True, exist_ok=True)
    stem = f"weekly-mgmt-{last.isoformat()}"
    hp = od / f"{stem}.html"; hp.write_text(page); png = od / f"{stem}.png"
    asyncio.run(_shot(str(hp.resolve()), str(png)))
    e = fri
    title = (f"Weekly setter review: {last.strftime('%b')} {last.day} - "
             + (f"{e.day}" if e.month == last.month else f"{e.strftime('%b')} {e.day}") + f", {e.year}")
    print(json.dumps(dict(ready=not missing, missing_friday=missing, week=last.isoformat(), title_line=title,
                          png=str(png), month_end=f['month_end'],
                          team=dict(L.get('team') or {}), has_prev_month=has_prev_month), indent=1, default=str))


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
    if sys.argv[1] == 'plan': plan(dt.date.fromisoformat(sys.argv[2]))
    else: build(sys.argv[2], dt.date.fromisoformat(sys.argv[3]), sys.argv[4])
