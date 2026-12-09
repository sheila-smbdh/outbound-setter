# Shared helpers for the Intro vs Welcome setter funnel kit (Sheila, Dec 9, 2026).
# No network calls anywhere in this kit: scripts write query files and print the inline curl commands to run.
import json, datetime as dt, calendar
from zoneinfo import ZoneInfo

ET = ZoneInfo('America/New_York')
START = dt.date(2026, 8, 1)          # first cohort month of the study
INTRO_EVENT = 'Intro Call With SMB Deal Hunter Pro'
WELCOME_EVENT = 'Welcome Call with SMB Deal Hunter Pro'
EVENT_NAME = {'intro': INTRO_EVENT, 'welcome': WELCOME_EVENT}
# Calendly event types: Intro = emorg_intro, Welcome = wb_intro
EVENT_TYPE = {'702861d4': 'intro', 'f6f67cd4': 'welcome'}
CAL_ORG = 'https://api.calendly.com/organizations/a2c22cc2-7dde-4e50-bb22-4d5fc629e421'
# The study's own tables live in SMB Lab (call-reviewer schema lab), Sheila, Dec 9, 2026. Reads go through the read-only
# query endpoint below; writes go through the SMB Lab connector (smb_lab_sql, as sheila_builder), never curl.
LAB_TABLES = {'bookings': ('lab.setter_funnel_bookings', 'booking_uri'),
              'leads': ('lab.setter_funnel_leads', 'funnel, lead_id'),
              'decisions': ('lab.setter_funnel_decisions', 'decision_id')}
CALL_REVIEWER_SQL = 'https://api.supabase.com/v1/projects/rcpzrxuhzacakrlglxuv/database/query/read-only'

# Reason groups for held-but-not-set leads (Sheila, Dec 8, 2026; timing and spouse split on Dec 9)
REASONS = [
    'Too early / just exploring, no urgency',
    'Not enough capital (financial DQ)',
    'Shopping competitors / price or trust objection',
    'Not a fit for the offer',
    'Agreed to a closer call but never booked it',
    'Not interested',
    'Low engagement / poor call',
    'Timing: travel, a move or another life event',
    'Needs spouse, partner or family to decide',
    'No setter notes on the form',
    'Closer call booked before the setter call (not a set by rule)',
    'Booked a closer themselves (not a setter set)',
]


def ts(s):
    if not s: return None
    s = str(s).replace(' ', 'T').replace('Z', '+00:00')
    if s.endswith('+00'): s += ':00'
    d = dt.datetime.fromisoformat(s)
    return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)


def etd(x):
    return ts(x).astimezone(ET).date() if x else None


def month_span(ym):
    y, m = map(int, ym.split('-'))
    return dt.date(y, m, 1), dt.date(y, m, calendar.monthrange(y, m)[1])


def utc_bounds(ym):
    """ET month as UTC instants (ISO, Z)."""
    a, b = month_span(ym)
    lo = dt.datetime.combine(a, dt.time(), ET).astimezone(dt.timezone.utc)
    hi = dt.datetime.combine(b + dt.timedelta(days=1), dt.time(), ET).astimezone(dt.timezone.utc)
    f = lambda d: d.strftime('%Y-%m-%dT%H:%M:%SZ')
    return f(lo), f(hi)


def prev_month(d):
    p = d.replace(day=1) - dt.timedelta(days=1)
    return f'{p.year:04d}-{p.month:02d}'


def first_weekday(d):
    x = d.replace(day=1)
    while x.weekday() > 4: x += dt.timedelta(days=1)
    return x


_RAISE = object()


def load(path, default=_RAISE):
    try:
        with open(path) as f: return json.load(f)
    except FileNotFoundError:
        if default is _RAISE: raise
        return default


def dump(obj, path):
    with open(path, 'w') as f: json.dump(obj, f, default=str)


def sql_list(ids):
    return ','.join("'" + i.replace("'", "''") + "'" for i in sorted(set(ids)))
