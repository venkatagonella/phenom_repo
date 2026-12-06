#!/usr/bin/env python3
"""Rebuild slides/19-product-feedback/data.json from saved Jira CUSP pages.

    python3 feedback_refresh.py <raw-dir> [--asof YYYY-MM-DD] [--labels <labels.json>] [--details <rows.json>]

--labels: triaged feedback tickets [{"key","pod","month","l1","l2","product"}] from the analysis sheet → themes table by quarter.
--details: optional rows from the analysis sheet ([{"JIRA ID","Summary","JIRA - Client"}]) for tickets whose saved page has no
    summary / client (add "summary", "customfield_11213" to the JQL fields and this is not needed).

<raw-dir> (personal vault, not this repo) holds the Atlassian MCP searchJiraIssuesUsingJql pages (p1.json, p2.json, …) for
    project = CUSP AND issuetype = "Product Feedback"
    AND "Product Experience : Product" = "Recruiter Experience (RX)"
    AND "Product Experience : Product" in ("CRM - Core", "CRM - Profile")
    AND created >= <first day of the 12-month window> AND created < <first day of the current month> ORDER BY created ASC
fields: created, status, customfield_15211. Run it on the --asof day: "still open" is the status on that day.

Per week (last 6 complete ISO weeks) and month (last 12 complete months):
  created     tickets created in the period
  still open  of those, how many are not in a Done-category status today (Done, Duplicate, Reviewed - Not in Roadmap,
              Potential Future Enhancement, Invalid Product Feedback are closed; To Do, IN Triage, Clarifications Required,
              PM Final Review, Prioritise to Backlog and Post to Community are open)
Only counts go into the committed data.json. The ticket keys behind every number, and each ticket's summary, customer,
status and created date, go to the local overlay <LOCAL>/19-product-feedback.json (personal vault, merged by build.py), so on
this laptop every number opens the list of its tickets with links to Jira.
"""
import copy, glob, json, os, sys
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
# CUSP statuses grouped for the "current status" table (skills/product-feedback.md describes each status)
STATUS_GROUPS = [
    ('Not answered yet', {'To Do', 'IN Triage', 'In Triage', 'PM Final Review'}),
    ('Waiting for customer', {'Clarifications Required'}),
    ('On roadmap', {'Prioritise to Backlog', 'Prioritize to Backlog', 'In Progress'}),
    ('Delivered', {'Done'}),
    ('Future consideration', {'Potential Future Enhancement'}),
    ('Community vote', {'Post to Community'}),
    ('Declined', {'Reviewed - Not in Roadmap', 'Reviewed – Not in Roadmap'}),
    ('Invalid or duplicate', {'Invalid Product Feedback', 'Duplicate'}),
]
PATH = os.path.join(HERE, 'slides', '19-product-feedback', 'data.json')
LOCAL = os.environ.get('RX_MBR_LOCAL', os.path.join(HERE, '..', '..', '..', '02_personal-os', 'outputs', 'mbr-rx', 'local'))


def main(raw, asof, triaged=None, details=None):
    issues = {}
    for p in sorted(glob.glob(os.path.join(raw, 'p*.json'))):
        for n in json.load(open(p, encoding='utf-8'))['issues']['nodes']:
            issues[n['key']] = {**n['fields'], '_key': n['key']}
    # windows
    first_this_month = asof.replace(day=1)
    months = []
    d = first_this_month
    for _ in range(12):
        d = (d - timedelta(days=1)).replace(day=1)
        months.insert(0, d)
    week_start = asof - timedelta(days=asof.weekday()) - timedelta(weeks=6)   # Monday, 6 complete weeks back
    weeks = [week_start + timedelta(weeks=i) for i in range(6)]
    mkey = [m.strftime('%Y-%m') for m in months]

    pods = {}
    for pod in ('Core', 'Profile'):
        rows = [f for f in issues.values() if ((f.get('customfield_15211') or {}).get('child') or {}).get('value') == f'CRM - {pod}']
        def count(sel):
            created = [0] * len(sel['keys'])
            still = [0] * len(sel['keys'])
            kc, ks = [[] for _ in sel['keys']], [[] for _ in sel['keys']]
            for f in rows:
                i = sel['index'](date.fromisoformat(f['created'][:10]))
                if i is None:
                    continue
                created[i] += 1
                kc[i].append(f['_key'])
                if ((f.get('status') or {}).get('statusCategory') or {}).get('key') != 'done':
                    still[i] += 1
                    ks[i].append(f['_key'])
            return created, still, kc, ks
        wk = count({'keys': weeks, 'index': lambda d: next((i for i, w in enumerate(weeks) if w <= d < w + timedelta(days=7)), None)})
        mo = count({'keys': mkey, 'index': lambda d: mkey.index(d.strftime('%Y-%m')) if d.strftime('%Y-%m') in mkey else None})
        pct = lambda c, s: [round(100 * b / a, 1) if a else None for a, b in zip(c, s)]
        # current status of the tickets created in each period, grouped
        def by_status(sel_keys, index):
            out = {g: [0] * len(sel_keys) for g, _ in STATUS_GROUPS}
            keys = {g: [[] for _ in sel_keys] for g, _ in STATUS_GROUPS}
            for f in rows:
                i = index(date.fromisoformat(f['created'][:10]))
                if i is None:
                    continue
                name = (f.get('status') or {}).get('name', '')
                g = next((g for g, names in STATUS_GROUPS if name in names), 'Other')
                out.setdefault(g, [0] * len(sel_keys))[i] += 1
                keys.setdefault(g, [[] for _ in sel_keys])[i].append(f['_key'])
            return out, keys
        wi = lambda d: next((i for i, w in enumerate(weeks) if w <= d < w + timedelta(days=7)), None)
        mi = lambda d: mkey.index(d.strftime('%Y-%m')) if d.strftime('%Y-%m') in mkey else None
        (sw, swk), (sm, smk) = by_status(weeks, wi), by_status(mkey, mi)
        status_rows = [{'label': g, 'highlight': False, 'weeks': sw[g], 'months': sm[g], 'keysWeeks': swk[g], 'keysMonths': smk[g]}
                       for g in sw if any(sw[g]) or any(sm[g])]
        themes = None
        if triaged:
            # feature-area themes (category / sub-category from the triage agent), 12 months in 4 quarters
            qcols = [f"{months[i].strftime('%b')}–{months[i + 2].strftime('%b')}" for i in range(0, 12, 3)]
            qi = lambda m: mkey.index(m) // 3 if m in mkey else None
            l1, l2, k1, k2 = {}, {}, {}, {}
            total, ktot = [0] * 4, [[] for _ in range(4)]
            for x in triaged:
                if x['pod'] != f'CRM - {pod}' or qi(x['month']) is None:
                    continue
                i = qi(x['month'])
                a = x['l1'] or 'No category'
                b = x['l2'] or '(no sub-category)'
                if x.get('product') and x['product'] != f'CRM - {pod}':
                    b += f" ({x['product']})"
                total[i] += 1
                ktot[i].append(x['key'])
                l1.setdefault(a, [0] * 4)[i] += 1
                l2.setdefault(a, {}).setdefault(b, [0] * 4)[i] += 1
                k1.setdefault(a, [[] for _ in range(4)])[i].append(x['key'])
                k2.setdefault(a, {}).setdefault(b, [[] for _ in range(4)])[i].append(x['key'])
            themes = {'title': 'Feedback by feature area', 'cols': qcols, 'total': total, 'totalKeys': ktot,
                      'rows': [{'label': a, 'data': d, 'keys': k1[a],
                                'children': [{'label': b, 'data': v, 'keys': k2[a][b]} for b, v in l2[a].items()]} for a, d in l1.items()]}
        pods[pod] = {
            **({'categoryTables': [themes]} if themes else {}),
            'cy': {'weeks': wk[0], 'months': mo[0]},
            'py': {'weeks': wk[1], 'months': mo[1]},
            'wmTables': [{'title': 'Feedback tickets', 'note': '', 'rows': [
                {'label': 'Tickets created', 'highlight': True, 'weeks': wk[0], 'months': mo[0], 'keysWeeks': wk[2], 'keysMonths': mo[2]},
                {'label': 'Still open today', 'highlight': False, 'weeks': wk[1], 'months': mo[1], 'keysWeeks': wk[3], 'keysMonths': mo[3]},
                {'label': '% still open today', 'highlight': False, 'fmt': '%', 'weeks': pct(*wk[:2]), 'months': pct(*mo[:2])},
            ]}, {'title': 'Current status of the tickets created', 'note': '', 'rows':
                [{'label': 'Tickets created', 'highlight': True, 'weeks': wk[0], 'months': mo[0], 'keysWeeks': wk[2], 'keysMonths': mo[2]}]
                + status_rows}],
        }
    # committed data.json: counts only (no keys); local overlay: the same pods with keys + the ticket details
    def strip(o):
        if isinstance(o, dict):
            return {k: strip(v) for k, v in o.items() if k not in ('keys', 'totalKeys', 'keysWeeks', 'keysMonths')}
        return [strip(v) for v in o] if isinstance(o, list) else o
    local_pods = copy.deepcopy(pods)
    pods = strip(pods)
    det = {r.get('JIRA ID'): r for r in (details or [])}
    tickets = {}
    for k, f in issues.items():
        d = det.get(k, {})
        tickets[k] = [f.get('summary') or d.get('Summary') or '',
                      ((f.get('customfield_11213') or {}).get('value') if isinstance(f.get('customfield_11213'), dict) else None)
                      or d.get('JIRA - Client') or '',
                      (f.get('status') or {}).get('name', ''), f['created'][:10]]
    os.makedirs(LOCAL, exist_ok=True)
    with open(os.path.join(LOCAL, '19-product-feedback.json'), 'w', encoding='utf-8') as fh:
        json.dump({'pods': local_pods, 'tickets': tickets}, fh, ensure_ascii=False)
    no_summary = sum(1 for t in tickets.values() if not t[0])
    print(f'Ticket lists for {len(tickets)} tickets → {LOCAL} (local only)' + (f'; {no_summary} without a summary' if no_summary else ''))
    data = json.load(open(PATH, encoding='utf-8'))
    data.update({
        'chartType': 'weeks-months', 'chartUnit': '', 'metricLabel': 'Feedback tickets created',
        'weekLabels': [f"W{w.isocalendar()[1]}" for w in weeks], 'monthLabels': [m.strftime('%b') for m in months],
        'lineLabels': ['Created', 'Still open today'], 'pods': pods, 'isNew': True, 'gap': False,
    })
    for k in ('cyLabel', 'pyLabel'):
        data.pop(k, None)
    json.dump(data, open(PATH, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    tot = {p: (sum(v['cy']['months']), sum(v['py']['months'])) for p, v in pods.items()}
    print(f'19-product-feedback/data.json updated as of {asof}: (created, still open) last 12 months {tot}')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    asof = date.fromisoformat(a[a.index('--asof') + 1]) if '--asof' in a else date.today()
    lab = json.load(open(a[a.index('--labels') + 1], encoding='utf-8')) if '--labels' in a else None
    det = json.load(open(a[a.index('--details') + 1], encoding='utf-8')) if '--details' in a else None
    main(a[0], asof, lab, det)
