# Step 2 of a monthly pull: the reads the build needs. Prints inline curl commands; run each from W exactly as printed.
#
#   python3 plan.py saved <W>     every booking, lead and decision saved so far in lab.setter_funnel_* (read-only query
#                                 endpoint, 1000 rows a page)
#   python3 plan.py sources <W>   after `saved` (and W/new_bookings.json, if a new month was pulled): writes the
#                                 call-reviewer query files for every lead in the study (EOD calls, 004 sales,
#                                 001 setter forms, lead names), in chunks, and prints their curls
import sys, os, json, glob
sys.path.insert(0, os.path.dirname(__file__))
from common import *

PAGES = 12          # 12,000 rows a table; `build` stops if a table fills its last page
CHUNK = 1200        # leads per call-reviewer query

FORMS_001 = 'actitype_7eSCr8m78jZ35sh13poUg8'                                       # 001 Pre-Discovery Call (setter)
SALE_TYPES = ('actitype_2LLzhdDhM4CMnuau6SIvIE', 'actitype_6YxgD90R8egIzqDnVfffk6')  # 004 New Sale
F = dict(sale_date='cf_L2qi59M4aK4GRpNMNCA5FKSllB42BaJehIbtVskqFKX', cash='cf_ZEqG2z7O1czIYeYtwBtC2r6XxEBzuZhl16nbRfvcc8M',
         contract='cf_erRcIRas5oT3Zf3aPNibYmhxcEii9X188kQzhSfZBwq', program='cf_8d0SE9oTqkK0vYR3p8RWBxb312W03gXWWamNY18BQ9h',
         outcome='cf_C6vBfqMyPQKFPCdDoVi2VxXD8yQhYo2Svnu8TrstKaz', quality='cf_HHIfWVEDPj6CTzFEUGcwkHlhWhoHNbBAwsq7UHR6UDZ',
         avatar='cf_UXULkufs3mDhU7NVUavKkeejImZuqb3LEFcEAORUDMb', ptype='cf_VzsnDPdz3FhFctUXEECIUUwCSBaG13JBiHLoboZHJwI',
         adate='cf_BCfWO3vvktp5zLyheZSvYYIVnrBzDzIQ9ZzGIj3cWxS', notes='cf_Pu5ktC6m2Ad9Gu0UEpe3UtfXOvg9RoZmojurmx7G5GJ')
SINCE = (START.replace(day=1) - __import__('datetime').timedelta(days=7)).isoformat()   # 2026-07-25


def saved(W):
    for name, (table, key) in LAB_TABLES.items():
        for p in range(PAGES):
            fn = f'q_saved_{name}_{p:02d}.json'
            dump({'query': f'select * from {table} order by {key} limit 1000 offset {p * 1000}'}, os.path.join(W, fn))
            print(f'curl -s -X POST "{CALL_REVIEWER_SQL}" -H "Content-Type: application/json" -d @{fn} -o saved_{name}_{p:02d}.json')


def pages(W, name):
    rows = []
    for f in sorted(glob.glob(os.path.join(W, f'saved_{name}_*.json'))):
        d = load(f)
        if not isinstance(d, list): raise SystemExit(f'{f}: not a row list: {str(d)[:200]}')
        rows += d
    return rows


def study_leads(W):
    bk = pages(W, 'bookings') + load(os.path.join(W, 'new_bookings.json'), [])
    dec = pages(W, 'decisions')
    ids = {b['lead_id'] for b in bk} | {d['decision'] for d in dec if d['decision_type'] == 'merged_lead'}
    return sorted(ids)


def sources(W):
    L = study_leads(W)
    cmds = []
    for i in range(0, len(L), CHUNK):
        part = sql_list(L[i:i + CHUNK]); n = i // CHUNK
        qs = {
            'calls': ("select lead_id, meeting_id, day::text, closer, starts_at, booked_at, call_type, source, booking_event, outcome, "
                      f"form_outcome, offer, price_shared, counted, held_from from eod.calls where lead_id in ({part}) and day >= '{SINCE}' "
                      "order by lead_id, starts_at"),
            'sales': (f"select lead_id, object_id, body->>'date_created' created, body->>'custom.{F['sale_date']}' sale_date, "
                      f"body->>'custom.{F['cash']}' cash, body->>'custom.{F['contract']}' contract, body->>'custom.{F['program']}' program, "
                      f"body->>'user_name' by_user from close_raw.current where kind='custom' and body->>'custom_activity_type_id' in "
                      f"('{SALE_TYPES[0]}','{SALE_TYPES[1]}') and lead_id in ({part})"),
            'forms': (f"select lead_id, object_id, body->>'date_created' created, body->>'custom.{F['outcome']}' outcome, "
                      f"body->>'custom.{F['quality']}' quality, body->>'custom.{F['avatar']}' avatar, body->>'custom.{F['ptype']}' ptype, "
                      f"body->>'custom.{F['adate']}' adate, body->>'user_name' by_user, left(body->>'custom.{F['notes']}',1500) notes "
                      f"from close_raw.current where kind='custom' and body->>'custom_activity_type_id'='{FORMS_001}' and lead_id in ({part}) "
                      f"and body->>'date_created' >= '{SINCE}'"),
            'names': f"select lead_id, body->>'display_name' as name from close_raw.current where kind='lead' and lead_id in ({part})",
        }
        for k, q in qs.items():
            fn = f'q_{k}_{n:02d}.json'
            dump({'query': q}, os.path.join(W, fn))
            cmds.append(f'curl -s -X POST "{CALL_REVIEWER_SQL}" -H "Content-Type: application/json" -d @{fn} -o src_{k}_{n:02d}.json')
    print('\n'.join(cmds))


if __name__ == '__main__':
    cmd, W = sys.argv[1], sys.argv[2]
    os.makedirs(W, exist_ok=True)
    {'saved': lambda: saved(W), 'sources': lambda: sources(W)}[cmd]()
