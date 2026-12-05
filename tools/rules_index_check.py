#!/usr/bin/env python3
"""Coverage check for docs/RULES_INDEX.json. REPORT MODE: prints findings, exits 0 (no gate yet).
  python3 tools/rules_index_check.py [--strict]     --strict exits 1 on any finding (for the later gate)
Findings:
  UNREGISTERED  a unit in the md files / assets with no row and not in prose_allow (new or edited line)
  STALE         a row whose file+hash no longer matches any unit (rule edited or removed: re-anchor or delete the row)
  DANGLING      a row naming a gate id or quiz id that does not exist
  TRIAGE        a row still without gate|quiz|review coverage (informational count, the backlog)
"""
import json, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rules_index as ri


def findings():
    d = json.loads(ri.INDEX.read_text(encoding='utf-8')); units = ri.scan()
    have = {(u['file'], u['hash']) for u in units}
    reg = {(r['file'], r['hash']) for r in d['rows']} | {(p['file'], p['hash']) for p in d['prose_allow']}
    gates, quiz = set(ri.gate_sources()), {q['id'] for q in ri.quiz_entries()}
    F = []
    for u in units:
        if (u['file'], u['hash']) not in reg:
            F.append(('UNREGISTERED', f"{u['file']}:{u['line']} [{u['heading']}] {u['text'][:110]}  -> add a row {{id:{ri.rid(u['file'], u['hash'])}, file, hash:{u['hash']}, coverage: gate|quiz|review}}"))
    for r in d['rows']:
        if r.get('orphaned'):
            continue   # صف موسوم: السطر اللي كان بيشاور عليه اتشال — الصف محفوظ (مفيش قاعدة بتتمسح)، ومش STALE
        if (r['file'], r['hash']) not in have: F.append(('STALE', f"{r['id']} {r['file']}: {r['anchor'][:90]}"))
        cv = r['coverage']
        if cv['kind'] == 'gate' and cv['id'] not in gates: F.append(('DANGLING', f"{r['id']} gate {cv['id']} not in tools/preflight.py"))
        if cv['kind'] == 'quiz' and cv['id'] not in quiz: F.append(('DANGLING', f"{r['id']} quiz {cv['id']} not in docs/RULES_QUIZ.json"))
    for p in d['prose_allow']:
        if (p['file'], p['hash']) not in have: F.append(('STALE', f"prose_allow {p['file']}: {p['text']}"))
    return F


def check():
    d = json.loads(ri.INDEX.read_text(encoding='utf-8')); units = ri.scan(); F = findings()
    cov = Counter(r['coverage']['kind'] for r in d['rows'])
    n_un = sum(1 for k, _ in F if k == 'UNREGISTERED'); n_st = sum(1 for k, _ in F if k == 'STALE'); n_dg = sum(1 for k, _ in F if k == 'DANGLING')
    for k, m in F[:60]: print(f'{k:13} {m}')
    if len(F) > 60: print(f'... {len(F) - 60} more')
    print(f"\nunits scanned {len(units)} ({sum(u['rule'] for u in units)} rule-looking) | rows {len(d['rows'])} | prose_allow {len(d['prose_allow'])}")
    print(f"coverage: " + ', '.join(f'{k} {v}' for k, v in sorted(cov.items())))
    n_or = sum(1 for r in d['rows'] if r.get('orphaned'))
    print(f"UNREGISTERED {n_un} | STALE {n_st} | DANGLING {n_dg} | ORPHANED {n_or} | TRIAGE backlog {cov.get('triage', 0)}")
    print('REPORT MODE: exit 0' if '--strict' not in sys.argv else ('STRICT: ' + ('FAIL' if F else 'ok')))
    return 1 if (F and '--strict' in sys.argv) else 0


if __name__ == '__main__': sys.exit(check())
