#!/usr/bin/env python3
"""Rebuild data.json for the Quality & Support slides from saved Jira pages + ServiceNow monthly results.

    python3 support_refresh.py defects <raw-dir>    # slides/17-defects
    python3 support_refresh.py sr <raw-dir>         # slides/18-service-requests

<raw-dir> (keep it in your personal vault, not in this repo) holds:
  core_p*.json, profile_p*.json   Jira search pages (Atlassian MCP searchJiraIssuesUsingJql, JQL in the slide's
                                  query.sql, fields: created, customfield_18695). Pages over the size limit are saved
                                  to a file by Claude Code; copy them in as-is.
  servicenow_monthly.json         {"months": [12 x YYYY-MM], "Core": {"sn", "sup", "impl", ["requestTypes"]}, "Profile": {...}}
                                  from section 1 (and 3 for SR) of the slide's query.sql.
Only counts are written to data.json: no ticket keys, no customer names.
"""
import glob, json, os, sys
from collections import defaultdict
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
NOT_CLASSIFIED = 'Not classified'
KINDS = {
    'defects': {'folder': '17-defects', 'sn': 'ServiceNow defects', 'jira': 'Jira defects',
                'jiraTitle': 'Jira defects by category', 'volume': 'Defect volume'},
    'sr': {'folder': '18-service-requests', 'sn': 'ServiceNow service requests', 'jira': 'Jira service requests',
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
    for f in issues.values():
        i = idx.get(f['created'][:7])
        if i is None:
            continue
        cf = f.get('customfield_18695') or {}
        a = (cf.get('value') or '').strip() or NOT_CLASSIFIED
        b = ((cf.get('child') or {}).get('value') or '').strip()
        total[i] += 1
        l1[a][i] += 1
        if b:
            l2[a][b][i] += 1
    order = sorted(l1, key=lambda k: (k == NOT_CLASSIFIED, -sum(l1[k])))
    rows = [{'label': a, 'data': l1[a],
             'children': [{'label': b, 'data': d} for b, d in sorted(l2[a].items(), key=lambda kv: -sum(kv[1]))]}
            for a in order]
    return total, rows


def main(kind, raw):
    cfg = KINDS[kind]
    sn = json.load(open(os.path.join(raw, 'servicenow_monthly.json'), encoding='utf-8'))
    months = sn['months']
    labels = [date(int(m[:4]), int(m[5:]), 1).strftime('%b') for m in months]
    path = os.path.join(HERE, 'slides', cfg['folder'], 'data.json')
    data = json.load(open(path, encoding='utf-8'))
    tabs = []
    for pod in ('Core', 'Profile'):
        s = sn[pod]
        total, rows = jira_counts(raw, pod.lower(), months)
        pct = lambda part: [round(100 * p / t) if t else None for p, t in zip(part, s['sn'])]
        tables = [{'title': cfg['jiraTitle'], 'total': total, 'rows': rows}]
        if cfg.get('snTypesTitle') and s.get('requestTypes'):
            tables.append({'title': cfg['snTypesTitle'], 'total': s['sn'], 'rows': s['requestTypes']})
        tabs.append({
            'monthLabels': labels,
            'lines': [{'label': cfg['sn'], 'data': s['sn']}, {'label': cfg['jira'], 'data': total}],
            'total': total,
            'rowsTitle': cfg['volume'],
            'rows': [
                {'label': cfg['sn'], 'data': s['sn'], 'hl': True},
                *([{'label': 'ServiceNow No-Cost MSR', 'data': s['msr']}] if 'msr' in s else []),
                {'label': cfg['jira'], 'data': total, 'hl': True},
                {'label': '% handled by product engineering', 'data': pct(s['sup']), 'fmt': '%'},
                {'label': 'Raised during implementation', 'data': s['impl']},
                {'label': '% raised during implementation', 'data': pct(s['impl']), 'fmt': '%'},
            ],
            'categoryTables': tables,
            'featureSample': True,
        })
    data['tabData'] = tabs
    data['gap'] = False
    json.dump(data, open(path, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(f'{cfg["folder"]}/data.json updated: {labels[0]}–{labels[-1]}, '
          f'Jira Core {sum(tabs[0]["total"])}, Profile {sum(tabs[1]["total"])}')


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in KINDS:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
