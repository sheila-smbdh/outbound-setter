# Record a decision on one lead (a judgment call a counting rule can't make by itself) so every later build uses it.
# Decisions go to W/saved_decisions_zz_new.json, which build.py reads like the saved pages, and which the run upserts
# to setter-data public.setter_funnel_decisions (decision_id is the key, so a newer decision replaces an older one).
#
#   python3 decide.py <W> <type> <funnel|both> <lead_id> <decision> "<evidence>" "<decided_by>" [--open]
#
# type and decision (build.py reads exactly these):
#   setter_call_held   held | not held        evidence starting "No setter form" applies only when the lead has no form
#   set                set                    lets a setter-booked closer call outside the windows count (Close notes)
#   closer_call_held   not held | ...         put the EOD meeting id (acti_...) in the evidence to mark that call a no-show;
#                                             with no acti_ id, "not held" means no closer call was live
#   offer              offer | no offer | unknown
#   cash               $18,000                replaces the 004 form's cash for that lead's sale
#   merged_lead        <surviving lead_id>    the booked lead was merged in Close
# decided_by: "Sheila", "Claude (from Close)", "Claude (from Slack)" or "Claude (rule)".
# --open: not settled; Sheila decides (status "open: for Sheila"). Open decisions change nothing in the build.
import sys, os, json, datetime as dt
sys.path.insert(0, os.path.dirname(__file__))
from common import load, dump

TYPES = {'setter_call_held', 'set', 'closer_call_held', 'offer', 'cash', 'merged_lead'}

if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != '--open']; is_open = '--open' in sys.argv
    W, t, fun, lead, value, evidence, by = a[:7]
    if t not in TYPES: raise SystemExit(f'type must be one of {sorted(TYPES)}')
    if not lead.startswith('lead_'): raise SystemExit('lead_id must start with lead_')
    if fun not in ('intro', 'welcome', 'both'): raise SystemExit('funnel must be intro, welcome or both')
    if '—' in evidence: raise SystemExit('no em dashes')
    p = os.path.join(W, 'saved_decisions_zz_new.json')
    rows = [r for r in load(p, []) if r['decision_id'] != f'{fun}|{lead}|{t}']
    rows.append(dict(decision_id=f'{fun}|{lead}|{t}', lead_id=lead, funnel=None if fun == 'both' else fun, lead_name=None,
                     decision_type=t, decision=value, evidence=evidence, decided_by=by,
                     decided_on=None if is_open else dt.date.today().isoformat(),
                     status='open: for Sheila' if is_open else 'settled'))
    dump(rows, p)
    print(f'{len(rows)} new decisions in {p}')
