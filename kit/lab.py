# SMB Lab helpers (Sheila, Dec 10, 2026: the inbound and outbound scorecard tables moved off setter-data and now live in lab.* in call-reviewer).
# Plain Python, no network calls.
#
# Writes: upsert_files() turns rows into .sql files. The routine sends each file, exactly as written, with the SMB Lab
#   connector (smb_lab_sql), one call per file. Each file is one INSERT ... ON CONFLICT DO UPDATE built with
#   jsonb_populate_recordset, so Postgres types every value from the table itself (jsonb, arrays, dates). Like the old
#   PostgREST merge-duplicates upsert, only the columns present in the rows are written; the rest keep their values.
#   Each file ends by returning how many rows it upserted.
# Reads: read_cmd() writes the query to a small JSON file and prints ONE inline curl to the call-reviewer read-only
#   query endpoint (the network proxy adds the read-only key). load_rows() reads the saved answer back as a plain list of
#   rows, in the same JSON format setter-data's REST API returned (json_agg), and also accepts an old plain list.
import json, os

READ_URL = 'https://api.supabase.com/v1/projects/rcpzrxuhzacakrlglxuv/database/query/read-only'
MAX_SQL = 50000          # bytes of row data per smb_lab_sql call (the skill's limit is about 50KB)
TAG = '$labrows$'


def upsert_files(out_dir, name, table, conflict, rows):
    """Write <out_dir>/up_<name>_NN.sql for rows (list of dicts). Returns the file paths (none when rows is empty)."""
    if not rows: return []
    keys = [k.strip() for k in conflict.split(',')]
    cols = []
    for r in rows:
        for c in r:
            if c not in cols: cols.append(c)
    sets = ', '.join(f'{c} = excluded.{c}' for c in cols if c not in keys)
    tail = f'on conflict ({", ".join(keys)}) do ' + (f'update set {sets}' if sets else 'nothing')
    files, chunk, size = [], [], 0

    def flush():
        if not chunk: return
        data = json.dumps(chunk, default=str, ensure_ascii=False)
        if TAG in data: raise SystemExit(f'{name}: row data contains {TAG}')
        p = os.path.join(out_dir, f'up_{name}_{len(files):02d}.sql')
        with open(p, 'w') as f:
            f.write(f'with up as (\n  insert into {table} ({", ".join(cols)})\n'
                    f'  select {", ".join(cols)} from jsonb_populate_recordset(null::{table}, {TAG}{data}{TAG}::jsonb)\n'
                    f'  {tail}\n  returning 1\n)\nselect \'{table}\' as tbl, count(*) as upserted from up;\n')
        files.append(os.path.abspath(p)); chunk.clear()

    for r in rows:
        n = len(json.dumps(r, default=str, ensure_ascii=False)) + 2
        if chunk and size + n > MAX_SQL: flush(); size = 0
        chunk.append(r); size += n
    flush()
    return files


def read_cmd(sql, out_file, query_dir='.'):
    """Print one curl command that saves the rows of `sql` (a single SELECT) to out_file, run from query_dir."""
    q = os.path.splitext(os.path.basename(out_file))[0]
    body = os.path.join(query_dir, f'q-{q}.json')
    os.makedirs(query_dir, exist_ok=True)
    json.dump({'query': f"select coalesce(json_agg(t), '[]'::json) as rows from ({sql}) t"}, open(body, 'w'))
    return f'curl -s -X POST "{READ_URL}" -H "Content-Type: application/json" -d @{os.path.abspath(body)} -o {out_file}'


SKIP_COMPARE = ('last_run_id', 'updated_at', 'last_seen_at')


def _norm(v):
    import datetime as dt
    if isinstance(v, bool) or v is None: return v
    if isinstance(v, (int, float)): return round(float(v), 6)
    if isinstance(v, str) and len(v) >= 19 and v[4] == '-' and v[10] in 'T ':
        try:
            t = dt.datetime.fromisoformat(v.replace('Z', '+00:00'))
            return t.astimezone(dt.timezone.utc).isoformat() if t.tzinfo else t.isoformat()
        except ValueError: return v
    if isinstance(v, list): return [_norm(x) for x in v]
    if isinstance(v, dict): return {k: _norm(x) for k, x in v.items()}
    return v


def changed_only(rows, saved, conflict):
    """rows that are new or differ from `saved` (rows read from lab) in any column they carry, ignoring run stamps."""
    keys = [k.strip() for k in conflict.split(',')]
    have = {tuple(str(r.get(k)) for k in keys): r for r in saved}
    out = []
    for r in rows:
        s = have.get(tuple(str(r.get(k)) for k in keys))
        if s is None or any(_norm(r[c]) != _norm(s.get(c)) for c in r if c not in SKIP_COMPARE):
            out.append(r)
    return out


def load_rows(path):
    """Rows saved by a read_cmd() curl (or an older plain list). Raises on an error answer."""
    x = json.load(open(path))
    if isinstance(x, list) and len(x) == 1 and isinstance(x[0], dict) and set(x[0]) == {'rows'}:
        return x[0]['rows'] or []
    if isinstance(x, list): return x
    raise SystemExit(f'{os.path.basename(path)}: {str(x)[:300]}')


if __name__ == '__main__':
    # python3 lab.py upsert <lab.table> <conflict,cols> <rows.json> <out_dir> [name]
    #   rows.json: a JSON list of row objects. Prints each .sql file to send with smb_lab_sql.
    import sys
    if len(sys.argv) < 6 or sys.argv[1] != 'upsert':
        raise SystemExit('usage: python3 lab.py upsert <lab.table> <conflict,cols> <rows.json> <out_dir> [name]')
    _, _, tbl, oc, src, out = sys.argv[:6]
    if not tbl.startswith('lab.'): raise SystemExit('table must be lab.<name>')
    rows = json.load(open(src)); os.makedirs(out, exist_ok=True)
    for p in upsert_files(out, sys.argv[6] if len(sys.argv) > 6 else tbl.split('.', 1)[1], tbl, oc, rows):
        print(p)
