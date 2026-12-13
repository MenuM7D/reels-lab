#!/usr/bin/env python3
"""Before any task: ONE command returns only the rules that matter for this task, and everything else is listed with its reason.

  python3 tools/rules_task.py --task T [--stage S] [--project P] [--list]          what applies (and what is excluded, with reasons)
  python3 tools/rules_task.py --task T [--stage S] [--project P] --confirm "..."   one-sentence declaration -> <out>/task_decl_<T>_<S>.json
  python3 tools/rules_task.py --task T [--stage S] [--project P] --verify          re-check a declaration against the current index (what the preflight gate runs)
  python3 tools/rules_task.py --declare-video projects/<p> [--final f.mp4]        per-video used / not-needed declaration, measured against the files
  python3 tools/rules_task.py --verify-video projects/<p> [--final f.mp4]         re-measure and compare
  python3 tools/rules_task.py --declare-unit queue/<slug>.md [--unit-stage post_publish]   (reels-lab) per-unit declaration, unit type measured
  python3 tools/rules_task.py --verify-unit queue/<slug>.md
  python3 tools/rules_task.py --owner-view                                         only real conflicts / unclear rules

Tasks: m7d-character = video (stages script voice build qa delivery), asset, docs.  reels-lab = brief, package, post_publish, scan, stats, docs.
Nothing is tagged by hand: tags are computed at run time from each row's own text and file (profile below).
Every row lands in exactly one bucket: CORE/ALWAYS-ON (shown, can never be excluded), RELEVANT (shown), NOT RELEVANT (grouped with a reason, full list written to a file on every run).
"""
import argparse, hashlib, json, re, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rules_index as ri

ROOT = ri.ROOT
KIND = 'm7d' if (ROOT / 'engine').exists() else 'reels'

if KIND == 'm7d':
    TASKS, STAGES, STAGED = ['video', 'asset', 'docs'], ['script', 'voice', 'build', 'qa', 'delivery'], True
    FILE_TAG = [
     (r'SCRIPT_RULES', 'video', 'script'), (r'VOICE', 'video', 'voice'), (r'SHOT_PLANNING|STYLE_LOG', 'video', 'build'),
     (r'CONFIG_REFERENCE|EXPORT|FPS|AUDIO_AND_MOTION|MOTION_NOTES|GAZE_NOTES|LIPSYNC_NOTES|HOWTO', 'video', 'build'),
     (r'QA_CHECKLIST', 'video', 'qa'), (r'DELIVERY', 'video', 'delivery'),
     (r'CHARACTER|OUTFITS', 'asset', 'asset'), (r'engine/synth', 'asset', 'asset'),
     (r'RULES_INVENTORY|COMPREHENSION|RUNBOOK|SETUP|TOOLS|SKILLS|TRENDS|LESSONS', 'docs', 'docs'), (r'AGENTS|OWNERSHIP|README', 'video', 'build'),
    ]
    LINE_STAGE = [
     ('voice', r'voice|atempo|rubberband|elevenlabs|haytham|narration|silence|full\.mp3|breath'), ('script', r'script|tashkeel|word-meaning|hook|brief'),
     ('delivery', r'deliver|\.docx|14 MB|20 MB|parts? of|sha256|split'), ('qa', r'qa_|qa gate|checklist|review every|frame sheet|zoomed|listen'),
     ('build', r'fps|safe area|y\s?>=|1660|caption|layout|safe|music|sfx|gesture|gaze|emote|pose|outfit|style|background|card|export|encode|bt709|mbps'),
    ]
    ALWAYS = re.compile(r"\bnever\b|nothing paid|free (tools|only|license)|\bsecrets?\b|credentials|no push|push(ed)? (to|only|after|without)|owner'?s? (approval|ok|go)|without the owner|honest|no visual defects|cost-conscious|never go silent|billing|quota|license", re.I)
    CORE = re.compile(r"owner|user decision|decided|his (rule|voice|decision)|mandatory|must|never|safe area|y\s?[<>]=|character|painted eyes|lip-?sync|\baudio\b|\bvoice\b|loudnorm|\bmusic\b|\bsfx\b|bt709|1080x1920|\bfps\b|mbps|outfit|pose", re.I)
    HIST = re.compile(r'superseded|older|once said|history|retired|replaced|old |was |draft|stay for the record|no longer', re.I)
    UNCLEAR = re.compile(r'\bTBD\b|open question|unclear|to be decided|pending (his|the owner)|not decided|maybe|undecided|\?\s*$', re.I)
    COND = [('has_voiceover', 'voice'), ('has_cards', None), ('character_on_screen', None), ('has_music', None)]
    COND_RE = {'has_cards': r'\bcards?\b|html element|logo', 'character_on_screen': r'gaze|gesture|emote|lip-?sync|pose|outfit|painted eyes|torso|hands?', 'has_music': r'\bmusic\b|\bsfx\b|loudnorm|under_db'}
else:
    # reels-lab: the task is the kind of unit (brief / package before publish / post_publish / scan / stats) or docs; no card conditions.
    # 'shared' = cross-cutting files (ownership, content rule, research that feeds every task): shown on every task, never excluded.
    TASKS, STAGES, STAGED = ['brief', 'package', 'post_publish', 'scan', 'stats', 'docs'], [], False
    FILE_TAG = [
     (r'RULES_INVENTORY|rules-inventory|COMPREHENSION|RUNBOOK|RULES_', 'docs', 'docs'),
     (r'export-and-post-publish', 'post_publish', 'post_publish'),
     (r'video-brief-template|content-strategy|idea-bank|ai-skills-mcp-lane', 'brief', 'brief'),
     (r'publishing-rule|publishing-quality|hashtag-method|video-queue-system|video-ratings|accounts-and-publishing|posting-times', 'package', 'package'),
     (r'trend-scan-method|trend-study', 'scan', 'scan'), (r'stats-tracking|video-stats', 'stats', 'stats'),
     (r'.', 'shared', 'shared'),   # OWNERSHIP, README, content-rule, ROUTINES, platform-algorithms, hooks-*, production-rules, scripts/published READMEs
    ]
    LINE_STAGE = [('post_publish', r'بعد النشر|post.?publish|منشور')]
    ALWAYS = re.compile(r"\bnever\b|\bmust\b|secrets?|credentials|ممنوع|مفيش|ما\s?تـ?نشر|بدون إذن|صاحب الحساب|موافقة|إذن|مجان|دفع|مفتاح|سر\b|كل ادعاء|مصدر", re.I)
    CORE = re.compile(r"owner|صاحب الحساب|قرار|لازم|ممنوع|مفيش|إلزام|إجباري|اجباري|قاعدة|\bmust\b|\bnever\b|1080|sha256|مصدر|موافقة|إذن|مجان|دفع|عربي|مصري|بالعربي", re.I)
    HIST = re.compile(r'superseded|history|retired|replaced|no longer|قديم|اتلغى|اتبدل|ملغي|سابقًا|سابقا', re.I)
    UNCLEAR = re.compile(r'\bTBD\b|open question|unclear|to be decided|not decided|undecided|لسه ما اتقررش|مش محسوم|لسه مفتوح', re.I)
    COND, COND_RE = [], {}
SUBJ = {'fps': r'(\d+)\s*fps', 'atempo': r'atempo[^.;]{0,40}?(1\.\d+)', 'bitrate': r'(\d+)\s*mbps', 'silence gap': r'gaps?[^.;]{0,40}?(0\.\d+)\s*s', 'safe top': r'y\s?>=\s?(\d+)', 'safe bottom': r'y\s?<=\s?(\d+)|below y\s?=\s?(\d+)'}
if KIND == 'reels': SUBJ = {'hashtags': r'(\d+)\s*(?:وسوم|hashtags)'}  # reels-lab: one subject only; the bitrate and clock-time patterns gave false positives
MIN_DECL = 20


def tag(u):
    t, f = u['text'], u['file']; task = stage = None
    for pat, tk, st in FILE_TAG:
        if re.search(pat, f): task, stage = tk, st; break
    task = task or ('video' if KIND == 'm7d' else 'shared'); stage = stage or ('build' if KIND == 'm7d' else 'shared')
    if KIND == 'm7d':
        if task == 'video' and not re.search(r'SCRIPT_RULES|VOICE|QA_CHECKLIST|DELIVERY', f):
            for st, pat in LINE_STAGE:
                if re.search(pat, t, re.I): stage = st; break
    elif task == 'package':
        for st, pat in LINE_STAGE:
            if re.search(pat, t, re.I): task = stage = st; break
    conds = [c for c, pat in COND_RE.items() if re.search(pat, t, re.I)]
    if KIND == 'm7d' and stage == 'voice' and task == 'video': conds.append('has_voiceover')
    return dict(task=task, stage=stage, always=bool(ALWAYS.search(t)), conds=sorted(set(conds)), hist=bool(HIST.search(t)))


def rows():
    d = json.loads(ri.INDEX.read_text(encoding='utf-8')); tx = {(u['file'], u['hash']): u for u in ri.scan()}
    return d, [(r, tx[(r['file'], r['hash'])], tag(tx[(r['file'], r['hash'])])) for r in d['rows'] if (r['file'], r['hash']) in tx]


def project_facts(proj):
    """-> (card, facts) ; facts measured from the video's own files."""
    p = ROOT / proj; card = json.loads((p / 'RUNBOOK.card.json').read_text()) if (p / 'RUNBOOK.card.json').exists() else {}
    cfg = json.loads((p / 'config.json').read_text()) if (p / 'config.json').exists() else {}
    scenes = cfg.get('scenes', [])
    facts = {'has_voiceover': bool(list((p / 'audio').glob('a*.wav'))) if (p / 'audio').exists() else False,
             'has_cards': any(e.get('type') == 'html' for s in scenes for e in s.get('elements', [])),
             'character_on_screen': any(s.get('char') for s in scenes), 'has_music': bool(cfg.get('music'))}
    return card, facts


def card_state(proj):
    """-> {cond: (declared bool|None, reason, contradiction|None)} from the video card, checked against files."""
    res = {}
    if not proj or KIND != 'm7d': return res
    card, facts = project_facts(proj); dec, rs = card.get('declares', {}), card.get('reasons', {})
    for c, _ in COND:
        d = dec.get(c); reason = (rs.get(c) or '').strip(); bad = None
        if d is False and facts[c]: bad = f'card says {c}=false but the files show it is true'
        if d is False and len(reason) < 12: bad = bad or 'declared false without a written reason'
        res[c] = (d, reason, bad)
    return res


def out_dir(project): return (ROOT / project / 'out') if project else (ROOT / 'out')
def decl_name(task, stage): return f"task_decl_{task}_{stage or 'all'}.json"
def index_sha(): return hashlib.sha256(ri.INDEX.read_bytes()).hexdigest()[:12]


def compute(task, stage, project):
    d, rs = rows(); cs = card_state(project)
    rel, always, notrel = [], [], {}
    for r, u, t in rs:
        core = bool(t['always'] or CORE.search(u['text']) or t['task'] == 'shared')
        if t['hist'] and not core: notrel.setdefault('history / superseded text with no rule left in it', []).append((r, u)); continue
        if core: always.append((r, u)); continue
        why = None
        if t['task'] != task:
            if not (KIND == 'm7d' and task == 'asset' and t['stage'] == 'build' and t['task'] == 'video' and 'pose' in u['text'].lower()):
                why = f"belongs to task '{t['task']}', this task is '{task}'"
        if not why and STAGED and task == 'video' and stage and t['stage'] != stage: why = f"belongs to stage '{t['stage']}', this stage is '{stage}'"
        if not why and t['stage'] == 'docs' and task != 'docs': why = 'docs/tooling rule, not part of the task'
        if not why and KIND == 'm7d' and task == 'video':
            for c in t['conds']:
                st = cs.get(c)
                if st and st[0] is False and not st[2]: why = f"declared {c}=false in the card ({st[1][:50]}) and the files agree"; break
        if why: notrel.setdefault(why, []).append((r, u))
        else: rel.append((r, u))
    sig = hashlib.sha256(json.dumps([r['id'] for r, _ in rel] + [r['id'] for r, _ in always]).encode()).hexdigest()[:12]
    return dict(n=len(rs), rel=rel, always=always, notrel=notrel, cs=cs, sig=sig)


def write_excluded(task, stage, project, C):
    ex = out_dir(project); ex.mkdir(parents=True, exist_ok=True); f = ex / f"task_excluded_{task}_{stage or 'all'}.txt"
    with f.open('w', encoding='utf-8') as fh:
        for why, v in sorted(C['notrel'].items(), key=lambda x: -len(x[1])):
            fh.write(f"## {why} ({len(v)})\n"); [fh.write(f"{r['id']} {r['file']}: {r['anchor']}\n") for r, _ in v]
    return f


def index_problems():
    """UNREGISTERED / STALE / DANGLING counts, same rule as rules_index_check.py."""
    import rules_index_check as chk
    F = chk.findings(); return [f'{k}: {m[:100]}' for k, m in F if k in ('UNREGISTERED', 'STALE', 'DANGLING')]


def verify(task, stage, project):
    """-> list of problems (empty = the declaration is present and matches the current index and rules)."""
    P = []; f = out_dir(project) / decl_name(task, stage)
    if not f.exists(): return [f"no declaration {f.relative_to(ROOT)} (run rules_task.py --task {task}{' --stage ' + stage if stage else ''}{' --project ' + project if project else ''} --confirm \"...\")"]
    D = json.loads(f.read_text(encoding='utf-8')); C = compute(task, stage, project)
    ip = index_problems()
    if ip: P.append(f'rules index out of date: {len(ip)} findings, first: {ip[0]}')
    if D.get('index_sha') != index_sha(): P.append(f"declaration was made on index {D.get('index_sha')}, index is now {index_sha()}: run it again")
    if D.get('relevant_set') != C['sig']: P.append(f"relevant set changed since the declaration ({D.get('relevant_set')} -> {C['sig']}): run it again")
    bad = [r['id'] for v in C['notrel'].values() for r, u in v if (ALWAYS.search(u['text']) or CORE.search(u['text']) or tag(u)['task'] == 'shared')]
    if bad: P.append(f'CORE rows found in the excluded list: {bad[:5]}')
    exf = out_dir(project) / f"task_excluded_{task}_{stage or 'all'}.txt"
    if not exf.exists(): P.append('full excluded list file missing')
    elif sum(1 for l in exf.read_text(encoding='utf-8').splitlines() if l.startswith('R-')) != sum(len(v) for v in C['notrel'].values()): P.append('excluded list file does not match what is excluded now')
    for c, (dv, reason, b) in C['cs'].items():
        if b: P.append(f'card check: {c}: {b}')
    if len(str(D.get('declaration', '')).strip()) < MIN_DECL: P.append(f'declaration sentence shorter than {MIN_DECL} chars')
    return P


def run(a):
    C = compute(a.task, a.stage, a.project); exf = write_excluded(a.task, a.stage, a.project, C); n = sum(len(v) for v in C['notrel'].values())
    print(f"TASK {a.task}{' / ' + a.stage if a.stage else ''}   index {C['n']} rows")
    print(f"  ALWAYS-ON / CORE  {len(C['always'])} rows (never excluded: owner-set, look/sound/layout, never/must rules" + (", cross-cutting files)" if KIND == 'reels' else ")"))
    print(f"  RELEVANT   {len(C['rel'])} rows for this task" + (' and stage' if STAGED else ''))
    print(f"  NOT RELEVANT {n} rows in {len(C['notrel'])} groups:")
    for why, v in sorted(C['notrel'].items(), key=lambda x: -len(x[1])): print(f"    {len(v):4}  {why}")
    print(f"  FULL EXCLUDED LIST (every row, with its reason): {exf.relative_to(ROOT)}")
    for c, (dv, reason, bad) in C['cs'].items():
        if bad: print(f"  CHECK FAILS: {c}: {bad}")
    if a.list:
        print('\nRELEVANT:'); [print(f"  {r['id']} {r['file']}: {u['text'][:100]}") for r, u in C['rel']]
        print('ALWAYS-ON:'); [print(f"  {r['id']} {r['file']}: {r['anchor'][:100]}") for r, u in C['always']]
    if a.confirm:
        f = out_dir(a.project) / decl_name(a.task, a.stage)
        f.write_text(json.dumps({'when': time.strftime('%Y-%m-%d %H:%M:%S'), 'task': a.task, 'stage': a.stage, 'project': a.project, 'index_sha': index_sha(), 'relevant': len(C['rel']),
                                 'always_on': len(C['always']), 'not_relevant': {k: len(v) for k, v in C['notrel'].items()}, 'relevant_set': C['sig'], 'declaration': a.confirm}, indent=1, ensure_ascii=False))
        print(f"\nCONFIRMED -> {f.relative_to(ROOT)} (set {C['sig']})")
    else: print(f"\nTo confirm: python3 tools/rules_task.py --task {a.task}" + (f" --stage {a.stage}" if a.stage else '') + (f" --project {a.project}" if a.project else '') + " --confirm \"<one sentence: what this task is and that the groups above are not needed>\"")


# ---- per-video used / not-needed declaration, measured against the files (m7d-character) -------------------------------------------
def ffprobe_audio(final):
    try:
        r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=codec_name', '-of', 'csv=p=0', str(final)], capture_output=True, text=True, timeout=60)
        return bool(r.stdout.strip()) if r.returncode == 0 else None
    except Exception: return None


def video_items(proj, final):
    card, facts = project_facts(proj); dec, rs = card.get('declares', {}), card.get('reasons', {}); items = []
    for c, _ in COND:
        d = dec.get(c); m = facts[c]; reason = (rs.get(c) or '').strip()
        state = 'used' if d is True else 'not_needed' if d is False else 'undeclared'
        prob = None
        if d is None: prob = 'card does not declare it'
        elif d is False and m: prob = 'declared not needed, but the files show it is there'
        elif d is True and not m: prob = 'declared used, but the files show no evidence of it'
        elif d is False and len(reason) < 12: prob = 'not needed without a written reason'
        items.append({'condition': c, 'state': state, 'reason': reason, 'measured_in_files': m, 'problem': prob})
    aud = ffprobe_audio(final) if final else None
    if final:
        expect = facts['has_voiceover'] or facts['has_music']
        prob = None if aud is None else ('final file has no audio stream but the card expects voice or music' if expect and not aud else 'final file has an audio stream but the card says no voice and no music' if aud and not expect else None)
        items.append({'condition': 'final_audio_stream', 'state': 'measured', 'reason': '', 'measured_in_files': aud, 'problem': prob if aud is not None else 'ffprobe could not read the final file'})
    return items


def declare_video(proj, final):
    items = video_items(proj, final); out = ROOT / proj / 'out'; out.mkdir(parents=True, exist_ok=True)
    C = compute('video', 'build', proj); nm = {k: len(v) for k, v in C['notrel'].items()}
    (out / 'rules_used.json').write_text(json.dumps({'when': time.strftime('%Y-%m-%d %H:%M:%S'), 'index_sha': index_sha(), 'items': items,
        'not_measurable_groups_listed_in_excluded_files': {k: v for k, v in nm.items() if not k.startswith('declared ')}}, indent=1, ensure_ascii=False))
    print(f'wrote {proj}/out/rules_used.json'); [print(f"  {i['condition']:22} {i['state']:10} measured={i['measured_in_files']}  {('PROBLEM: ' + i['problem']) if i['problem'] else 'ok'}") for i in items]


def verify_video(proj, final):
    f = ROOT / proj / 'out' / 'rules_used.json'
    if not f.exists(): return [f'{proj}/out/rules_used.json missing (run rules_task.py --declare-video {proj} --final <mp4>)']
    D = json.loads(f.read_text(encoding='utf-8')); now = video_items(proj, final); P = []
    if D.get('index_sha') != index_sha(): P.append('declaration made on an older rules index')
    old = {i['condition']: i for i in D['items']}
    for i in now:
        if i['problem']: P.append(f"{i['condition']}: {i['problem']}")
        o = old.get(i['condition'])
        if final is None and i['condition'] == 'final_audio_stream': continue
        if not o: P.append(f"{i['condition']}: not in the saved declaration")
        elif (o['state'], o['measured_in_files']) != (i['state'], i['measured_in_files']): P.append(f"{i['condition']}: files or card changed since the declaration ({o['state']}/{o['measured_in_files']} -> {i['state']}/{i['measured_in_files']})")
    return P


# ---- per-unit declaration (reels-lab): the unit type is measured from where the file lives and what it contains -------------------
def unit_type(unit):
    p = ROOT / unit; parts = Path(unit).parts
    if not p.exists(): return 'missing'
    t = p.read_text(encoding='utf-8')
    if p.name == 'video-stats.md': return 'stats'
    if parts and parts[0] == 'trends': return 'scan'
    if parts and parts[0] in ('queue', 'published'): return 'package'
    if '## 1. الموضوع والمشاهد' in t or t.lstrip().startswith('# Brief:'): return 'brief'
    return 'unknown'


def unit_task(unit, stage):
    ut = unit_type(unit)
    return ('post_publish' if stage == 'post_publish' else 'package') if ut == 'package' else ut


def declare_unit(unit, stage):
    # a unit is a repo-relative path to a real file. A bare slug ('ai-day1') or a wrong path used to write
    # out/rules_used_<slug>.json with unit_type 'missing' and exit 0, so the units gate failed later with no
    # hint where the bad declaration came from. Refuse it here instead of writing it.
    ut = unit_type(unit)
    if ut in ('missing', 'unknown'):
        print(f"REFUSED: {unit} is not a unit file (unit_type={ut}). Pass the repo-relative path, "
              f"e.g. published/<slug>.md, queue/<slug>.md, trends/<date>.md, docs/video-stats.md")
        sys.exit(2)
    task = unit_task(unit, stage); C = compute(task, None, None); slug = Path(unit).stem; out = ROOT / 'out'; out.mkdir(exist_ok=True)
    nm = {k: len(v) for k, v in C['notrel'].items()}
    (out / f'rules_used_{slug}.json').write_text(json.dumps({'when': time.strftime('%Y-%m-%d %H:%M:%S'), 'unit': unit, 'unit_type_measured': unit_type(unit), 'task': task, 'stage': stage,
        'index_sha': index_sha(), 'relevant_set': C['sig'], 'always_on': len(C['always']), 'relevant': len(C['rel']), 'not_needed_because_of_unit_type': nm}, indent=1, ensure_ascii=False))
    print(f"wrote out/rules_used_{slug}.json  type={unit_type(unit)} task={task}: {len(C['always'])} core + {len(C['rel'])} relevant, {sum(nm.values())} not needed"); [print(f"    {v:4}  {k}") for k, v in nm.items()]


def verify_unit(unit, stage):
    f = ROOT / 'out' / f'rules_used_{Path(unit).stem}.json'
    if not f.exists(): return [f'out/rules_used_{Path(unit).stem}.json missing (run rules_task.py --declare-unit {unit} --stage {stage})']
    D = json.loads(f.read_text(encoding='utf-8')); task = unit_task(unit, stage); C = compute(task, None, None); P = []
    if unit_type(unit) in ('missing', 'unknown'): P.append(f'unit type is {unit_type(unit)}')
    if D.get('unit_type_measured') != unit_type(unit): P.append(f"unit type changed: declared {D.get('unit_type_measured')}, file is {unit_type(unit)}")
    if D.get('task') != task: P.append(f"declared for task {D.get('task')}, this check is for {task}")
    if D.get('index_sha') != index_sha() or D.get('relevant_set') != C['sig']: P.append('declaration made on an older rules index: run it again')
    return P


def owner_view():
    d, rs = rows(); conf = {}; unclear = []
    for r, u, t in rs:
        if t['hist']: continue
        if UNCLEAR.search(u['text']) and not u['text'].startswith('|'): unclear.append((r, u))
        for s, pat in SUBJ.items():
            m = re.search(pat, u['text'], re.I)
            if m:
                v = next((g for g in m.groups() if g), None)
                if v and (len(v) > 1 or s == 'fps'): conf.setdefault(s, {}).setdefault(v, []).append((r, u))
    print('OWNER VIEW: only genuine conflicts or unclear rules (history/superseded lines excluded)\n'); n = 0
    for s, vals in conf.items():
        if len(vals) > 1:
            n += 1; print(f"POSSIBLE CONFLICT '{s}': values " + ', '.join(f"{k} (x{len(v)})" for k, v in vals.items()))
            for k, v in vals.items(): print(f"    {k}: {v[0][0]['file']}: {v[0][1]['text'][:90]}")
    print(f"\nUNCLEAR (text says undecided/open): {len(unclear)}")
    for r, u in unclear[:12]: print(f"    {r['file']}: {u['text'][:100]}")
    print(f"\ntotal needing a human look: {n} conflict subjects + {len(unclear)} unclear lines (of {len(rs)} rows)")


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--task', default=TASKS[0], choices=TASKS); ap.add_argument('--stage', choices=STAGES or None)
    ap.add_argument('--project'); ap.add_argument('--confirm'); ap.add_argument('--list', action='store_true'); ap.add_argument('--owner-view', action='store_true'); ap.add_argument('--verify', action='store_true')
    ap.add_argument('--declare-video'); ap.add_argument('--verify-video'); ap.add_argument('--final'); ap.add_argument('--declare-unit'); ap.add_argument('--verify-unit'); ap.add_argument('--unit-stage', default='pre_publish')
    a = ap.parse_args()
    if a.owner_view: owner_view()
    elif a.declare_unit: declare_unit(a.declare_unit, a.unit_stage)
    elif a.verify_unit:
        P = verify_unit(a.verify_unit, a.unit_stage); print('\n'.join(P) or 'unit declaration matches the file and the current index'); sys.exit(1 if P else 0)
    elif a.declare_video: declare_video(a.declare_video, a.final)
    elif a.verify_video:
        P = verify_video(a.verify_video, a.final); print('\n'.join(P) or 'video declaration matches the files'); sys.exit(1 if P else 0)
    elif a.verify:
        P = verify(a.task, a.stage, a.project); print('\n'.join(P) or 'declaration present and matches the current index'); sys.exit(1 if P else 0)
    else: run(a)
