# Incomplete Typeform outbound funnel card (Sheila, Dec 2, 2026; layout approved as mockup v6): the second image in the
# weekly and monthly setter review threads. Built from Supabase only (public.outbound_sc_leads, filled by the daily 7am
# scorecards run, kit/run_direct.py --leads). No network calls in this file.
#
#   python3 it_funnel.py plan <SEND> [--month]       prints the Supabase GETs (inline curl, one per line: run each on its own)
#   python3 it_funnel.py build <leads_dir> <SEND> <out_dir> [--month]      (leads_dir holds the leads-*.json pages)
#       writes the card's .html/.png and prints JSON: skip, ready, png, team numbers
#
# Weekly (default): SEND is the Monday the card goes out; it covers the week before, Sunday to Saturday, vs. the week
#   before that. A week belongs to the month its Thursday falls in ("Week N of <Month>").
# Monthly (--month): SEND is the first weekday of a month; it covers the whole calendar month before, vs. the month
#   before that.
# Steps (Sheila, Dec 2, 2026: count dials and sets when they happen): leads came in (came_in_day in the period); dialed
#   (leads whose first dial was in the period, whenever they came in, any hour); set to a closer (leads whose outbound set
#   was in the period). Each lead counted once per step, under its assigned setter. A lead can come in one week and be
#   dialed or set the next: it shows on the next card, and a posted card never changes.
# Cards start with the period that starts on or after START (Sun Nov 29, 2026; Sheila, Dec 2, 2026). A period that starts before START gets no card
#   (skip true); the comparison shows only when the period before starts on or after START.
import sys, json, datetime as dt, pathlib, re, asyncio, calendar, html
from zoneinfo import ZoneInfo

HERE = pathlib.Path(__file__).parent
ET = ZoneInfo('America/New_York')
from lab import read_cmd, load_rows   # Dec 10, 2026 (Sheila): reads lab.outbound_sc_leads in call-reviewer
START = dt.date(2026, 11, 29)   # Sheila, Dec 2, 2026: from the week of Nov 29, so the first weekly card is Dec 7
COLS = 'lead_id,came_in_day,setter,first_dial_at,set_at,updated_at'
JOSE, JORDAN, NICK, NONE = '#2256b8', '#e0861a', '#2a9d6f', '#9a9ca1'
# Dec 4, 2026 (Sheila): Nick Lomahan (green) once Incomplete Typeform leads are assigned to him; shown only when he has
# a lead, dial or set in the period or the one before.
ALL_SETTERS = [('jose', 'Jose', JOSE), ('jordan', 'Jordan', JORDAN), ('nick', 'Nick', NICK)]
SETTERS = ALL_SETTERS


def frame(send, monthly):
    if monthly:
        b = send.replace(day=1) - dt.timedelta(days=1); a = b.replace(day=1)
        pb = a - dt.timedelta(days=1); pa = pb.replace(day=1)
    else:
        a = send - dt.timedelta(days=(send.weekday() + 1) % 7 + 7); b = a + dt.timedelta(days=6)   # Sunday to Saturday
        pa, pb = a - dt.timedelta(days=7), b - dt.timedelta(days=7)
    return a, b, pa, pb


def plan(send, monthly):
    a, b, pa, pb = frame(send, monthly)
    # one command per 1000-row page, each saved as leads-<offset>.json (kept from setter-data so the routine is unchanged)
    # leads that came in up to 62 days before the period before (the daily run re-saves that window) can be dialed or set in it
    lo = pa - dt.timedelta(days=62)
    sql = (f"select {COLS} from lab.outbound_sc_leads where came_in_day >= '{lo.isoformat()}' "
           f"and came_in_day <= '{b.isoformat()}' order by lead_id")
    print('\n'.join(read_cmd(f'{sql} limit 1000 offset {o}', f'leads-{o}.json', '../wm') for o in range(0, 4000, 1000)))
    # Dec 10, 2026: unchanged leads are no longer re-saved every day, so ready comes from today's run row
    print(read_cmd(f"select run_id, status, summary from lab.inbound_sc_runs where run_id >= '{send.isoformat()}' "
                   f"and run_id < '{(send + dt.timedelta(days=1)).isoformat()}'", 'runs.json', '../wm'))


def end_of(d): return dt.datetime.combine(d + dt.timedelta(days=1), dt.time(), ET)


def ts(s): return dt.datetime.fromisoformat(s.replace('Z', '+00:00')) if s else None


def tally(rows, a, b):
    beg, end = end_of(a - dt.timedelta(days=1)), end_of(b); out = {}
    inside = lambda s: bool(s) and beg <= ts(s) < end
    for step in ('came', 'dialed', 'sets'): out[step] = {k: 0 for k, _, _ in SETTERS + [(None, '', '')]}
    for r in rows:
        k = r.get('setter') if r.get('setter') in {s for s, _, _ in SETTERS} else None
        if a.isoformat() <= r['came_in_day'] <= b.isoformat(): out['came'][k] += 1
        if inside(r.get('first_dial_at')): out['dialed'][k] += 1
        if inside(r.get('set_at')): out['sets'][k] += 1
    return out


def rng(a, b, dow=False):
    f = (lambda d: f"{d.strftime('%a')}, {d.strftime('%b')} {d.day}") if dow else (lambda d: f"{d.strftime('%b')} {d.day}")
    if a.month == b.month and not dow: return f"{f(a)} - {b.day}, {b.year}"
    return f"{f(a)} - {f(b)}, {b.year}"


def build(leads_p, send, out_dir, monthly):
    a, b, pa, pb = frame(send, monthly)
    if a < START:
        print(json.dumps(dict(skip=True, reason=f'cards start with the period starting {START.isoformat()}; this one starts {a.isoformat()}'), indent=1))
        return
    rows = []
    src = pathlib.Path(leads_p)
    for f in (sorted(src.glob('leads-*.json')) if src.is_dir() else [src]):
        rows += load_rows(f)
    if len({r['lead_id'] for r in rows}) != len(rows): raise SystemExit('duplicate lead_id across pages')
    runs_p = (src if src.is_dir() else src.parent) / 'runs.json'
    if runs_p.exists():   # Dec 10, 2026: today's inbound run saved the leads (it-leads.json) to lab
        ready = any(r.get('status') == 'ok' and (r.get('summary') or {}).get('leads_saved') is not None for r in load_rows(runs_p))
    else:
        ready = any(ts(r['updated_at']).astimezone(ET).date() == send for r in rows if r.get('updated_at'))
    global SETTERS   # Jose and Jordan always; Nick only once he has leads in the two periods (Dec 4, 2026)
    lo_p = (pa if pa >= START else a).isoformat()
    def touched(k):
        return any(r.get('setter') == k and (lo_p <= r['came_in_day'] <= b.isoformat() or
                   any(x and lo_p <= ts(x).astimezone(ET).date().isoformat() <= b.isoformat() for x in (r.get('first_dial_at'), r.get('set_at'))))
                   for r in rows)
    SETTERS = [x for x in ALL_SETTERS if x[0] in ('jose', 'jordan') or touched(x[0])]
    L = tally(rows, a, b); has_prev = pa >= START; P = tally(rows, pa, pb) if has_prev else None
    T = {k: sum(v.values()) for k, v in L.items()}; TP = {k: sum(v.values()) for k, v in P.items()} if P else None

    def chg(x, y):
        if y is None: return ''
        d = x - y
        if not d: return '<span class="d na">no change</span>'
        pc = f" ({'+' if d > 0 else ''}{round(100 * d / y)}%)" if y else ''
        return f'<span class="d {"up" if d > 0 else "dn"}">{"+" if d > 0 else ""}{d}{pc}</span>'

    def pts(r, rp, dec):
        if r is None or rp is None: return ''
        d = round(r - rp, 1) if dec else round(r - rp)
        if not d: return '<span class="d na">no change</span>'
        return f'<span class="d {"up" if d > 0 else "dn"}">{"+" if d > 0 else ""}{d} pts</span>'

    def rate(n, dn): return 100 * n / dn if dn else None
    dr = rate(T['dialed'], T['came']); sr = rate(T['sets'], T['dialed'])
    drp = rate(TP['dialed'], TP['came']) if TP else None; srp = rate(TP['sets'], TP['dialed']) if TP else None

    def bar(k):
        top = T['came'] or 1; w = lambda n: f'{max(n / top * 100, 1.2 if n else 0):.2f}%'
        segs = [(L[k][s], c) for s, _, c in SETTERS] + [(L[k][None], NONE)]
        return '<div class="tr">' + ''.join(f'<i style="width:{w(n)};background:{c}"></i>' for n, c in segs if n) + '</div>'

    def split(k):
        out = ''.join(f'<b style="color:{c}">{nm} {L[k][s]}</b>' for s, nm, c in SETTERS)
        return out + (f'<b style="color:{NONE}">Unassigned {L[k][None]}</b>' if L['came'][None] else '')

    def ratel(r, rp, n, dn, label, dec):
        if r is None: return f'<div class="rr"><span class="x">×</span><b>-</b> {label} <span class="of">(none {"came in" if label.startswith("of") else "dialed"})</span></div>'
        v = f'{r:.1f}%' if dec else f'{round(r)}%'
        return f'<div class="rr"><span class="x">×</span><b>{v}</b> {label} <span class="of">({n} of {dn})</span> {pts(r, rp, dec)}</div>'

    body = ''
    steps = [('came', 'Leads came in'), ('dialed', 'Dialed'), ('sets', 'Set to a closer')]
    for i, (k, lab) in enumerate(steps):
        if k == 'dialed': body += ratel(dr, drp, T['dialed'], T['came'], 'of leads dialed', False)
        if k == 'sets': body += ratel(sr, srp, T['sets'], T['dialed'], 'set rate', True)
        body += (f'<div class="row"><div class="lft"><div class="k">{lab}</div><div class="bn"><span class="big">{T[k]}</span>'
                 f'{chg(T[k], TP[k] if TP else None)}</div></div><div class="rgt">{bar(k)}<div class="spl">{split(k)}</div></div></div>')

    if monthly:
        eyebrow = 'Incomplete Typeform outbound · monthly management view'
        h1 = f"Month of {a.strftime('%B')} <span>({rng(a, b)})</span>"
        vs = f"vs. {pa.strftime('%B')}" if has_prev else f"no {pa.strftime('%B')} data (leads saved from {START.strftime('%b')} {START.day})"
        by, per = 'during the month', 'vs. the month before. The whole calendar month, every day'
        stem = f"it-funnel-monthly-{a.strftime('%Y-%m')}"
    else:
        th = a + dt.timedelta(days=4); n = (th.day - 1) // 7 + 1
        eyebrow = 'Incomplete Typeform outbound · weekly management view'
        h1 = f"Week {n} of {th.strftime('%B')} <span>({rng(a, b, dow=True)})</span>"
        vs = (f"vs. the week before ({rng(pa, pb)})" if has_prev
              else f"no data for the week before (leads saved from {START.strftime('%b')} {START.day})")
        by, per = 'during the week', 'vs. the week before. Weeks run Sunday to Saturday'
        stem = f"it-funnel-weekly-{a.isoformat()}"
    foot = ("Leads came in: every lead that entered the Incomplete Typeform list, split by the setter it is assigned to (Close "
            f"field Incomplete Typeform User), any time of day. Dialed: leads first dialed {by}, whenever they came in, any hour. "
            f"Set to a closer: leads set to a closer {by} (outbound sets only). Each lead counted once per step, under the setter "
            f"it is assigned to. Of leads dialed = dialed ÷ came in; set rate = sets ÷ dialed. Changes are for the team, {per}. "
            "From Supabase (outbound_sc_leads).")

    css = "".join(re.findall(r"<style>.*?</style>", (HERE / "template.html").read_text(), re.S)).replace(
        "__FONT__", (HERE / "manrope.b64").read_text().strip())
    css += """<style>
.card{max-width:980px;gap:16px} h1{font-size:26px} h1 span{color:var(--ink2);font-weight:700}
.sub{color:var(--ink2);font-size:13.5px;margin:0}
.k{font-size:12px;font-weight:800;letter-spacing:.05em;text-transform:uppercase;color:var(--ink2)}
.big{font-size:56px;font-weight:800;line-height:1;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.d{font-size:14px;font-weight:800} .d.up{color:var(--good)} .d.dn{color:var(--bad)} .d.na{color:var(--ink3)}
.tr{height:12px;background:#e8ecf6;border-radius:6px;display:flex;overflow:hidden} .tr i{display:block;height:100%}
.spl{display:flex;gap:14px;font-size:15px;font-weight:800}
.gb{display:flex;flex-direction:column;gap:6px}
.row{display:grid;grid-template-columns:330px 1fr;gap:24px;align-items:center;padding:6px 0}
.bn{display:flex;align-items:baseline;gap:12px;margin-top:2px}
.rgt{display:flex;flex-direction:column;gap:8px}
.rr{font-size:15px;color:var(--ink2);padding:4px 0 4px 2px;border-top:1px dashed var(--line);border-bottom:1px dashed var(--line)}
.rr b{font-size:22px;color:var(--ink);font-weight:800} .rr .of{color:var(--ink3);font-size:13px}
.x{display:inline-flex;width:26px;height:26px;border-radius:50%;background:var(--track);color:var(--ink2);align-items:center;justify-content:center;font-weight:800;font-size:17px;margin-right:10px;vertical-align:2px}
.lg{display:flex;gap:18px;font-size:12.5px;color:var(--ink2)} .lg i{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:6px;vertical-align:-1px}
.ft{font-size:11.5px;color:var(--ink3);margin:0;line-height:1.45}
</style>"""
    legend = ''.join(f'<span><i style="background:{c}"></i>{nm}</span>' for _, nm, c in SETTERS)
    if L['came'][None]: legend += f'<span><i style="background:{NONE}"></i>Unassigned</span>'
    page = f"""<!doctype html><html data-theme="light"><head><meta charset="utf-8"><title>Incomplete Typeform funnel</title>{css}</head><body>
<div class="card" id="c"><div><div class="eyebrow">{eyebrow}</div><h1>{h1}</h1>
<div class="meta">Sent {send.strftime('%A')}, {send.strftime('%b')} {send.day}, {send.year}</div></div>
<p class="sub">Team funnel ({' and '.join(nm for _, nm, _ in SETTERS) if len(SETTERS) < 3 else ', '.join(nm for _, nm, _ in SETTERS[:-1]) + ' and ' + SETTERS[-1][1]}), {html.escape(vs)}. Dials and sets count in the {'month' if monthly else 'week'} they happened, whenever the lead came in.</p>
<div class="gb">{body}</div>
<div class="lg">{legend}</div>
<p class="ft">{foot}</p>
</div></body></html>"""
    od = pathlib.Path(out_dir); od.mkdir(parents=True, exist_ok=True)
    hp = od / f"{stem}.html"; hp.write_text(page); png = od / f"{stem}.png"
    asyncio.run(_shot(str(hp.resolve()), str(png)))
    print(json.dumps(dict(skip=False, ready=ready, covers=[a.isoformat(), b.isoformat()], png=str(png), has_prev=has_prev,
                          team=T, by_setter={k: {s or 'unassigned': n for s, n in v.items()} for k, v in L.items()}), indent=1))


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
    args = [x for x in sys.argv[1:] if x not in ('--month',) and not x.startswith('--start=')]
    monthly = '--month' in sys.argv
    for x in sys.argv[1:]:
        if x.startswith('--start='): START = dt.date.fromisoformat(x[8:])   # testing only
    if args[0] == 'plan': plan(dt.date.fromisoformat(args[1]), monthly)
    else: build(args[1], dt.date.fromisoformat(args[2]), args[3], monthly)
