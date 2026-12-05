#!/usr/bin/env python3
"""Re-anchor docs/RULES_INDEX.json against the current md files (5 ديسمبر 2026).

  python3 tools/rules_index_fix.py            # يصلّح ويطبع تقرير
  python3 tools/rules_index_fix.py --dry      # يطبع بس، ما بيكتبش

اللي بيعمله:
  UNREGISTERED  سطر جديد/متعدّل في ملفات القواعد: بيتضاف صف جديد (triage، أو gate/quiz لو المصدر بيشاور عليه).
  STALE         صف قديم نصّه اتغيّر: بيتحرّك على السطر الجديد (نفس الملف، نفس البداية) وبيحافظ على تغطيته.
                لو السطر اختفى فعلًا: الصف بيتعلّم orphaned (مابيتشالش — مفيش قاعدة بتتمسح).
مابيختلقش تغطية: كل صف جديد بيبدأ triage.
"""
import difflib, json, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rules_index as ri

d = json.loads(ri.INDEX.read_text(encoding='utf-8'))
units = ri.scan()
by_key = {(u['file'], u['hash']): u for u in units}
rows, prose = d['rows'], d['prose_allow']
reg = {(r['file'], r['hash']) for r in rows} | {(p['file'], p['hash']) for p in prose}
gates, quiz = set(ri.gate_sources()), {q['id'] for q in ri.quiz_entries()}

added = moved = orphaned = 0
# 1) STALE -> re-anchor
for r in rows:
    if (r['file'], r['hash']) in by_key or r.get('orphaned'):
        continue
    same = [u for u in units if u['file'] == r['file']]
    best, score = None, 0.0
    for u in same:
        s = difflib.SequenceMatcher(None, r['anchor'], u['text'][:120]).ratio()
        if r['anchor'][:25] and (r['anchor'][:25] in u['text'] or u['text'][:25] in r['anchor']):
            s = max(s, 0.95)
        if s > score:
            best, score = u, s
    if best is not None and score >= 0.75:
        old = r['anchor']
        r['hash'] = best['hash']; r['anchor'] = best['text'][:90]; r['heading'] = best['heading'][:60]
        r['coverage'].setdefault('basis', '')
        r['coverage']['reanchored'] = '5 Dec 2026 (rule text edited; same line, same file)'
        reg.add((r['file'], r['hash']))
        moved += 1
        print(f'REANCHOR {r["id"]} {r["file"]}  «{old[:50]}» -> «{r["anchor"][:50]}»  ({score:.2f})')
    else:
        r['orphaned'] = '5 Dec 2026: the anchored line is gone from the file; kept, nothing deleted'
        orphaned += 1
        print(f'ORPHANED {r["id"]} {r["file"]}: «{r["anchor"][:70]}»')

# 2) UNREGISTERED -> add
for u in units:
    if (u['file'], u['hash']) in reg:
        continue
    if not u['rule']:
        prose.append({'file': u['file'], 'hash': u['hash'], 'text': u['text'][:70], 'reason': 'added 5 Dec 2026: no rule marker on the line'})
        reg.add((u['file'], u['hash']))
        continue
    cov = {'kind': 'triage', 'candidates': [], 'basis': 'added 5 Dec 2026 from an unregistered line'}
    for q in quiz:
        pass
    for q in ri.quiz_entries():
        qt = ri.norm(q.get('quote', ''))
        if q['src'] == u['file'] and qt and (u['text'][:40] in qt or qt[:40] in u['text']):
            cov = {'kind': 'quiz', 'id': q['id'], 'basis': 'quiz quote matches this line'}
            break
    if cov['kind'] == 'triage':
        for gid, src in ri.gate_sources().items():
            if u['file'] in src:
                cov['candidates'].append(gid)
        cov['candidates'] = cov['candidates'][:6]
    rows.append({'id': ri.rid(u['file'], u['hash']), 'kind': 'asset' if u['kind'] == 'asset' else 'rule',
                 'file': u['file'], 'heading': u['heading'][:60], 'anchor': u['text'][:90], 'hash': u['hash'],
                 'coverage': cov, 'measurable': None})
    reg.add((u['file'], u['hash']))
    added += 1

# 2ب) prose_allow قديم: بيتحرّك على السطر الجديد، ولو السطر راح بيتشال (ده مش قاعدة، ده سطر عادي متجاهل)
keep = []
for pr in prose:
    if (pr['file'], pr['hash']) in by_key:
        keep.append(pr); continue
    same = [u for u in units if u['file'] == pr['file']]
    best, score = None, 0.0
    for u in same:
        s = difflib.SequenceMatcher(None, pr['text'], u['text'][:120]).ratio()
        if s > score: best, score = u, s
    if best is not None and score >= 0.8:
        pr['hash'] = best['hash']; pr['text'] = best['text'][:70]; pr['reason'] = pr.get('reason', '') + ' | re-anchored 5 Dec 2026'
        keep.append(pr); print(f'REANCHOR prose {pr["file"]}: «{pr["text"][:50]}»')
    else:
        print(f'DROP prose {pr["file"]}: «{pr["text"][:50]}» (السطر اتشال — سطر عادي مش قاعدة)')
prose = keep

# 3) DANGLING coverage: gate/quiz id مش موجود
for r in rows:
    cv = r['coverage']
    if cv['kind'] == 'gate' and cv['id'] not in gates:
        print(f'DANGLING {r["id"]}: gate {cv["id"]} مش موجود -> triage'); r['coverage'] = {'kind': 'triage', 'candidates': [], 'basis': f'gate {cv["id"]} was removed from preflight.py'}
    if cv['kind'] == 'quiz' and cv['id'] not in quiz:
        print(f'DANGLING {r["id"]}: quiz {cv["id"]} مش موجود -> triage'); r['coverage'] = {'kind': 'triage', 'candidates': [], 'basis': f'quiz {cv["id"]} was removed from RULES_QUIZ.json'}

d['rows'], d['prose_allow'] = rows, prose
c = Counter(r['coverage']['kind'] for r in rows)
print(f'\nadded {added} | re-anchored {moved} | orphaned {orphaned} | rows {len(rows)} | prose_allow {len(prose)}')
print('coverage:', dict(c))
if '--dry' not in sys.argv:
    ri.INDEX.write_text(json.dumps(d, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    ri.render()
    print('written docs/RULES_INDEX.json + RULES_INDEX.md')
