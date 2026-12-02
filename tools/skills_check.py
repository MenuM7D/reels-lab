#!/usr/bin/env python3
"""Relevance-based skills wiring for reels-lab (owner rule Dec 2 18:54): the right skills per unit, with evidence of real effect.

  python3 tools/skills_check.py fit   <unit.md>   # derive which skills fit THIS unit and why -> out/skills_fit_<slug>.json
  python3 tools/skills_check.py check <unit.md>   # gate: fit file + out/skills_applied_<slug>.json concrete-effect evidence

Fit is derived from the unit type (package / brief / scan / stats), not a fixed checklist. For every fit skill the
agent records in out/skills_applied_<slug>.json:
  {"<skill>": {"used_for": "what the skill offers that you used", "effect": "the concrete change, with a score/date/number/path"}}
"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SCORE = re.compile(r'\d+\s*/\s*10')

def unit_type(path, text):
    p = Path(path); parts = p.parts
    if p.name == 'video-stats.md': return 'stats'
    if parts and parts[0] == 'trends': return 'scan'
    if parts and parts[0] in ('queue', 'published'): return 'package'
    if '## 1. الموضوع والمشاهد' in text or text.lstrip().startswith('# Brief:'): return 'brief'
    return 'unknown'

def compute_fit(utype):
    fit = []
    def add(skill, ok, why): fit.append({'skill': skill, 'fit': ok, 'why': why})
    pkg = utype == 'package'; brf = utype == 'brief'; scn = utype in ('scan', 'stats')
    add('ad-hook-analyzer', pkg or brf, ('the title/caption/hook of this package is scored and revised' if pkg else 'the brief hook idea is scored and revised') if (pkg or brf) else 'no hook work in a scan/stats unit')
    add('copywriting', pkg or brf, 'caption/CTA/title wording' if pkg else ('brief wording' if brf else 'no copy written in a scan/stats unit'))
    add('short-form-video-script', brf, 'the brief script structure follows the short-form skill' if brf else 'scripts are written in m7d-character, not here' if pkg else 'no script in a scan/stats unit')
    add('content-strategy', brf or scn, 'queue/lane placement and planning' if brf else 'scan findings feed the content plan' if scn else 'planning input happens at brief/scan stage')
    add('youtube-seo', pkg, 'title, description and keywords for the YouTube upload' if pkg else 'applies at package stage')
    add('youtube-shorts', pkg, 'Shorts packaging and settings' if pkg else 'applies at package stage')
    add('instagram-reels-publishing', pkg, 'Reels checklist and settings' if pkg else 'applies at package stage')
    add('find-skills', False, 'discovery tool, used only when a capability gap appears (owner approval to install)')
    return fit

def concrete(s):
    return bool(SCORE.search(s) or re.search(r'\d', s) or '/' in s or '#' in s)

def cmd_fit(u):
    p = Path(u); text = p.read_text(encoding='utf-8') if p.exists() else ''
    ut = unit_type(p, text)
    fit = compute_fit(ut)
    out = ROOT / 'out'; out.mkdir(exist_ok=True)
    (out / f'skills_fit_{p.stem}.json').write_text(json.dumps({'unit': str(p), 'unit_type': ut, 'generated_by': 'tools/skills_check.py fit', 'skills': fit}, ensure_ascii=False, indent=1))
    for f in fit: print(('FIT ' if f['fit'] else 'skip') + f" {f['skill']}: {f['why']}")
    print(f"written out/skills_fit_{p.stem}.json ({ut}): {sum(1 for f in fit if f['fit'])} fit")

def cmd_check(u):
    p = Path(u); text = p.read_text(encoding='utf-8') if p.exists() else ''
    ut = unit_type(p, text)
    errs = []
    cur = {f['skill']: f['fit'] for f in compute_fit(ut)}
    ff = ROOT / 'out' / f'skills_fit_{p.stem}.json'
    if not ff.exists(): errs.append(f'out/skills_fit_{p.stem}.json missing: run tools/skills_check.py fit first (relevance selection with reasons)')
    else:
        old = {f['skill']: f for f in json.loads(ff.read_text())['skills']}
        for k, v in cur.items():
            if k not in old: errs.append(f'skills_fit stale, no entry for {k}: re-run fit')
            elif old[k]['fit'] != v: errs.append(f'skills_fit stale for {k}: re-run fit')
    af = ROOT / 'out' / f'skills_applied_{p.stem}.json'
    applied = json.loads(af.read_text()) if af.exists() else {}
    needed = [k for k, v in cur.items() if v]
    if needed and not af.exists(): errs.append(f'out/skills_applied_{p.stem}.json missing: record used_for + concrete effect per fit skill')
    for k in needed:
        e = applied.get(k)
        if not e: errs.append(f'{k}: no evidence'); continue
        uf, ef = str(e.get('used_for', '')).strip(), str(e.get('effect', '')).strip()
        if len(uf.split()) < 3: errs.append(f'{k}: used_for too thin')
        if len(ef.split()) < 6: errs.append(f'{k}: effect too thin (describe the concrete change the skill caused)')
        elif not concrete(ef): errs.append(f'{k}: effect has no concrete artifact (a score like 7/10, a date/time, a number, or a path)')
    if cur.get('ad-hook-analyzer') and 'ad-hook-analyzer' in applied:
        if not SCORE.search(str(applied['ad-hook-analyzer'].get('effect', ''))): errs.append('ad-hook-analyzer cross-check: effect must carry the hook score (e.g. "5/10, revised, 8/10")')
    if cur.get('youtube-seo') and 'youtube-seo' in applied:
        if not re.search(r'(عنوان|title|وصف|description|كلم|keyword)', str(applied['youtube-seo'].get('effect', '')), re.I): errs.append('youtube-seo cross-check: effect must reference the actual title/description/keywords work')
    if errs:
        print('\n'.join('ERROR: ' + e for e in errs)); sys.exit(1)
    print(f'skills applied ok ({ut}): ' + ', '.join(needed))

if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('fit', 'check'):
        print(__doc__); sys.exit(2)
    cmd_fit(sys.argv[2]) if sys.argv[1] == 'fit' else cmd_check(sys.argv[2])
