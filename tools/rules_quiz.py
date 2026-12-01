#!/usr/bin/env python3
"""Rules comprehension gate (three layers, both repos): python3 tools/rules_quiz.py [--check|--grade ANSWERS.json|--take]

Layer 1 RECALL: questions from docs/RULES_QUIZ.json answered WITHOUT opening the rule files at that moment,
auto-graded against the bank. Any miss blocks work (exit 1) until the missed rule's file is re-read
(re-stamp with tools/preflight.py --stamp-read) and the quiz is retaken.
Layer 2 SCENARIO: situation questions including TRAP scenarios built from real past mistakes; the correct
answer is the behaviour the rules demand, not the plausible shortcut.
Layer 3 APPLICATION + MEASUREMENT: the preflight gates measure the real output (text overlap, motion, audio,
package completeness). The quiz never replaces them; it only gates that the agent can state and apply the rules.

RULE-SYNC: every bank entry carries the sha256[:12] of its source .md. --check recomputes them; a changed
source means a rule was added/edited without updating the quiz and FAILs (update the bank entry, then re-take).
Honesty: this proves the agent could state the rules at a moment, and that stale banks block work. It CANNOT
prove understanding, future compliance, or that a rule nobody added to the bank exists. The output gates remain
the real measurement. See docs/COMPREHENSION.md.

Usage:
  --take            print the questions (ids only, for the agent to answer in a json file)
  --grade A.json    grade answers {qid: answer-text}; writes out/rules_quiz_evidence.json; exit 1 on any miss
  --check           blocking check for preflight: evidence exists, passed, bank and sources unchanged since
"""
import json, sys, hashlib, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANK = ROOT / 'docs' / 'RULES_QUIZ.json'
EVID = ROOT / 'out'
EVID.mkdir(exist_ok=True)

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()[:12]

def load():
    bank = json.loads(BANK.read_text(encoding='utf-8'))
    return bank['questions']

def stale_sources(qs):
    bad = []
    for q in qs:
        src = ROOT / q['src']
        if not src.exists(): bad.append(f"{q['id']}: source {q['src']} missing")
        elif sha(src) != q['srchash']: bad.append(f"{q['id']}: {q['src']} changed since the quiz entry was written (rule edited without quiz update)")
    return bad

def grade(ans_path):
    qs = load(); ans = json.loads(Path(ans_path).read_text(encoding='utf-8'))
    misses = []
    for q in qs:
        a = (ans.get(q['id']) or '').lower()
        if not a: misses.append((q['id'], 'no answer')); continue
        if not all(k.lower() in a for k in q.get('all_of', [])): misses.append((q['id'], f"missing all of {q['all_of']}")); continue
        if q.get('any_of') and not any(k.lower() in a for k in q['any_of']): misses.append((q['id'], f"expected one of {q['any_of']}"))
    ev = {'when': time.strftime('%Y-%m-%d %H:%M:%S'), 'bank_sha': sha(BANK), 'total': len(qs),
          'misses': [m[0] for m in misses], 'pass': not misses,
          'note': 'attestation: answers were given without opening the rule files; a miss blocks until re-read + retake'}
    out = EVID / 'rules_quiz_evidence.json'; out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(ev, indent=1, ensure_ascii=False))
    for qid, why in misses: print('MISS', qid, '-', why)
    print('QUIZ', 'PASS' if not misses else f'FAIL ({len(misses)}/{len(qs)} misses) - re-read the missed rule files, re-stamp RULES-READ, retake')
    return 0 if not misses else 1

def check():
    qs = load()
    bad = stale_sources(qs)
    evf = EVID / 'rules_quiz_evidence.json'
    if not evf.exists(): bad.append('no quiz evidence (run --take, answer, --grade)')
    else:
        ev = json.loads(evf.read_text())
        if not ev.get('pass'): bad.append('last quiz attempt FAILED and was not retaken')
        if ev.get('bank_sha') != sha(BANK): bad.append('quiz bank changed since the passing attempt; retake')
    for b in bad: print('FAIL', b)
    print('COMPREHENSION', 'ok' if not bad else 'FAIL')
    return 1 if bad else 0

if __name__ == '__main__':
    if '--rehash' in sys.argv:
        bank = json.loads(BANK.read_text(encoding='utf-8'))
        for q in bank['questions']:
            src = ROOT / q['src']
            q['srchash'] = sha(src) if src.exists() else 'MISSING-FILE'
        BANK.write_text(json.dumps(bank, indent=1, ensure_ascii=False))
        print('rehashed', len(bank['questions']), 'entries'); sys.exit(0)
    if '--take' in sys.argv:
        for q in load(): print(f"{q['id']} [{q['layer']}] {q['q']}")
        sys.exit(0)
    if '--grade' in sys.argv: sys.exit(grade(sys.argv[sys.argv.index('--grade') + 1]))
    if '--check' in sys.argv: sys.exit(check())
    print(__doc__); sys.exit(2)
