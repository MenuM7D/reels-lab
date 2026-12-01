#!/usr/bin/env python3
"""Rules index: every rule-looking line of the project's md files gets one row in docs/RULES_INDEX.json.

  python3 tools/rules_index.py --seed      first-time seed from the md files (refuses to overwrite an existing index)
  python3 tools/rules_index.py --render    write docs/RULES_INDEX.md from the JSON (generated, never edited by hand)
  python3 tools/rules_index.py --scan      print the units the scanner sees (shared with rules_index_check.py)

Unit = one non-blank, non-heading line of the md files named by GLOBS (root *.md, docs/, plan/, ideas/, README files of data folders),
plus asset units (SFX kinds from engine/synth.py KINDS). A unit is identified by file + sha1[:10] of its normalised text.
Coverage kinds: gate (a preflight gate id), quiz (a RULES_QUIZ id), review (a human must look, measurable=false),
triage (seeded, not yet assigned: candidates listed, an owner/agent must pick gate|quiz|review).
"""
import hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / 'docs' / 'RULES_INDEX.json'
MD_OUT = ROOT / 'docs' / 'RULES_INDEX.md'
# lines that look like a rule: modal/limit words, numbers with units, comparison signs, owner/decision markers
MARK = re.compile(r"\b(must|never|always|only|mandatory|required|forbidden|do not|don't|not allowed|no |max|min|at least|at most|every|each|default|rule|owner|decision|stays?|keep|nothing|ban|bans|banned|free|fixed|exactly|instead|rather than)\b|<=|>=|≤|≥|\d+(\.\d+)?\s?(fps|mbps|kbps|hz|khz|db|lufs|px|ms|s\b|sec|mb|kb|%|x\d)|\by\s?[<>=]|\bk\s?=", re.I)
# Arabic (Egyptian) rule markers: must, never, only, no/none, always, mandatory, rule, decision, fixed, max, each/every, before/after
AR = re.compile(r"لازم|ممنوع|مفيش|ما\s?تـ?|متـ|دايم|إلزام|اجباري|إجباري|قاعدة|قرار|ثابت|أقصى|حد أقصى|أقل|على الأقل|كل |بس\b|مش |يجب|ينفع|اسأل|موافقة|إذن|قبل |بعد |الحد|فقط|دائم|\d+\s?(ثانية|ثواني|دقيقة|دقايق|ميجا|ساعة|وسم|حرف|%|Mbps|fps)")
LISTY = re.compile(r"^\s*([-*+]|\d+[.)]|\|)\s?")  # a list item / numbered step / table row is a structured statement: treated as rule-looking


def norm(s): return re.sub(r'\s+', ' ', s.strip())
def h(s): return hashlib.sha1(norm(s).encode('utf-8')).hexdigest()[:10]
def rid(file, hash_): return 'R-' + hashlib.sha1((file + '|' + hash_).encode()).hexdigest()[:10]  # unique across files


# Same tool for every project (m7d-character, reels-lab): which md files carry rules. Data files (queue/, published/<slug>.md,
# trends/, scripts/00x, projects/) are not rules and are not scanned. Add a glob here to bring a new folder under the index.
GLOBS = ['*.md', 'docs/*.md', 'plan/*.md', 'ideas/*.md', 'published/README.md', 'queue/README.md', 'scripts/README.md']
SKIP = {'RULES_INDEX.md'}


def md_files():
    seen, out = set(), []
    for g in GLOBS:
        for p in sorted(ROOT.glob(g)):
            if p.name not in SKIP and p not in seen: seen.add(p); out.append(p)
    return out


def scan():
    """-> list of units {file, line, heading, text, hash, rule(bool), kind}"""
    out = []
    for f in md_files():
        rel = str(f.relative_to(ROOT)); heading = ''; fence = False
        for i, line in enumerate(f.read_text(encoding='utf-8').splitlines(), 1):
            s = line.strip()
            if s.startswith('```'): fence = not fence; continue
            if not s or re.fullmatch(r'[|\-\s:]+', s): continue
            if not fence and s.startswith('#'): heading = s.lstrip('# ').strip(); continue
            out.append(dict(file=rel, line=i, heading=heading, text=norm(line), hash=h(line), rule=bool(MARK.search(line) or AR.search(line) or LISTY.match(line)) or fence, kind='md'))
    syn = ROOT / 'engine' / 'synth.py'
    if syn.exists():
        m = re.search(r'^KINDS\s*=\s*\{(.*?)\}', syn.read_text(encoding='utf-8'), re.M)
        for k in re.findall(r'"([^"]+)"\s*:', m.group(1) if m else ''):
            out.append(dict(file='engine/synth.py', line=0, heading='KINDS', text='sfx kind ' + k, hash=h('sfx kind ' + k), rule=True, kind='asset'))
    return out


def gate_sources():
    """gate id -> source string, read from tools/preflight.py (text parse, nothing imported)."""
    p = ROOT / 'tools' / 'preflight.py'
    if not p.exists(): return {}
    t = p.read_text(encoding='utf-8')
    return {m.group(1): m.group(2) for m in re.finditer(r"@gate\('([^']+)',\s*\d+,\s*'(?:[^'\\]|\\.)*',\s*'((?:[^'\\]|\\.)*)'", t)}


def line_refs(src, fname):
    """line numbers a gate source cites for fname, e.g. 'docs/SCRIPT_RULES.md:5-14,31'."""
    nums = set()
    for m in re.finditer(re.escape(fname) + r':([\d,\-]+)', src):
        for part in m.group(1).split(','):
            a = part.split('-')
            try: nums.update(range(int(a[0]), int(a[-1]) + 1))
            except ValueError: pass
    return nums


def quiz_entries():
    p = ROOT / 'docs' / 'RULES_QUIZ.json'
    return json.loads(p.read_text(encoding='utf-8'))['questions'] if p.exists() else []


def seed():
    if INDEX.exists(): sys.exit('docs/RULES_INDEX.json exists: refusing to overwrite (edit rows by hand, then --render)')
    gs, qs = gate_sources(), quiz_entries(); rows = []; prose = []; seen = set()
    for u in scan():
        if (u['file'], u['hash']) in seen: continue  # identical line repeated in one file shares one row
        seen.add((u['file'], u['hash']))
        if not u['rule']:
            prose.append({'file': u['file'], 'hash': u['hash'], 'text': u['text'][:70], 'reason': 'seed: no rule marker on the line'}); continue
        cov = None; cands = []
        for q in qs:
            qt = norm(q.get('quote', ''))
            if q['src'] == u['file'] and qt and (u['text'][:40] in qt or qt[:40] in u['text']): cov = {'kind': 'quiz', 'id': q['id'], 'basis': 'quiz quote matches this line'}; break
        if not cov:
            for gid, src in gs.items():
                if u['file'] in src:
                    refs = line_refs(src, u['file'])
                    if u['line'] in refs: cov = {'kind': 'gate', 'id': gid, 'basis': 'gate source cites this line number'}; break
                    cands.append(gid)
        if not cov: cov = {'kind': 'triage', 'candidates': cands[:6], 'basis': 'seeded, not assigned'}
        rows.append({'id': rid(u['file'], u['hash']), 'kind': 'asset' if u['kind'] == 'asset' else 'rule', 'file': u['file'], 'heading': u['heading'][:60], 'anchor': u['text'][:90], 'hash': u['hash'], 'coverage': cov, 'measurable': None})
    INDEX.write_text(json.dumps({'version': 1, 'seeded_from': 'md files + engine/synth.py KINDS', 'rows': rows, 'prose_allow': prose}, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    from collections import Counter
    print('rows', len(rows), dict(Counter(r['coverage']['kind'] for r in rows)), '| prose_allow', len(prose))


def render():
    d = json.loads(INDEX.read_text(encoding='utf-8')); L = ['# Rules index (GENERATED from docs/RULES_INDEX.json by tools/rules_index.py --render; do not edit)\n']
    from collections import Counter
    c = Counter(r['coverage']['kind'] for r in d['rows'])
    L.append(f"{len(d['rows'])} rows: " + ', '.join(f'{k} {v}' for k, v in sorted(c.items())) + f"; prose_allow {len(d['prose_allow'])}\n")
    cur = None
    for r in d['rows']:
        if r['file'] != cur: cur = r['file']; L.append(f'\n## {cur}\n\n| id | heading | rule (anchor) | coverage |\n|---|---|---|---|')
        cv = r['coverage']; cs = cv['kind'] + (':' + cv['id'] if cv.get('id') else ' (' + ', '.join(cv.get('candidates', [])) + ')' if cv['kind'] == 'triage' else '')
        L.append(f"| {r['id']} | {r['heading'].replace('|', '/')} | {r['anchor'].replace('|', '/')} | {cs} |")
    MD_OUT.write_text('\n'.join(L) + '\n', encoding='utf-8'); print('rendered', MD_OUT.name, len(d['rows']), 'rows')


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--seed' in a: seed()
    elif '--render' in a: render()
    elif '--scan' in a:
        us = scan(); print(len(us), 'units,', sum(u['rule'] for u in us), 'rule-looking')
    else: print(__doc__)
