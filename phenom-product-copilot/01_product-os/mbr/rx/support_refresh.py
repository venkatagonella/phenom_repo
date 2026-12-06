#!/usr/bin/env python3
"""Rebuild data.json for the Quality & Support slides from saved Jira pages + ServiceNow monthly results.

    python3 support_refresh.py defects <raw-dir> [--labels <labels.json>]    # slides/17-defects
    python3 support_refresh.py sr <raw-dir> [--labels <labels.json>]         # slides/18-service-requests
    add --details <rows.json> (sheet rows with "JIRA ID", "JIRA - Client") for the customer column of the ticket popup

--labels: the triaged tickets (category / sub-category per Jira ticket) as a list of
  {"key", "pod": "CRM - Core"|"CRM - Profile", "kind": "Defect"|"Service Request", "month": "YYYY-MM", "l1", "l2", "product"}
  built from the "RX - Service Request Analysis" sheet. It replaces the sample feature-area table with real counts for the
  months that are labelled (status proposed until a PM reviews them).

<raw-dir> (keep it in your personal vault, not in this repo) holds:
  core_p*.json, profile_p*.json   Jira search pages (Atlassian MCP searchJiraIssuesUsingJql, JQL in the slide's
                                  query.sql, fields: created, customfield_18695). Pages over the size limit are saved
                                  to a file by Claude Code; copy them in as-is.
  servicenow_monthly.json         {"months": [12 x YYYY-MM], "Core": {"sn", "sup", "impl", ["requestTypes"]}, "Profile": {...}}
                                  from section 1 (and 3 for SR) of the slide's query.sql.
Only counts are written to data.json: no ticket keys, no customer names. The Jira keys behind each Jira number and each
ticket's summary, customer, status and created date go to the local overlay <LOCAL>/<slide folder>.json (personal vault,
merged by build.py), so on this laptop the Jira numbers open the list of their tickets with links to Jira. Summary and status
come from Snowflake's Jira copy (SPX_DB.JIRA_REPLICA_V2, one browser login), cached in <raw-dir>/ticket_details.json.
"""
import copy, glob, importlib.util, json, os, sys
from collections import defaultdict
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
LOCAL = os.environ.get('RX_MBR_LOCAL', os.path.join(HERE, '..', '..', '..', '02_personal-os', 'outputs', 'mbr-rx', 'local'))
KEY_FIELDS = ('keys', 'totalKeys')
NOT_CLASSIFIED = 'Not classified'
KINDS = {
    'defects': {'kind': 'Defect', 'noun': 'Defects', 'folder': '17-defects', 'sn': 'ServiceNow defects', 'jira': 'Jira defects',
                'jiraTitle': 'Jira defects by category', 'volume': 'Defect volume'},
    'sr': {'kind': 'Service Request', 'noun': 'Service requests', 'folder': '18-service-requests', 'sn': 'ServiceNow service requests', 'jira': 'Jira service requests',
           'jiraTitle': 'Jira service requests by category', 'snTypesTitle': 'ServiceNow service requests by type', 'volume': 'Service request volume'},
}


def jira_counts(raw, prod, months):
    issues = {}
    for f in sorted(glob.glob(os.path.join(raw, f'{prod}_p*.json'))):
        for n in json.load(open(f, encoding='utf-8'))['issues']['nodes']:
            issues[n['key']] = n['fields']
    idx = {m: i for i, m in enumerate(months)}
    total = [0] * 12
    l1 = defaultdict(lambda: [0] * 12)
    l2 = defaultdict(lambda: defaultdict(lambda: [0] * 12))
    kt = [[] for _ in range(12)]
    k1 = defaultdict(lambda: [[] for _ in range(12)])
    k2 = defaultdict(lambda: defaultdict(lambda: [[] for _ in range(12)]))
    created = {}
    for key, f in issues.items():
        i = idx.get(f['created'][:7])
        if i is None:
            continue
        created[key] = f['created'][:10]
        cf = f.get('customfield_18695') or {}
        a = (cf.get('value') or '').strip() or NOT_CLASSIFIED
        b = ((cf.get('child') or {}).get('value') or '').strip()
        total[i] += 1
        kt[i].append(key)
        l1[a][i] += 1
        k1[a][i].append(key)
        if b:
            l2[a][b][i] += 1
            k2[a][b][i].append(key)
    order = sorted(l1, key=lambda k: (k == NOT_CLASSIFIED, -sum(l1[k])))
    rows = [{'label': a, 'data': l1[a], 'keys': k1[a],
             'children': [{'label': b, 'data': d, 'keys': k2[a][b]} for b, d in sorted(l2[a].items(), key=lambda kv: -sum(kv[1]))]}
            for a in order]
    return total, rows, kt, created


def feature_table(cfg, labels, pod, months, jira_total, jira_keys):
    """Category / sub-category counts for the labelled months only."""
    rows = [x for x in labels if x['pod'] == f'CRM - {pod}' and x['kind'] == cfg['kind']]
    lm = sorted({x['month'] for x in rows})
    if not lm:
        return None
    idx = {m: i for i, m in enumerate(lm)}
    l1 = defaultdict(lambda: [0] * len(lm))
    l2 = defaultdict(lambda: defaultdict(lambda: [0] * len(lm)))
    k1 = defaultdict(lambda: [[] for _ in lm])
    k2 = defaultdict(lambda: defaultdict(lambda: [[] for _ in lm]))
    for x in rows:
        i = idx[x['month']]
        a = x['l1'] or 'No category'
        b = x['l2'] or '(no sub-category)'
        if x['product'] and x['product'] != f'CRM - {pod}':
            b += f" ({x['product']})"
        l1[a][i] += 1
        l2[a][b][i] += 1
        k1[a][i].append(x['key'])
        k2[a][b][i].append(x['key'])
    total = [jira_total[months.index(m)] if m in months else sum(l1[a][idx[m]] for a in l1) for m in lm]
    tkeys = [jira_keys[months.index(m)] if m in months else [] for m in lm]
    out = [{'label': a, 'data': l1[a], 'keys': k1[a],
            'children': [{'label': b, 'data': d, 'keys': k2[a][b]} for b, d in sorted(l2[a].items(), key=lambda kv: -sum(kv[1]))]}
           for a in sorted(l1, key=lambda k: -sum(l1[k]))]
    gap = [t - sum(r['data'][i] for r in out) for i, t in enumerate(total)]
    if any(g > 0 for g in gap):
        done = [set(k for r in out for k in r['keys'][i]) for i in range(len(lm))]
        out.append({'label': 'Not labelled yet', 'data': [max(g, 0) for g in gap],
                    'keys': [[k for k in tkeys[i] if k not in done[i]] for i in range(len(lm))]})
    cols = [date(int(m[:4]), int(m[5:]), 1).strftime('%b') for m in lm]
    return {'title': f"{cfg['noun']} by feature area", 'cols': cols, 'total': total, 'totalKeys': tkeys, 'rows': out}


def strip_keys(o):
    if isinstance(o, dict):
        return {k: strip_keys(v) for k, v in o.items() if k not in KEY_FIELDS}
    return [strip_keys(v) for v in o] if isinstance(o, list) else o


def ticket_details(raw, keys):
    """{key: [summary, status]} from Snowflake's Jira copy, cached in <raw>/ticket_details.json (fetches missing keys only)."""
    path = os.path.join(raw, 'ticket_details.json')
    have = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}
    todo = sorted(set(keys) - set(have))
    if todo:
        spec = importlib.util.spec_from_file_location('rx04', os.path.join(HERE, 'slides', '04-active-accounts', 'refresh.py'))
        rx04 = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(rx04)
        sf, cur, _ = rx04.connect()
        try:
            for i in range(0, len(todo), 500):
                chunk = todo[i:i + 500]
                cur.execute(f"""SELECT i.KEY, i.SUMMARY, s.NAME FROM SPX_DB.JIRA_REPLICA_V2.ISSUE i
                    LEFT JOIN SPX_DB.JIRA_REPLICA_V2.STATUS s ON s.ID = TRY_TO_NUMBER(i.STATUS)
                    WHERE i.KEY IN ({rx04.sql_list(chunk)})""")
                for k, summ, st in cur.fetchall():
                    have[k] = [summ or '', st or '']
        finally:
            sf.close()
        json.dump(have, open(path, 'w', encoding='utf-8'), ensure_ascii=False)
        print(f'  ticket details: fetched {len(todo)} keys from Snowflake ({len(set(todo) - set(have))} not found)')
    return have


def main(kind, raw, triaged=None, details=None):
    cfg = KINDS[kind]
    sn = json.load(open(os.path.join(raw, 'servicenow_monthly.json'), encoding='utf-8'))
    months = sn['months']
    labels = [date(int(m[:4]), int(m[5:]), 1).strftime('%b') for m in months]
    path = os.path.join(HERE, 'slides', cfg['folder'], 'data.json')
    data = json.load(open(path, encoding='utf-8'))
    tabs, created = [], {}
    for pod in ('Core', 'Profile'):
        s = sn[pod]
        total, rows, tkeys, cr = jira_counts(raw, pod.lower(), months)
        created.update(cr)
        pct = lambda part: [round(100 * p / t) if t else None for p, t in zip(part, s['sn'])]
        tables = [{'title': cfg['jiraTitle'], 'total': total, 'totalKeys': tkeys, 'rows': rows}]
        if cfg.get('snTypesTitle') and s.get('requestTypes'):
            tables.append({'title': cfg['snTypesTitle'], 'total': s['sn'], 'rows': s['requestTypes']})
        feat = feature_table(cfg, triaged, pod, months, total, tkeys) if triaged else None
        if feat:
            tables.append(feat)
        tabs.append({
            'monthLabels': labels,
            'lines': [{'label': cfg['sn'], 'data': s['sn']}, {'label': cfg['jira'], 'data': total}],
            'total': total,
            'rowsTitle': cfg['volume'],
            'rows': [
                {'label': cfg['sn'], 'data': s['sn'], 'hl': True},
                *([{'label': 'ServiceNow No-Cost MSR', 'data': s['msr']}] if 'msr' in s else []),
                {'label': cfg['jira'], 'data': total, 'hl': True, 'keys': tkeys},
                {'label': '% handled by product engineering', 'data': pct(s['sup']), 'fmt': '%'},
                {'label': 'Raised during implementation', 'data': s['impl']},
                {'label': '% raised during implementation', 'data': pct(s['impl']), 'fmt': '%'},
            ],
            'categoryTables': tables,
            'featureSample': not feat,
        })
    # committed: counts only; local overlay: the same tabs with keys + ticket details
    det = ticket_details(raw, created)
    clients = {r.get('JIRA ID'): r.get('JIRA - Client') or '' for r in (details or [])}
    tickets = {k: [det.get(k, ['', ''])[0], clients.get(k, ''), det.get(k, ['', ''])[1], c] for k, c in created.items()}
    os.makedirs(LOCAL, exist_ok=True)
    with open(os.path.join(LOCAL, cfg['folder'] + '.json'), 'w', encoding='utf-8') as fh:
        json.dump({'tabData': tabs, 'tickets': tickets}, fh, ensure_ascii=False)
    print(f'  ticket lists for {len(tickets)} tickets → {LOCAL} (local only)')
    data['tabData'] = strip_keys(copy.deepcopy(tabs))
    data['gap'] = False
    json.dump(data, open(path, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(f'{cfg["folder"]}/data.json updated: {labels[0]}–{labels[-1]}, '
          f'Jira Core {sum(tabs[0]["total"])}, Profile {sum(tabs[1]["total"])}')


if __name__ == '__main__':
    a = sys.argv[1:]
    lab = json.load(open(a[a.index('--labels') + 1], encoding='utf-8')) if '--labels' in a else None
    det = json.load(open(a[a.index('--details') + 1], encoding='utf-8')) if '--details' in a else None
    if len(a) < 2 or a[0] not in KINDS:
        sys.exit(__doc__)
    main(a[0], a[1], lab, det)
