#!/usr/bin/env python3
"""Preflight لـreels-lab: كل خطوة إلزامية في docs/RUNBOOK.md لازم يكون لها دليل، وإلا الفيديو مايعدّيش.

الوحدة (unit) هي ملف بيانات واحد في مكانه الحقيقي في المشروع:
  queue/<slug>.md        → وحدة «حزمة» (package) قبل النشر
  published/<slug>.md    → وحدة «حزمة» بعد النشر
  <brief>.md             → وحدة «بريف» (فيها «## 1. الموضوع والمشاهد» أو تبدأ بـ«# Brief:»)
  trends/<YYYY-MM-DD>.md → وحدة «مسح ترند»
  docs/video-stats.md    → مسار الإحصائيات

  python3 tools/preflight.py queue/ai-day1.md --stage pre_publish
  python3 tools/preflight.py published/ai-four-4-lines.md --stage post_publish
  python3 tools/preflight.py --list

كل بوابة بترجع PASS أو FAIL أو N/A. الـN/A مسموحة بس لما البوابة ماتخصّش نوع الوحدة ده
(النوع بيتحدد من مكان الملف، والبرنامج بيطبعه). مفيش بوابة بتتخطى في السكوت.
بوابات المراجعة (بعين بشر أو agent) بتعدّي بس لما out/review.json فيه دليل مكتوب عليها.
الخروج بكود 1 لو فيه أي FAIL.

قاعدة 5 ديسمبر 2026 (أمر صاحب الحساب): لو الحاجة اللي بتتفحص مش موجودة، البوابة تفشل — مش تعدّي ومش تحذّر.
والبوابة اللي بتوقع باستثناء بتفشل بسبب مكتوب، وباقي البوابات بتكمل. الإثبات: tools/preflight_selftest.py.
"""
import argparse, hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PASS, FAIL, NA, WARN = 'PASS', 'FAIL', 'N/A', 'WARN'
STATUSES = ['جاهز', 'مجدول', 'منشور', 'متأجل']
# بوابات ما بعد النشر (الدليل من موبايل حقيقي + السجل) اتولدت في اليوم ده. أي فيديو اتنشر قبلها
# بيتحاكم بـNA مكتوب السبب، مش بـPASS ساكت ومش بدليل نختلقه. أي نشر من التاريخ ده ورايح لازم يعدّي.
GATE_EPOCH = '2026-12-05'
AR_MONTHS = {'01': 'يناير', '02': 'فبراير', '03': 'مارس', '04': 'أبريل', '05': 'مايو', '06': 'يونيو',
             '07': 'يوليو', '08': 'أغسطس', '09': 'سبتمبر', '10': 'أكتوبر', '11': 'نوفمبر', '12': 'ديسمبر'}
RULE_FILES = ['OWNERSHIP.md', 'README.md'] + ['docs/' + p.name for p in sorted((ROOT / 'docs').glob('*.md'))]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:12]


def field(text, label):
    """قيمة حقل بصيغة **الاسم:** القيمة (أول ظهور)."""
    m = re.search(r'\*\*' + re.escape(label) + r'[^*]*\*\*[:\s]*(.*)', text)
    return m.group(1).strip() if m else ''


def has(text, *needles):
    return all(n in text for n in needles)


class Ctx:
    def __init__(s, unit, stage):
        p = Path(unit)
        s.path = p if p.is_absolute() else (ROOT / p)
        try:
            s.rel = str(s.path.relative_to(ROOT))
        except Exception:
            s.rel = str(s.path)
        s.stage = stage
        s.text = s.path.read_text(encoding='utf-8') if s.path.exists() else ''
        s.folder = s.path.parent
        s.slug = s.path.stem
        s.type = s.detect()
        ev = ROOT / 'out' / 'review.json'
        s.review = {}
        try:
            if ev.exists():
                s.review = json.loads(ev.read_text())
        except Exception:
            s.review = {}   # دليل مكسور = مفيش دليل (البوابات هتفشل)، مش وقوع البرنامج

    def detect(s):
        parts = Path(s.rel).parts
        if not s.path.exists():
            return 'missing'
        if s.path.name == 'video-stats.md':
            return 'stats'
        if 'archive' in parts[:-1]:
            return 'archive'   # سجل تاريخي: بيتحفظ، ومابيتحاكمش على بوابات النهارده
        if parts and parts[0] == 'trends':
            return 'scan'
        if parts and parts[0] in ('queue', 'published'):
            return 'package'
        if parts and parts[0] == 'scripts':
            return 'archive'   # scripts/ أرشيف رسمي بقرار 1 ديسمبر 2026 — ملفاته مش بتتحاكم على بوابات النهارده
        if '## 1. الموضوع والمشاهد' in s.text or s.text.lstrip().startswith('# Brief:'):
            return 'brief'
        return 'unknown'

    def rev(s, gid):
        r = s.review.get(gid) or {}
        return str(r.get('evidence', '')).strip(), r.get('by', '?')


GATES = []


def gate(id, step, title, source, mode, stage, types):
    def deco(fn):
        GATES.append(dict(id=id, step=step, title=title, source=source, mode=mode, stage=stage, types=types, fn=fn))
        return fn
    return deco


def review(ctx, gid):
    ev, by = ctx.rev(gid)
    return (PASS, f'دليل مكتوب من {by}: {ev[:160]}') if ev else (FAIL, f'مفيش دليل مكتوب لـ{gid} في out/review.json')


# ---- 0: قواعد المشروع -------------------------------------------------------
@gate('UNIT-TYPE', 0, 'الملف نوعه معروف (حزمة / بريف / مسح / إحصائيات / أرشيف)', 'docs/video-queue-system.md، docs/video-brief-template.md، trends/README.md', 'auto', 'both',
      ('package', 'brief', 'scan', 'stats', 'archive'))
def g_type(c):
    if c.type == 'archive':
        return PASS, f'سجل مؤرشف — مش وحدة شغل، ومابيتحاكمش على بوابات النهارده: {c.rel}'
    if c.type == 'missing':
        return FAIL, f'الملف مش موجود: {c.rel}'
    if c.type == 'unknown':
        return FAIL, 'النوع مش معروف: مش في queue/ ولا published/ ولا trends/، ومش فيه «## 1. الموضوع والمشاهد»'
    return PASS, f'{c.type} — {c.rel}'


@gate('RUNBOOK-SYNC', 0, 'docs/RUNBOOK.md فيه كل معرّفات البوابات دي', 'docs/RUNBOOK.md', 'auto', 'both',
      ('package', 'brief', 'scan', 'stats'))
def g_sync(c):
    p = ROOT / 'docs' / 'RUNBOOK.md'
    t = p.read_text(encoding='utf-8') if p.exists() else ''
    miss = [g['id'] for g in GATES if g['id'] not in t]
    return (FAIL, f'مش موجودة في RUNBOOK.md: {miss}') if miss else (PASS, f'{len(GATES)} بوابة موثّقة')


@gate('SKILLS-OK', 0, 'كل سكيل في skills/ فيه SKILL.md + LICENSE وموثّق في THIRD_PARTY.md (أمر صاحب الحساب 2 ديسمبر)', 'skills/THIRD_PARTY.md، docs/SKILLS.md', 'auto', 'both',
      ('package', 'brief', 'scan', 'stats'))
def g_skills_ok(c):
    sk = ROOT / 'skills'
    bad = []
    dirs = [d for d in sorted(sk.iterdir()) if d.is_dir() and not d.name.startswith('.')]
    for d in dirs:
        if not (d / 'SKILL.md').exists(): bad.append(f'{d.name}: SKILL.md مش موجود')
        if not any((d / n).exists() for n in ('LICENSE', 'LICENSE.txt', 'LICENSE.md')): bad.append(f'{d.name}: LICENSE مش موجود')
    tp = (sk / 'THIRD_PARTY.md').read_text(encoding='utf-8') if (sk / 'THIRD_PARTY.md').exists() else ''
    for d in dirs:
        if d.name not in tp: bad.append(f'{d.name}: مش في THIRD_PARTY.md')
    # السجل التاني: .claude/skills كان بره أي فحص (اتقفل 5 ديسمبر 2026)
    cl = ROOT / '.claude' / 'skills'
    if not cl.exists():
        bad.append('.claude/skills مش موجود (السجل التاني للسكيلز) — غيابه = FAIL')
    else:
        cl_reg = (cl / 'THIRD_PARTY.md').read_text(encoding='utf-8') if (cl / 'THIRD_PARTY.md').exists() else ''
        if not cl_reg:
            bad.append('.claude/skills/THIRD_PARTY.md مش موجود')
        cdirs = [d for d in sorted(cl.iterdir()) if d.is_dir() and not d.name.startswith('.')]
        for d in cdirs:
            if not (d / 'SKILL.md').exists(): bad.append(f'.claude/skills/{d.name}: SKILL.md مش موجود')
            if d.name not in cl_reg: bad.append(f'.claude/skills/{d.name}: مش في .claude/skills/THIRD_PARTY.md')
            if d.name not in tp: bad.append(f'.claude/skills/{d.name}: مش في السجل الكانوني skills/THIRD_PARTY.md')
        if not cdirs:
            bad.append('.claude/skills فاضي — يا إما السكيلز موجودة وموثّقة يا إما المكان غلط')
    n_cl = len([d for d in cl.iterdir() if d.is_dir() and not d.name.startswith('.')]) if cl.exists() else 0
    return (FAIL, '؛ '.join(bad)) if bad else (PASS, f'{len(dirs)} سكيل في skills/ + {n_cl} في .claude/skills، كلهم موثّقين في السجلين')


@gate('SKILLS-APPLIED', 0, 'السكيلز اللي تناسب الوحدة دي مختارة بسبب مكتوب، وكل سكيل مناسب ليه دليل أثر حقيقي (tools/skills_check.py)', 'docs/SKILLS.md، tools/skills_check.py، أمر صاحب الحساب 2 ديسمبر 18:54', 'auto', 'pre_publish',
      ('package', 'brief'))
def g_skills_applied(c):
    import subprocess
    p = subprocess.run(['python3', str(ROOT / 'tools' / 'skills_check.py'), 'check', c.rel], capture_output=True, text=True)
    tail = (p.stdout + p.stderr).strip().replace('\n', ' | ')[-400:]
    return (PASS if p.returncode == 0 else FAIL), tail


@gate('FPS-60-PUBLISH', 1, 'النشر 60fps بس: ملف الفيديو الحقيقي 60 فريم (ممنوع 30 في النشر؛ 30 لمعاينات الإنتاج بس) — أمر صاحب الحساب 2 ديسمبر 18:55', 'docs/export-and-post-publish-checks.md، docs/publishing-rule.md (نسخة الرفع)', 'auto', 'pre_publish',
      ('package',))
def g_fps60(c):
    import subprocess
    cands = []
    for m in re.findall(r'(?:queue|published)/[\w\-\.]+\.mp4', c.text):
        p = ROOT / m
        if p.exists() and p not in cands: cands.append(p)
    for p in sorted(c.folder.glob(c.slug + '*.mp4')) + sorted((ROOT / 'queue' / 'upload').glob(c.slug + '*.mp4')):
        if p.exists() and p not in cands: cands.append(p)
    if not cands:
        return FAIL, f'مفيش ملف فيديو للوحدة {c.slug} عشان يتفحص (لا في النص ولا جنب الملف)'
    bad, ok = [], []
    for mp4 in cands:
        try:
            j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(mp4)], capture_output=True, text=True).stdout)
            v = next(s for s in j['streams'] if s['codec_type'] == 'video')
            n, d = v['r_frame_rate'].split('/'); fps = float(n) / float(d)
        except Exception as e:
            bad.append(f'{mp4.name}: ffprobe فشل: {e}'); continue
        if fps < 59.9: bad.append(f'{mp4.name}: {fps:g}fps')
        else: ok.append(f'{mp4.name} {fps:g}fps')
    if bad:
        return FAIL, 'النشر والنسخة النهائية 60fps دايمًا (30fps لمعاينات الإنتاج بس): ' + '؛ '.join(bad)
    return PASS, '، '.join(ok)


@gate('RULES-READ', 0, 'ملفات القواعد الحالية اتقرت قبل الشغل (إقرار، مش إثبات)', 'docs/ROUTINES.md (قاعدة الشغل)، OWNERSHIP.md', 'review', 'both',
      ('package', 'brief', 'scan', 'stats'))
def g_read(c):
    ev, by = c.rev('RULES-READ')
    cur = {f: sha(ROOT / f) for f in RULE_FILES if (ROOT / f).exists()}
    got = (c.review.get('RULES-READ') or {}).get('hashes', {})
    if not cur:
        return FAIL, 'مفيش ولا ملف قواعد موجود على الجهاز — مفيش حاجة تتقرأ، والغياب = FAIL'
    if not got:
        return FAIL, 'RULES-READ.hashes ناقصة في out/review.json (بعد القراءة: python3 tools/preflight.py --stamp-read)'
    # ملف قواعد كان متقرأ وبعدها اتمسح: مش بيظهر في RULE_FILES خالص، فكان بيفلت. دلوقتي بيتكشف من الهاشات المسجلة.
    gone = sorted(k for k in got if k not in cur)
    if gone:
        return FAIL, f'ملفات قواعد اتشالت بعد الإقرار (القراءة بقت قديمة): {gone[:6]} — رجّعها أو اعمل --stamp-read من جديد'
    stale = sorted(k for k in cur if got.get(k) != cur[k])
    return (FAIL, f'ملفات اتغيّرت أو ماتقرتش من وقت الإقرار: {stale[:6]}') if stale else (PASS, f'{len(cur)} ملف مقروء على الهاش الحالي، إقرار من {by}')


@gate('COMPREHENSION', 0, 'كويز القواعد + بنك السيناريوهات عدّى، والبنك متزامن مع ملفات القواعد', 'docs/COMPREHENSION.md، docs/RULES_QUIZ.json', 'auto', 'both',
      ('package', 'brief', 'scan', 'stats'))
def g_quiz(c):
    import subprocess
    p = subprocess.run(['python3', str(ROOT / 'tools' / 'rules_quiz.py'), '--check'], capture_output=True, text=True)
    tail = (p.stdout + p.stderr).strip().replace('\n', ' | ')[-300:]
    return (PASS if p.returncode == 0 else FAIL), f'rc={p.returncode} {tail}'


# ---- 0ب: إعلان المهمة (rules_task.py): وضع التقرير أولًا. غيّر ENFORCE_TASK_RULES لـTrue عشان البوابتين يوقّفوا -------------------
ENFORCE_TASK_RULES = True   # اتشغّل 5 ديسمبر 2026 بقرار صاحب الحساب (06:43) بعد ما الفهرس اتظبط (rules_index_check --strict نضيف)


def _soft(res):
    if res[0] == FAIL and not ENFORCE_TASK_RULES:
        return WARN, 'REPORT-MODE (مش بيوقّف لسه)، كان هيبقى FAIL: ' + str(res[1])
    return res


def _rt():
    sys.path.insert(0, str(ROOT / 'tools'))
    import rules_task
    return rules_task


@gate('TASK-DECL', 0, 'إعلان المهمة اتعمل على فهرس القواعد الحالي، وصفوف القلب (core) عمرها ما اتشالت', 'tools/rules_task.py، docs/RULES_INDEX.md', 'auto', 'both',
      ('package', 'brief', 'scan', 'stats'))
def g_taskdecl(c):
    rt = _rt()
    task = rt.unit_task(c.rel, c.stage)
    P = rt.verify(task, None, None)
    return _soft((FAIL, ' | '.join(P)[:400]) if P else (PASS, f'إعلان مهمة «{task}» مطابق للفهرس الحالي؛ القائمة الكاملة المستبعدة في out/task_excluded_{task}_all.txt'))


@gate('UNIT-RULES-USED', 0, 'إعلان الوحدة (نوعها اتقاس من مكان الملف ومحتواه) متطابق مع الملف والفهرس الحالي', 'tools/rules_task.py --declare-unit', 'auto', 'both',
      ('package', 'brief', 'scan', 'stats'))
def g_unitused(c):
    rt = _rt()
    P = rt.verify_unit(c.rel, c.stage)
    return _soft((FAIL, ' | '.join(P)[:400]) if P else (PASS, f'نوع الوحدة {c.type} مقاس من الملف نفسه، وكل المجموعات المستبعدة معروفة بسببها'))


# ---- 1: حزمة النشر قبل النشر ------------------------------------------------
@gate('STATUS-FIELD', 1, 'الحالة واحدة من الأربعة: جاهز / مجدول / منشور / متأجل', 'docs/video-queue-system.md §2', 'auto', 'pre_publish',
      ('package',))
def g_status(c):
    v = field(c.text, 'الحالة')
    if not v:
        return FAIL, 'حقل «**الحالة:**» مش موجود'
    ok = [s for s in STATUSES if v.startswith(s)]
    return (PASS, f'الحالة = {ok[0]}') if ok else (FAIL, f'الحالة «{v[:40]}» مش من الأربعة')


@gate('QUEUE-CONSISTENCY', 1, 'الحزمة في الطابور مطابقة للملفات الفعلية: كل مسار موجود، كل sha256 صح، ومفيش ملف يتيم أو نسخة قديمة', 'docs/video-queue-system.md (Dec 4: قواعد عدم تقادم الطابور)', 'auto', 'pre_publish',
      ('package',))
def g_queue(c):
    """الحزمة اللي في queue/ لازم تطابق الواقع: (1) كل `queue/...` مذكور في الـmd موجود فعلًا، (2) كل sha256 مكتوب جنب ملف
    بيطابق الهاش الحقيقي، (3) كل ملف mp4/png في queue/ تابع لحزمة md (مفيش ملف يتيم من فيديو اتمسح أو اتعاد بناؤه)،
    (4) حزمة بحالة «منشور» ماتفضلش في queue/، (5) أي ملف upload/ مذكور في md."""
    if not c.rel.startswith('queue/'):
        return NA, 'الحزمة مش في queue/ (قبل النشر بس)'
    P = []
    refs = set(re.findall(r'`(queue/[^`\s]+\.(?:mp4|png))`', c.text))
    for r in sorted(refs):
        f = ROOT / r
        if not f.exists():
            P.append(f'{r} مذكور في الحزمة ومش موجود')
            continue
        full = hashlib.sha256(f.read_bytes()).hexdigest()
        for line in c.text.split('\n'):
            k = line.find(r)
            if k < 0:
                continue
            seg = line[k + len(r):]
            nxt = re.search(r'queue/\S+\.(?:mp4|png)', seg)   # الهاش بيتنسب لأقرب مسار قبله، مش لمسار تاني في نفس السطر
            if nxt:
                seg = seg[:nxt.start()]
            for h in re.findall(r'\b[0-9a-f]{12,64}\b', seg):
                if not full.startswith(h):
                    P.append(f'{r}: الهاش {h[:12]} مش مطابق للملف الفعلي ({full[:12]})')
    qdir = ROOT / 'queue'
    mine = c.slug
    stem_files = [p for p in list(qdir.glob(mine + '*')) + list((qdir / 'upload').glob(mine + '*')) if p.suffix in ('.mp4', '.png')]
    for p in stem_files:
        rel = str(p.relative_to(ROOT))
        if rel not in refs:
            P.append(f'{rel} موجود في الطابور ومش مذكور في {c.rel} (ملف قديم؟)')
    if field(c.text, 'الحالة').startswith('منشور'):
        P.append('الحالة منشور: الحزمة تنتقل لـ published/ وتتمسح ملفاتها من queue/')
    return (FAIL, ' | '.join(P)[:600]) if P else (PASS, f'{len(refs)} ملف مذكور، كلها موجودة وهاشها مطابق، ومفيش ملف يتيم')



@gate('PUBLISH-SESSION', 1, 'حزمة النشر بتحدد جلسة النشر: المتصفح المحفوظ (اللوجين الدائم) من غير تسجيل خروج ولا دورات دخول وخروج، وفيها سطر «جلسة النشر:»؛ ومفيهاش أي خطوة تسجيل خروج', 'docs/publishing-rule.md «جلسة النشر»؛ أمر صاحب الحساب 4 ديسمبر 2026 17:51', 'auto', 'pre_publish',
      ('package',))
def g_session(c):
    line = field(c.text, 'جلسة النشر')
    e = []
    if not line:
        e.append('سطر «**جلسة النشر:**» مش موجود (مثال: المتصفح المحفوظ، من غير تسجيل خروج؛ كود SMS بس لو اللوجين ناقص وصاحب الحساب موجود)')
    elif 'المحفوظ' not in line or 'خروج' not in line:
        e.append('سطر جلسة النشر لازم يقول «المتصفح المحفوظ» و«من غير تسجيل خروج»')
    bad = re.findall(r'(?im)^(?!.*(?:من غير|بدون|ممنوع|مفيش|لا ))[^\n]*(?:sign.?out|log.?out|تسجيل (?:ال)?خروج|سجّل خروج|اعمل خروج)[^\n]*$', c.text)
    if bad:
        e.append('فيه خطوة تسجيل خروج في الحزمة: ' + bad[0].strip()[:80])
    return (FAIL, ' | '.join(e)) if e else (PASS, 'جلسة النشر = المتصفح المحفوظ من غير تسجيل خروج، ومفيش خطوة خروج في الحزمة')


@gate('PUBLISH-FILE', 1, 'ملف النشر هو الماستر 60fps بأعلى جودة (1080×1920، 60fps، 8 Mbps على الأقل) ومكتوب في سطر «**ملف النشر:**» باسمه وsha256 وfps وMbps مطابقين للملف الفعلي؛ نسخة النقل الصغيرة (*upload*، ~24 ميجا، لواتساب بس) ممنوع تكون ملف النشر', 'docs/publishing-rule.md «ملف النشر هو الماستر» (صاحب الحساب، 5 ديسمبر 00:27)', 'auto', 'pre_publish',
      ('package',))
def g_publish_file(c):
    """(1) سطر «**ملف النشر:**» موجود، (2) المسار مش upload ومش في queue/upload/، (3) الملف الفعلي (لو موجود) 1080×1920 و60fps و>= 8 Mbps وهاشه مطابق،
    (4) المكتوب في السطر من fps وMbps وsha256 يطابق الواقع (ومن غير الملف: المكتوب نفسه لازم يكون 60fps و>= 8 Mbps)."""
    import subprocess
    line = field(c.text, 'ملف النشر')
    if not line:
        return FAIL, 'سطر «**ملف النشر:**» مش موجود (مثال: `m7d-character/projects/<p>/out/<p>.mp4` | sha256 <هاش> | 60fps | 10.1 Mbps | <بايت>)'
    m = re.search(r'`([^`\s]+\.mp4)`', line)
    if not m:
        return FAIL, 'سطر ملف النشر مفيهوش مسار mp4 بين backticks'
    rel = m.group(1); e = []
    if 'upload' in rel.lower() or '/upload/' in rel:
        e.append(f'{rel} نسخة نقل صغيرة (upload): ممنوع تتنشر. انشر الماستر 60fps')
    path = (Path('/home/sandbox') / rel) if rel.startswith('m7d-character/') else (ROOT / rel)
    mb = re.search(r'(\d+(?:\.\d+)?)\s*Mbps', line); fp = re.search(r'\b(\d+)\s*fps', line, re.I)
    claimed = float(mb.group(1)) if mb else None
    if claimed is None: e.append('Mbps مش مكتوب في السطر')
    elif claimed < 8: e.append(f'{claimed} Mbps أقل من حد الـ 8 Mbps')
    if not fp or int(fp.group(1)) < 60: e.append('60fps مش مكتوب في السطر')
    hs = re.findall(r'sha256[^0-9a-f]{0,3}([0-9a-f]{16,64})', line)
    if not hs: e.append('sha256 مش مكتوب في السطر')
    if path.exists():
        try:
            j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate:format=duration,size', '-of', 'json', str(path)], capture_output=True, text=True).stdout)
            st = j['streams'][0]; a, b = st['r_frame_rate'].split('/'); real_fps = float(a) / float(b or 1)
            real = int(j['format']['size']) * 8 / float(j['format']['duration']) / 1e6
            if (st['width'], st['height']) != (1080, 1920): e.append(f'مقاس الملف {st["width"]}×{st["height"]}')
            if real_fps < 59.9: e.append(f'الملف الفعلي {real_fps:.1f}fps')
            if real < 8: e.append(f'الملف الفعلي {real:.1f} Mbps أقل من 8')
            if claimed is not None and abs(claimed - real) > 0.6: e.append(f'المكتوب {claimed} Mbps والفعلي {real:.1f}')
        except Exception as ex:
            e.append(f'مش قادر أفحص الملف: {ex}')
        full = hashlib.sha256(path.read_bytes()).hexdigest()
        if hs and not any(full.startswith(h) for h in hs): e.append('الهاش المكتوب مش مطابق للملف الفعلي')
        note = f'{rel} موجود وانفحص'
    else:
        # الغياب مش دليل: بوابة بتعدّي على كلام مكتوب من غير الملف اللي هيتنشر = الفيديو الغلط بيتنشر (حادثة 4 ديسمبر)
        e.append(f'{rel} مش موجود على الجهاز، فالبوابة مش ممكن تتحقق من الماستر نفسه — والغياب = FAIL. نزّل/اربط مستودع m7d-character أو انسخ الماستر جنب الحزمة، وبعدها أعد التشغيل')
        note = ''
    return (FAIL, ' | '.join(e)[:600]) if e else (PASS, note)


@gate('PUBLISH-HANDOFF', 1, 'حزمة النشر فيها سطر «**تسليم الناشر:**» (الناشر بياخد الماستر، أجزاء أقل من 20 ميجا لو لزم، مع sha256 ويتحقق منه قبل الرفع) وسطر «**تبريد إنستجرام:**» (بعد فشل Share استنى ~25 دقيقة وجرّب مرة واحدة، من غير محاولات سريعة)', 'docs/publishing-rule.md «تسليم الناشر وتبريد إنستجرام» (صاحب الحساب، 5 ديسمبر 01:30)', 'auto', 'pre_publish',
      ('package',))
def g_publish_handoff(c):
    h = field(c.text, 'تسليم الناشر'); k = field(c.text, 'تبريد إنستجرام'); e = []
    if not h: e.append('سطر «**تسليم الناشر:**» مش موجود')
    else:
        if 'sha256' not in h.lower(): e.append('تسليم الناشر لازم يذكر sha256')
        if 'الماستر' not in h: e.append('تسليم الناشر لازم يقول إنه الماستر (مش نسخة upload)')
        if 'قبل الرفع' not in h: e.append('لازم يقول إن الناشر يتحقق من الهاش قبل الرفع')
    if not k: e.append('سطر «**تبريد إنستجرام:**» مش موجود')
    elif '25' not in k or not re.search(r'مرة واحدة|محاولة واحدة', k): e.append('تبريد إنستجرام لازم يقول 25 دقيقة ومحاولة واحدة بس')
    return (FAIL, ' | '.join(e)) if e else (PASS, 'تسليم الناشر (الماستر + sha256 قبل الرفع) وتبريد إنستجرام 25 دقيقة مكتوبين')


@gate('FILE-FACTS', 1, 'المدة والحجم والهاش من الملف نفسه (1080×1920 + sha256)', 'docs/video-queue-system.md §2 و«قواعد الملف»', 'auto', 'pre_publish',
      ('package',))
def g_facts(c):
    v = field(c.text, 'الملف')
    if not v:
        return FAIL, 'حقل «**الملف:**» مش موجود'
    bad = []
    if '1080×1920' not in v and '1080x1920' not in v:
        bad.append('الأبعاد 1080×1920')
    if not re.search(r'sha256[^0-9a-f]{0,3}[0-9a-f]{16,}', v):
        bad.append('sha256')
    if not re.search(r'\d+(\.\d+)?\s*(ثانية|s\b)', v):
        bad.append('المدة')
    return (FAIL, f'ناقص في سطر الملف: {bad}') if bad else (PASS, 'الأبعاد + المدة + الهاش مكتوبين')


@gate('RATING', 1, 'تقييم صاحب الحساب مكتوب هنا وفي docs/video-ratings.md، ومفيش درجة من عندنا', 'docs/video-ratings.md §0 و§4، docs/video-queue-system.md §5', 'auto', 'pre_publish',
      ('package',))
def g_rating(c):
    v = field(c.text, 'تقييم صاحب الحساب')
    if not v:
        return FAIL, 'حقل «**تقييم صاحب الحساب:**» مش موجود (لو لسه: «لسه»)'
    if 'لسه' in v:
        return PASS, 'التقييم «لسه» — مسموح، ومفيش درجة من عندنا'
    m = re.search(r'(\d+(?:\.\d+)?)\s*/\s*10', v)
    if not m:
        return FAIL, f'التقييم «{v[:40]}» مش بصيغة x/10 ولا «لسه»'
    log = ROOT / 'docs' / 'video-ratings.md'
    t = log.read_text(encoding='utf-8') if log.exists() else ''
    if c.slug not in t:
        return FAIL, f'درجة {m.group(1)}/10 في الملف بس {c.slug} مش في docs/video-ratings.md'
    return PASS, f'{m.group(1)}/10 وموجودة في سجل التقييمات'


@gate('COVER-TWO', 1, 'الغلاف بمقاسين: 1080×1920 و1080×1350، والملفين موجودين', 'docs/publishing-rule.md (حزمة النشر، بند 1)', 'auto', 'pre_publish',
      ('package',))
def g_cover(c):
    t = c.text
    if not (has(t, '1080×1920') or has(t, '1080x1920')):
        return FAIL, 'الغلاف 1080×1920 مش مذكور'
    if not (has(t, '1080×1350') or has(t, '1080x1350')):
        return FAIL, 'الغلاف 1080×1350 مش مذكور'
    files = sorted(p.name for p in c.folder.glob(c.slug + '-cover-*'))
    if len(files) < 2:
        return FAIL, f'ملفات الغلاف في {c.folder.name}/ ناقصة (لقيت: {files})'
    # الاسم بيقول المقاس؛ البوابة كانت بتصدق الاسم. دلوقتي بتقرا المقاس الحقيقي من الملف (5 ديسمبر 2026).
    import subprocess
    dims, e = {}, []
    for name in files:
        f = c.folder / name
        try:
            j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'json', str(f)], capture_output=True, text=True).stdout)
            st = j['streams'][0]
            dims[name] = (int(st['width']), int(st['height']))
        except Exception as ex:
            e.append(f'{name}: مش قادر أقرا مقاسه ({type(ex).__name__})')
    sizes = set(dims.values())
    if dims and (1080, 1920) not in sizes:
        e.append(f'مفيش غلاف 1080×1920 حقيقي (المقاسات: {sorted(sizes)})')
    if dims and (1080, 1350) not in sizes:
        e.append(f'مفيش غلاف 1080×1350 حقيقي (المقاسات: {sorted(sizes)})')
    if e:
        return FAIL, ' | '.join(e)[:400]
    return PASS, 'المقاسين مذكورين والملفات موجودة ومقاساتها مقروءة: ' + '، '.join(f'{n}={w}×{h}' for n, (w, h) in dims.items())


@gate('FIRST-FRAME', 1, 'نص الفريم الأول مكتوب', 'docs/publishing-rule.md (حزمة النشر، بند 2)', 'auto', 'pre_publish',
      ('package',))
def g_first(c):
    m = re.search(r'نص الفريم الأول[^\n]*\n+([^\n#]+)', c.text)
    v = (m.group(1) if m else field(c.text, 'نص الفريم الأول')).strip()
    return (PASS, f'«{v[:60]}»') if v else (FAIL, 'نص الفريم الأول مش مكتوب')


@gate('YT-TITLE', 1, 'عنوان يوتيوب + بديلين', 'docs/publishing-rule.md (حزمة النشر، بند 3)', 'auto', 'pre_publish',
      ('package',))
def g_title(c):
    if 'عنوان يوتيوب' not in c.text:
        return FAIL, 'قسم عنوان يوتيوب مش موجود'
    seg = c.text.split('عنوان يوتيوب', 1)[1].split('كابشن إنستجرام', 1)[0]
    alts = len(re.findall(r'^\s*\d+\.\s+\S', seg, re.M))
    return (PASS, f'{alts} بديل') if alts >= 2 else (FAIL, f'بدائل العنوان {alts} — المطلوب 2 على الأقل')


@gate('YT-DESC', 1, 'وصف يوتيوب، وفيه المصادر لو فيه ادعاءات', 'docs/publishing-rule.md (بند 4)، docs/content-rule.md (كل ادعاء بمصدر)', 'auto', 'pre_publish',
      ('package',))
def g_desc(c):
    if not has(c.text, 'كابشن يوتيوب') and not has(c.text, 'وصف يوتيوب'):
        return FAIL, 'وصف/كابشن يوتيوب مش موجود'
    caps = c.text.split('كابشن إنستجرام', 1)[-1]
    claims = re.search(r'\d+\s*%|(?<!مت)دراسة|إحصائي|بحسب', caps)
    if claims and 'المصادر' not in c.text:
        return FAIL, f'فيه ادعاء في الكابشن ({claims.group(0)}) ومفيش قسم المصادر'
    return PASS, 'الوصف موجود' + (' + قسم المصادر' if 'المصادر' in c.text else '')


@gate('IG-CAPTION', 1, 'كابشن إنستجرام، وفي آخره طلب واضح (احفظ / ابعت)', 'docs/publishing-rule.md (بند 5)', 'auto', 'pre_publish',
      ('package',))
def g_ig(c):
    if 'كابشن إنستجرام' not in c.text:
        return FAIL, 'كابشن إنستجرام مش موجود'
    seg = c.text.split('كابشن إنستجرام', 1)[1][:1600]
    ask = [k for k in ('احفظ', 'ابعت', 'ابعتها', 'شارك', 'علّق', 'قولي') if k in seg]
    return (PASS, f'الطلب: {ask[:3]}') if ask else (FAIL, 'مفيش طلب واضح في آخر الكابشن (احفظ/ابعت)')


CAPTION_MAX_LINE = 45
CAPTION_LATIN_ALLOW = ('SEO',)   # قائمة الاستثناءات المسماة: تتزود أو تتشال بموافقته هو بس
CAPTION_ALLOW_LINE_MAX = 25      # سطر المصطلح المستثنى لازم يبقى قصير عشان مفيش لف يقطعه


def caption_block(c, name):
    """بلوك عنوان كابشن («## كابشن إنستجرام» / «## كابشن تيك توك») لحد أول عنوان بعده."""
    m = re.search(r'(?m)^#{1,4}\s*' + re.escape(name) + r'\s*$', c.text)
    if not m:
        return ''
    rest = c.text[m.end():]
    nxt = re.search(r'(?m)^#{1,4}\s', rest)
    return (rest[:nxt.start()] if nxt else rest).strip()


def caption_lines(block):
    """سطور الكابشن الحقيقية: من غير سور الكود، ومن غير سطر وسوم لوحده، ومن غير ملاحظات >."""
    out = []
    for ln in block.splitlines():
        ln = ln.strip()
        if not ln or ln.startswith('```') or ln.startswith('>'):
            continue
        toks = ln.split()
        if toks and all(t.startswith('#') for t in toks):
            continue
        out.append(ln)
    return out


@gate('CAPTION-LINES', 1, 'الكابشن مقسوم سطور قصيرة بإيدينا (مفيش لف تلقائي ومفيش لاتيني ممكن يتقطع)', 'docs/publishing-rule.md (تقسيم سطور الكابشن، 5 ديسمبر 2026)', 'auto', 'pre_publish',
      ('package',))
def g_caption_lines(c):
    """قرار صاحب الحساب 5 ديسمبر 2026: كابشن عربي+لاتيني في فقرة واحدة بيتلخبط على الموبايل لأن المنصة
    بتلفّ السطور بنفسها. فالسطور بنقسمها بإيدينا وقصيرة، والكلام الإنجليزي بيتكتب بالعربي في الكابشن
    («خلي الكلام الانجليزي عربي ف الكابشن عادي» — كلود، سكيل). الاستثناءات المسماة بس (دلوقتي SEO) بتفضل
    لاتيني في سطر لوحده قصير ومكانه أول السطر أو آخره، والوسوم استثناء كمان وبتتشال قبل الفحص."""
    if c.rel.startswith('published/'):
        return PASS, f'{c.rel}: حزمة منشورة قبل القاعدة — الكابشن سجل اتنشر مش بيتعدل بأثر رجعي'
    allow = '/'.join(CAPTION_LATIN_ALLOW)
    blocks = [(n, caption_block(c, n)) for n in ('كابشن إنستجرام', 'كابشن تيك توك')]
    blocks = [(n, b) for n, b in blocks if b]
    if not blocks:
        return PASS, 'مفيش بلوك كابشن بالعناوين — بوابات الكابشن التانية بتتأكد من وجوده'
    errs, checked = [], 0
    for name, b in blocks:
        lines = caption_lines(b)
        if not lines:
            errs.append(f'{name}: فاضي')
            continue
        checked += len(lines)
        if len(lines) < 2:
            errs.append(f'{name}: سطر واحد بس — الكابشن لازم يتقسم سطور قصيرة بإيدينا مش فقرة واحدة')
        for i, ln in enumerate(lines, 1):
            if len(ln) > CAPTION_MAX_LINE:
                errs.append(f'{name} سطر {i}: {len(ln)} حرف (الحد {CAPTION_MAX_LINE}) — هيتلف لوحده على الموبايل')
            prose = re.sub(r'#[^\s#]+', '', ln).strip()  # الوسوم استثناء: بتتشال قبل الفحص
            runs = re.findall(r'[A-Za-z][A-Za-z0-9\.\-_\+]*', prose)
            if runs:
                bad = [r for r in runs if r.upper() not in CAPTION_LATIN_ALLOW]
                if bad:
                    errs.append(f'{name} سطر {i}: فيه لاتيني «{bad[0]}» — الكلام الإنجليزي في الكابشن بيتكتب بالعربي (كلود، سكيل)، والاستثناءات المسماة بس ({allow}) والوسوم تفضل لاتيني')
                else:
                    core = re.sub(r'[^0-9A-Za-z\u0600-\u06FF]+', ' ', prose).strip()
                    term = runs[0]
                    if len(prose) > CAPTION_ALLOW_LINE_MAX:
                        errs.append(f'{name} سطر {i}: «{term}» مسموح بس في سطر لوحده قصير (الحد {CAPTION_ALLOW_LINE_MAX} حرف) — السطر {len(prose)} حرف')
                    elif not (core.startswith(term) or core.endswith(term)):
                        errs.append(f'{name} سطر {i}: الاستثناء «{term}» لازم يبقى أول السطر أو آخره عشان مفيش لف يقطعه')
    if errs:
        return FAIL, ' | '.join(errs[:3]) + (f' (+{len(errs) - 3})' if len(errs) > 3 else '')
    return PASS, f'{checked} سطر في {len(blocks)} بلوك: كله جوّه {CAPTION_MAX_LINE} حرف، ومفيش لاتيني في النص غير الاستثناءات المسماة ({allow}) والوسوم'


@gate('HASHTAGS', 1, 'وسوم لكل منصة: إنستجرام لحد 5، ويوتيوب 3 + #Shorts', 'docs/hashtag-method.md، docs/publishing-rule.md (بند 6)', 'auto', 'pre_publish',
      ('package',))
def g_tags(c):
    """سطر واحد صريح لكل منصة: «**الوسوم لكل منصة:** يوتيوب: #a #b #c #Shorts — إنستجرام: #a #b #c #d #e»
    (شكل واحد للوسوم بدل جدول حر النص، عشان الحدود تتفحص على أرقام مش على كلام)."""
    line = field(c.text, 'الوسوم لكل منصة')
    if not line:
        return FAIL, 'سطر «**الوسوم لكل منصة:**» مش موجود — مطلوب سطر واحد صريح: يوتيوب: #a #b #c #Shorts — إنستجرام: #a #b #c #d #e'
    segs = platform_tags(line)
    if 'يوتيوب' not in segs or 'إنستجرام' not in segs:
        return FAIL, 'السطر لازم يفصل بين وسوم «يوتيوب:» ووسوم «إنستجرام:»'
    yt = segs['يوتيوب']
    ig = segs['إنستجرام']
    yt_tags = [t for t in yt if t.lower() != '#shorts']
    e = []
    if '#Shorts' not in yt:
        e.append('يوتيوب من غير #Shorts')
    if len(yt_tags) != 3:
        e.append(f'يوتيوب {len(yt_tags)} وسم غير #Shorts — المطلوب 3 بالظبط')
    if not ig:
        e.append('إنستجرام مفيهوش وسوم')
    elif len(ig) > 5:
        e.append(f'إنستجرام {len(ig)} وسم — الحد 5')
    elif len(ig) < 3:
        e.append(f'إنستجرام {len(ig)} وسم — المطلوب 3 على الأقل')
    if e:
        return FAIL, ' | '.join(e)
    return PASS, f'يوتيوب {len(yt_tags)} + #Shorts، إنستجرام {len(ig)}'


TIKTOK_BANNED = ('#fyp', '#foryou', '#viral')
BIO_PHRASES = ('الرابط في البايو', 'اللينك في البايو', 'في البايو', 'bio link')


def platform_tags(line):
    """أجزاء سطر الوسوم لكل منصة على حدة: {'يوتيوب': [...], 'إنستجرام': [...], 'تيك توك': [...]}
    (الفصل بالعناوين، عشان وسوم منصة ما تتعدّش على منصة تانية)."""
    out = {}
    marks = list(re.finditer(r'(يوتيوب|إنستجرام|تيك توك)\s*:', line))
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(line)
        out[m.group(1)] = re.findall(r'#[\w\u0600-\u06FF_]+', line[m.end():end])
    return out


def tiktok_caption(c):
    """بلوك «## كابشن تيك توك» لحد أول عنوان بعده."""
    m = re.search(r'(?m)^#{1,4}\s*كابشن تيك توك\s*$', c.text)
    if not m:
        return ''
    rest = c.text[m.end():]
    nxt = re.search(r'(?m)^#{1,4}\s', rest)
    return (rest[:nxt.start()] if nxt else rest).strip()


@gate('TIKTOK-TIME', 1, 'موعد تيك توك اليومي مكتوب في الحزمة (21:00 القاهرة مبدئي)', 'docs/publishing-quality-per-platform.md §3، docs/publishing-rule.md (تيك توك)', 'auto', 'pre_publish',
      ('package',))
def g_tt_time(c):
    line = field(c.text, 'موعد تيك توك')
    if not line:
        return FAIL, 'سطر «**موعد تيك توك:**» مش موجود — مطلوب «21:00 القاهرة (مبدئي)»'
    if '21:00' not in line:
        return FAIL, f'موعد تيك توك «{line[:40]}» مش 21:00 القاهرة'
    if 'مبدئي' not in line:
        return FAIL, 'الموعد مش مكتوب إنه مبدئي — بيتأكد من نشاط المتابعين في TikTok Studio'
    return PASS, '21:00 القاهرة، مبدئي'


@gate('TIKTOK-TAGS', 1, 'وسوم تيك توك: 5 كحد أقصى ومفيش #fyp/#foryou/#viral', 'docs/hashtag-method.md (تيك توك)، docs/publishing-quality-per-platform.md §3', 'auto', 'pre_publish',
      ('package',))
def g_tt_tags(c):
    line = field(c.text, 'الوسوم لكل منصة')
    if not line:
        return FAIL, 'سطر «**الوسوم لكل منصة:**» مش موجود'
    seg = platform_tags(line).get('تيك توك')
    if seg is None:
        return FAIL, 'جزء وسوم «تيك توك:» مش موجود في سطر الوسوم'
    e = []
    bad = [t for t in seg if t.lower() in TIKTOK_BANNED]
    if bad:
        e.append('وسوم ممنوعة على تيك توك: ' + ' '.join(bad))
    if len(seg) > 5:
        e.append(f'تيك توك {len(seg)} وسم — الحد 5 (السادس بيطلع نص عادي)')
    if len(seg) < 3:
        e.append(f'تيك توك {len(seg)} وسم — المطلوب 3 على الأقل')
    if e:
        return FAIL, ' | '.join(e)
    return PASS, f'تيك توك {len(seg)} وسم'


@gate('TIKTOK-CAPTION', 1, 'كابشن تيك توك جوّه حد التطبيق (4,000) والـAPI (2,200)، والوسوم جوّاه', 'docs/publishing-quality-per-platform.md §3 (الكابشن)', 'auto', 'pre_publish',
      ('package',))
def g_tt_cap(c):
    cap = tiktok_caption(c)
    if not cap:
        return FAIL, 'قسم «## كابشن تيك توك» مش موجود'
    if re.search(r'<[^>]*>', cap):
        return FAIL, 'الكابشن لسه فيه نص القالب (<...>) — لازم يتكتب فعلًا'
    n = len(cap)
    if n > 2200:
        return FAIL, f'كابشن تيك توك {n} حرف — الحد 2,200 لأي مسار أدوات (و4,000 في التطبيق بس)، فبنكتبه في حدود 2,200 عشان يعدّي الاتنين'
    if '#' not in cap:
        return FAIL, 'كابشن تيك توك من غير هاشتاجات — على تيك توك الوسوم جوّه الكابشن نفسه'
    return PASS, f'{n} حرف'


@gate('TIKTOK-COVER', 1, 'كفر تيك توك اتراجع على قص 3:4 والمناطق الممنوعة (400px تحت، 150px يمين)', 'docs/publishing-quality-per-platform.md §3 (الكفر)', 'auto', 'pre_publish',
      ('package',))
def g_tt_cover(c):
    line = field(c.text, 'كفر تيك توك')
    if not line:
        return FAIL, 'سطر «**كفر تيك توك:**» مش موجود — لازم يوثّق مراجعة قص 3:4 والمناطق الممنوعة'
    miss = []
    if '3:4' not in line:
        miss.append('قص البروفايل 3:4')
    if '400' not in line:
        miss.append('الحد 400px تحت')
    if '150' not in line:
        miss.append('الحد 150px يمين')
    if miss:
        return FAIL, 'سطر كفر تيك توك ناقص: ' + '، '.join(miss)
    return PASS, 'قص 3:4 والمناطق الممنوعة مسجلين'


@gate('TIKTOK-AI', 1, 'مفتاح المحتوى المولّد بالـAI على تيك توك مفعّل ومتأكد على الشاشة (More > Advanced settings، مقفول افتراضيًا)', 'docs/publishing-quality-per-platform.md §3 (التسمية)، README بند 8', 'auto', 'pre_publish',
      ('package',))
def g_tt_ai(c):
    line = field(c.text, 'علامة الـAI على تيك توك')
    if not line:
        return FAIL, 'سطر «**علامة الـAI على تيك توك:**» مش موجود'
    if re.search(r'لسه|مش اتحطت|مش متأكد|مش مفعّل|مش مفعل', line):
        return FAIL, f'السطر بيقول إن العلامة مش مفعّلة: «{line[:50]}»'
    if not re.search(r'Advanced|إعدادات متقدمة', line):
        return FAIL, 'مفيش مسار الخيار (More > Advanced settings، تحت «Content disclosure and ads») — الخيار مقفول افتراضيًا فلازم يتفتح كل مرة'
    if not re.search(r'\bON\b|اتفعّل|اتفعل|مفعّل|مفعل', line):
        return FAIL, f'مفيش إن المفتاح اتحوّل ON: «{line[:50]}»'
    if not re.search(r'الشاشة|اتأكد|اتشافت|شوفت', line):
        return FAIL, 'مفيش تأكيد على الشاشة — العلامة بتتشاف قبل Post، مش بتفترض'
    return PASS, 'المفتاح ON من More > Advanced settings ومتأكد على الشاشة'


@gate('TIKTOK-SOUND', 1, 'صوت تيك توك: الصوت اللي التطبيق حطه لوحده اتشال بـ X على شريحة الصوت قبل Next (إلا فيديو تجربة صوت الترند)', 'docs/publishing-quality-per-platform.md §3 (الصوت)', 'auto', 'pre_publish',
      ('package',))
def g_tt_sound(c):
    line = field(c.text, 'صوت تيك توك')
    if not line:
        return FAIL, 'سطر «**صوت تيك توك:**» مش موجود — مطلوب: الصوت التلقائي اتشال، أو إنه فيديو تجربة صوت الترند'
    if re.search(r'لسه|مش متأكد|مش عارف|ما اتشالش|مش اتشال', line):
        return FAIL, f'السطر مش قاطع: «{line[:60]}»'
    removed = bool(re.search(r'اتشال|اتشالش|شيلت', line)) and bool(re.search(r'\bX\b|شريحة|chip', line))
    trial = ('ترند' in line) and bool(re.search(r'تجربة|استثناء', line))
    if not (removed or trial):
        return FAIL, 'مفيش دليل إن الصوت التلقائي اتشال (X على شريحة الصوت قبل Next)، ومفيش تسجيل لصوت ترند كتجربة'
    return (PASS, 'الصوت التلقائي اتشال بـ X على شريحة الصوت') if removed else (PASS, 'فيديو تجربة صوت ترند متسجل')


@gate('TIKTOK-VISIBILITY', 1, 'ظهور تيك توك Everyone، ومتأكد على الشاشة مش مسكوت عنه', 'docs/publishing-quality-per-platform.md §3 (الظهور)', 'auto', 'pre_publish',
      ('package',))
def g_tt_vis(c):
    line = field(c.text, 'ظهور تيك توك')
    if not line:
        return FAIL, 'سطر «**ظهور تيك توك:**» مش موجود'
    if not re.search(r'Everyone|الجميع', line):
        return FAIL, f'الظهور مش Everyone: «{line[:50]}»'
    if not re.search(r'الشاشة|اتأكد|اتشافت|شوفت', line):
        return FAIL, 'مفيش تأكيد على الشاشة — الظهور بيقرأ قبل Post'
    return PASS, 'الظهور Everyone ومتأكد على الشاشة'


@gate('TIKTOK-CTA', 1, 'CTA تيك توك كلمة في الكومنتات، مش لينك في البايو', 'docs/publishing-quality-per-platform.md §3 (الـCTA)', 'auto', 'pre_publish',
      ('package',))
def g_tt_cta(c):
    cap = tiktok_caption(c)
    if not cap:
        return FAIL, 'قسم «## كابشن تيك توك» مش موجود'
    bio = [p for p in BIO_PHRASES if p in cap]
    if bio:
        return FAIL, f'كابشن تيك توك فيه إحالة للبايو («{bio[0]}») — الحساب Personal ومفيش لينك قبل 1,000 متابع'
    if not (('اكتب' in cap or 'علّق' in cap or 'قولي' in cap) and '«' in cap):
        return FAIL, 'مفيش كلمة كومنت في كابشن تيك توك — المطلوب زي: اكتب «ميزانية» وأنا أبعتهالك'
    return PASS, 'كلمة كومنت موجودة ومفيش إحالة للبايو'


@gate('VOICE-SCRIPT', 1, 'السكريبت بصيغة المشروع: بلوك صوت بفواصل [long pause] وجدول beats', 'docs/production-rules-for-character-repo.md (د) — شكل السكريبت وقواعد نص الصوت', 'auto', 'pre_publish',
      ('package', 'brief'))
def g_voice(c):
    """الشكل إلزامي: قسم «بلوك الصوت» بسطور مشاهد بينها [long pause]، وجدول beats بعمود المود.
    قائمة سطور خام أو توجيه أداء أو أرقام بعلامة أو إيموجي = FAIL (أمر صاحب الحساب 5 ديسمبر 2026)."""
    m = re.search(r'(?m)^#{1,4}\s*(?:بلوك|نص)\s*الصوت[^\n]*$', c.text)
    if not m:
        return FAIL, 'قسم «## بلوك الصوت (جاهز للـTTS)» أو «## نص الصوت (انسخه زي ما هو)» مش موجود — السكريبت مش بصيغة المشروع'
    rest = c.text[m.end():]
    nxt = re.search(r'(?m)^#{1,4}\s', rest)
    blk = rest[:nxt.start()] if nxt else rest
    # أسوار الكود وملاحظات الاقتباس مش سطور مشاهد (الأرتيفاكتس القديمة كانت بتحط النص جوه ```text)
    lines = []
    for l in blk.splitlines():
        s = l.strip()
        if s.startswith('|'):
            break          # أول جدول = نهاية النص، حتى لو مفيش عنوان بعده
        if s and not s.startswith(('```', '>')):
            lines.append(s)
    spoken = [l for l in lines if l != '[long pause]']
    body = '\n'.join(lines)   # البلوك من غير أسوار الكود وملاحظات الاقتباس
    e = []
    if len(spoken) < 3:
        e.append(f'بلوك الصوت فيه {len(spoken)} سطر منطوق — ده مش سكريبت مشاهد')
    if body.count('[long pause]') < 2:
        e.append('مفيش فواصل [long pause] بين المشاهد — دي علامة الشكل بتاعنا')
    stray = [x for x in re.findall(r'\[[^\]]+\]', body) if x != '[long pause]']
    if stray:
        e.append('إشارات مش مسموحة جوه بلوك الصوت: ' + ' '.join(sorted(set(stray))[:3]))
    if re.search(r'\d', body):
        e.append('أرقام بعلامات جوه بلوك الصوت — الأرقام بتتكتب بالكلمات')
    if re.search(r'[\U0001F300-\U0001FAFF\u2600-\u27BF]', body):
        e.append('إيموجي جوه بلوك الصوت')
    if re.search(r'(?m)^\s*[\(\（].*[\)\）]\s*$', body):
        e.append('سطر توجيه أداء بين قوسين جوه بلوك الصوت')
    # قاعدة 29 نوفمبر 2026: النص متصل، مش مقسوم لمشاهد (التقسيم داخلي للسكريبت البصري بس)
    scene_markers = [l for l in spoken
                     if re.match(r'^\s*(?:[-*•]|[\d\u0660-\u0669]+[.)-])\s', l)
                     or re.search(r'^\s*(?:مشهد|Scene)\s*[\d\u0660-\u0669:：-]', l)]
    if scene_markers:
        e.append('البلوك مقسوم مشاهد أو لستة («' + scene_markers[0][:30] + '») — النص لازم يكون متصل، والتقسيم داخلي بس')
    # قاعدة 29 نوفمبر 2026: مفيش تشكيل كامل (بيخلي ElevenLabs يقرا فصحى)
    ar = len(re.findall(r'[\u0621-\u064A]', body))
    dia = len(re.findall(r'[\u064B-\u0652\u0670]', body))
    if ar and dia / ar > 0.2:
        e.append(f'تشكيل كامل ({dia} حركة على {ar} حرف) — التشكيل بس على الكلمات اللي محتاجة نطق')
    all_lines = c.text.splitlines()
    hi = next((i for i, l in enumerate(all_lines)
               if l.strip().startswith('|') and ('المود' in l or 'موود' in l)), None)
    if hi is None:
        e.append('جدول المشاهد/الـbeats مش موجود (الأعمدة: # / نص الصوت / ملاحظة بصرية / المود)')
    else:
        rows = []
        for l in all_lines[hi + 1:]:
            s = l.strip()
            if not s.startswith('|'):
                break
            if re.match(r'^\|[-\s|]+\|$', s):
                continue
            rows.append(s)
        if len(rows) < 3:
            e.append(f'جدول المشاهد فيه {len(rows)} صف — لازم صف لكل مشهد (3 على الأقل)')
    if e:
        return FAIL, ' | '.join(e)
    return PASS, f'{len(spoken)} سطر مشهد، {body.count("[long pause]")} فاصل، وجدول beats'


@gate('SCRIPT-STANDARD', 1, 'معيار السكريبت السبعة: فكرة في كل سطر، صورة لكل سطر، مصدر لكل رقم، طول بالثواني، وحدات ذرية كاملة، كابشن سطر واحد، وحلقة مختلفة عن كل حلقة تانية', 'docs/script-standard.md، tools/script_standard.py (أمر صاحب الحساب 15 ديسمبر 2026: «خلّص المعيار وارفعه»)', 'auto', 'pre_publish',
      ('package', 'brief'))
def g_script_standard(c):
    """القواعد السبعة كتشيكات (مش صفات). نسخة واحدة في tools/script_standard.py، وscript_handoff.py
    بترفض التسليم بنفس الدالة — يعني المعيار بيتقاس على الملف اللي هيتحوّل لصوت، مش على وصف."""
    import script_standard as ss
    bad = ss.check_text(c.text, c.path)
    if bad:
        return FAIL, ' | '.join(f'[{rid}] {msg}' for rid, msg in bad[:8])
    return PASS, f'{len(ss.lines_of_voice(c.text))} سطر منطوق — القواعد السبعة عدّت'


VARIETY_AXES = ['الهوك', 'الفيجوال', 'المسار', 'الطول', 'CTA', 'الصيغة']


def axes_of(text):
    line = field(text, 'محاور التنويع')
    if not line:
        return None
    got = {}
    for part in re.split(r'\s*\|\s*', line):
        if ':' in part:
            k, v = part.split(':', 1)
            got[k.strip()] = v.strip()
    return got if all(got.get(a) for a in VARIETY_AXES) else None


@gate('VARIETY-DIFF', 1, 'التنويع: الحزمة مختلفة عن آخر حزمتين منشورتين في 3 محاور على الأقل', 'docs/variety-rule.md (أمر صاحب الحساب 5 ديسمبر 2026 06:42)', 'auto', 'pre_publish',
      ('package',))
def g_variety(c):
    """كل حزمة بتعلن محاورها الستة في سطر واحد، والبوابة بتقارنها بآخر حزمتين منشورتين (بترتيب تاريخ النشر)."""
    mine = axes_of(c.text)
    if not mine:
        return FAIL, 'سطر «**محاور التنويع:**» مش موجود أو ناقص محور — الستة كلهم مطلوبين (`docs/variety-rule.md`)'
    prev = []
    for f in sorted((ROOT / 'published').glob('*.md')):
        if f.name == 'README.md' or f.stem == c.slug:
            continue
        txt = f.read_text(encoding='utf-8')
        a = axes_of(txt)
        if a:
            prev.append((pub_date_from(txt) or '0000-00-00', f.stem, a))
    if not prev:
        return FAIL, 'مفيش ولا حزمة منشورة معلنة محاورها — التنويع مش ممكن يتأكد، والغياب = FAIL'
    for _, stem, a in sorted(prev)[-2:]:
        same = [x for x in VARIETY_AXES if a.get(x) == mine.get(x)]
        if len(same) >= 3:
            return FAIL, f'قريبة أوي من «{stem}»: {len(same)} محاور بنفس القيمة ({same}) — المسموح محورين'
    return PASS, 'مختلفة عن آخر حزمتين منشورتين في 3 محاور على الأقل'


@gate('PINNED', 1, 'تعليق مثبّت مقترح', 'docs/publishing-rule.md (بند 7)', 'auto', 'pre_publish',
      ('package',))
def g_pin(c):
    return (PASS, 'التعليق المثبّت موجود') if 'تعليق مثبّت' in c.text else (FAIL, 'تعليق مثبّت مش موجود')


@gate('WORD-MEANING', 1, 'مراجعة معاني الكلمات للغلاف/العنوان/الكابشن/الوسوم', 'docs/publishing-rule.md (بند 8 + قسم مراجعة معاني الكلمات)', 'auto', 'pre_publish',
      ('package', 'brief'))
def g_words(c):
    """مراجعة معاني الكلمات = جدول سطر لكل كلمة: الكلمة | المعنى المقصود | إزاي بتتقرأ عند الجمهور المصري.
    «قسم موجود» مش دليل؛ الدليل سطر لكل كلمة (اتقفل 5 ديسمبر 2026)."""
    seg = ''
    for head in ('مراجعة معاني الكلمات', 'معاني الكلمات', 'مراجعة معنى الكلمات', 'معنى الكلمات'):
        if head in c.text:
            seg = c.text.split(head, 1)[1]
            break
    if not seg:
        return FAIL, 'قسم «مراجعة معاني الكلمات» مش موجود — مطلوب جدول: الكلمة | المعنى المقصود | إزاي بتتقرأ عند الجمهور المصري'
    rows = []
    for ln in seg[:4000].split('\n'):
        ln = ln.strip()
        if not ln.startswith('|') or set(ln) <= set('|-: '):
            continue
        cells = [x.strip() for x in ln.strip('|').split('|')]
        if len(cells) >= 3 and all(cells[:3]) and cells[0] not in ('الكلمة', 'الكلمة/المصطلح'):
            rows.append(cells[0])
    if len(rows) < 3:
        return FAIL, f'مراجعة معاني الكلمات فيها {len(rows)} سطر مكتمل بس — المطلوب 3 كلمات على الأقل، كل واحدة بمعناها وإزاي بتتقرأ'
    return PASS, f'{len(rows)} كلمة بمعناها مكتوب: {rows[:6]}'


@gate('PACKAGE-STATE', 1, 'حالة عرض الحزمة على صاحب الحساب مكتوبة (الحزمة نفسها مش إذن)', 'docs/publishing-rule.md (الحزمة بتتعرض مرة واحدة)، docs/video-queue-system.md §0', 'auto', 'pre_publish',
      ('package',))
def g_pkgstate(c):
    if not any(k in c.text for k in ('الحزمة معتمدة', 'الحزمة اتعرضت', 'الحزمة معروضة')):
        return FAIL, 'مفيش سطر بيقول حالة عرض الحزمة على صاحب الحساب'
    return PASS, 'حالة الحزمة مكتوبة — والإذن نفسه لازم يكون في رسالته، مش في الملف'


@gate('MEASURE-HYPOTHESIS', 1, 'فرضية القياس مكتوبة (إيه اللي يعتبر نجاح)', 'docs/video-queue-system.md §2', 'auto', 'pre_publish',
      ('package',))
def g_hyp(c):
    return (PASS, 'فرضية القياس موجودة') if 'فرضية القياس' in c.text else (FAIL, 'فرضية القياس مش موجودة')


@gate('PUBLISH-STEPS', 1, 'خطوات النشر مكتوبة (T−60 + تذكيرات + فحص جودة + نشر + نقل)', 'docs/publishing-rule.md (1-5)، docs/video-queue-system.md §4', 'auto', 'pre_publish',
      ('package',))
def g_steps(c):
    seg = c.text.split('خطوات النشر', 1)[1][:1200] if 'خطوات النشر' in c.text else ''
    if not seg:
        return FAIL, 'قسم خطوات النشر مش موجود'
    miss = [k for k in ('T−60', 'T−30', 'فحص') if k not in seg]
    return (FAIL, f'ناقص: {miss}') if miss else (PASS, 'الخطوات كاملة')


# ---- 2: بعد النشر -----------------------------------------------------------
@gate('PUBLISHED-STATE', 2, 'الحالة «منشور» + تاريخ ووقت النشر + لينك كل منصة', 'docs/video-queue-system.md §4 بند 4', 'auto', 'post_publish',
      ('package',))
def g_pub(c):
    if 'منشور' not in field(c.text, 'الحالة'):
        return FAIL, 'الحالة مش «منشور»'
    links = re.findall(r'https?://\S+', c.text)
    if len(links) < 2:
        return FAIL, f'لينكات المنصات {len(links)} — المطلوب لينك لكل منصة'
    return PASS, f'{len(links)} لينك مكتوب'


@gate('MOVED-TO-PUBLISHED', 2, 'الملفين اتنقلوا لـpublished/ ومفيش نسخة في queue/', 'docs/video-queue-system.md §1، published/README.md', 'auto', 'post_publish',
      ('package',))
def g_move(c):
    if c.folder.name != 'published':
        return FAIL, f'الملف لسه في {c.folder.name}/'
    left = (ROOT / 'queue' / c.path.name).exists()
    return (FAIL, 'لسه فيه نسخة في queue/') if left else (PASS, 'في published/ وبس')


@gate('PUBLISH-LOG', 2, 'الردّ ووقت كل تذكير ونتيجة فحص الجودة ووقت النشر متسجلين', 'docs/publishing-rule.md (بند 4)، docs/video-queue-system.md §4 بند 5', 'auto', 'post_publish',
      ('package',))
def g_log(c):
    d = pub_date(c)
    if d and d < GATE_EPOCH:
        return NA, f'اتنشر {d} قبل ما البوابة دي تتولد ({GATE_EPOCH}) — سجل ما بعد النشر مكنش مطالب بيه وقتها'
    seg = c.text.split('سجل', 1)[1][:1500] if 'سجل' in c.text else ''
    if not seg:
        return FAIL, 'قسم السجل مش موجود'
    miss = [k for k in ('فحص', 'تذكير') if k not in seg]
    return (FAIL, f'السجل ناقص: {miss}') if miss else (PASS, 'السجل فيه التذكيرات وفحص الجودة')


def pub_date_from(text):
    for lab in ('تاريخ النشر', 'وقت النشر'):
        m = re.search(r'(\d{4}-\d{2}-\d{2})', field(text, lab))
        if m:
            return m.group(1)
    m = re.search(r'(\d{4}-\d{2}-\d{2})', field(text, 'الحالة'))
    return m.group(1) if m else ''


def pub_date(c):
    return pub_date_from(c.text)


@gate('POST-PUBLISH-CHECKS', 2, 'فحص ما بعد النشر من موبايل حقيقي على المنصتين', 'docs/export-and-post-publish-checks.md §2', 'review', 'post_publish',
      ('package',))
def g_post(c):
    d = pub_date(c)
    if d and d < GATE_EPOCH:
        return NA, f'اتنشر {d} قبل ما البوابة دي تتولد ({GATE_EPOCH}) — الأرشيف مايتحاكمش على بوابة أحدث منه، ودليل مش مسجل مش هنختلقه'
    return review(c, 'POST-PUBLISH-CHECKS')


LIVE_QUALITY_KEYS = ('حدة', 'صوت', 'غلاف', 'أول فريم')


@gate('LIVE-QUALITY', 2, 'جودة النشر على كل منصة بعتبات أرقام (1080×1920 و60fps، SSIM ≥ 0.95، مفيش قمة عند 0 dBFS، غلاف مش مقصوص، أول فريم مش أسود) — وأي FAIL تحذير لصاحب الحساب والنشر مستني كلمته', 'docs/export-and-post-publish-checks.md §2 (جدول العتبات)، docs/publishing-quality-per-platform.md', 'auto', 'post_publish',
      ('package',))
def g_live_quality(c):
    """أمره 5 ديسمبر 2026: «اهم حاجه الجوده بتاعت النشر تبقا مرضيه ف كل المنصات» + «نتيجة الفشل دي تبقا
    معقوله ويديني تحذير قبل ما يوقف نشرها خالص» + «ظبطها انت باحترافيه».
    FAIL هنا معناه عيب بيتشاف بعينه، وبيرجع WARN (تحذير + استنى قراره) مش FAIL بيوقف لوحده.
    الـFAIL في البوابة محجوز لنقص التسجيل: سطر ناقص أو منصة أو بند مش مسجل."""
    d = pub_date(c)
    if d and d < GATE_EPOCH:
        return NA, f'اتنشر {d} قبل ما البوابة دي تتولد ({GATE_EPOCH}) — الأرشيف مايتحاكمش على بوابة أحدث منه'
    line = field(c.text, 'فحص الجودة على المنصات')
    if not line:
        return FAIL, 'سطر «**فحص الجودة على المنصات:**» مش موجود — لازم نتيجة لكل منصة بعد النشر (حدة/صوت/غلاف/أول فريم)'
    plats = [p for p in ('يوتيوب', 'إنستجرام', 'تيك توك') if p in field(c.text, 'المنصات')]
    if not plats:
        plats = [p for p in ('يوتيوب', 'إنستجرام', 'تيك توك') if p in line]
    if not plats:
        return FAIL, 'مش عارف منصات الحزمة — سطر «**المنصات:**» لازم يتكتب'
    marks = list(re.finditer(r'(يوتيوب|إنستجرام|تيك توك)\s*:', line))
    segs = {}
    for i, m in enumerate(marks):
        end_i = marks[i + 1].start() if i + 1 < len(marks) else len(line)
        segs[m.group(1)] = line[m.end():end_i]
    missing, warns = [], []
    for p in plats:
        seg = segs.get(p)
        if seg is None:
            missing.append(f'{p}: مفيش نتيجة مسجلة')
            continue
        for k in LIVE_QUALITY_KEYS:
            m = re.search(re.escape(k) + r'[^|]*?(PASS|NOTE|FAIL)', seg)
            if not m:
                missing.append(f'{p}: {k} مش مسجل (PASS/NOTE/FAIL)')
            elif m.group(1) == 'FAIL':
                why = re.search(re.escape(k) + r'[^|]*?FAIL\s*\(([^)]*)\)', seg)
                warns.append(f'{p} — {k}' + (f' ({why.group(1)})' if why else ''))
    if missing:
        return FAIL, ' | '.join(missing)[:400] + ' — التسجيل ناقص، والحزمة مش بتتسجل خلصت من غير نتيجة لكل منصة'
    if warns:
        ev = field(c.text, 'دليل الفشل')
        if not ev:
            return FAIL, 'تحذير FAIL من غير دليل: لازم سطر «**دليل الفشل:**» فيه فريم العيب من البوست الحيّ + نسخة الملف اللي هينزل (ممنوع تحذير بالكلام لوحده)'
        frames = [x for x in re.findall(r'[\w./-]+\.png', ev) if (ROOT / x).exists()]
        files = [x for x in re.findall(r'[\w./-]+\.mp4', ev) if (ROOT / x).exists()]
        if not frames:
            return FAIL, f'دليل الفشل مفيهوش فريم موجود (.png): «{ev[:120]}»'
        if not files:
            return FAIL, f'دليل الفشل مفيهوش نسخة موجودة من الملف اللي هينزل (.mp4): «{ev[:120]}»'
        rest = c.text.replace(ev, '')
        if files[0] not in rest:
            return FAIL, f'نسخة الملف في الدليل («{files[0]}») مش هي الملف اللي في الحزمة — الدليل لازم يكون نفس الملف اللي هينزل'
        dec = field(c.text, 'قرار صاحب الحساب على الفشل')
        if not dec:
            return WARN, ('تحذير لصاحب الحساب قبل أي وقف للنشر: ' + '؛ '.join(warns)[:260] +
                          f' — الدليل: {frames[0]} + {files[0]} — النشر مستني كلمته (كمّل / وقف)، ومفيش وقف من عندنا')
        return PASS, f'FAIL مسجل مع دليله ({frames[0]} + {files[0]}) وقراره: ' + dec[:120]
    return PASS, 'كل المنصات عدّت العتبات: ' + '، '.join(plats)


@gate('STATS-SECTION', 2, 'قسم للفيديو في docs/video-stats.md فيه يوم وساعة النشر', 'docs/stats-tracking.md §3 (تعلّم المواعيد)', 'auto', 'post_publish',
      ('package',))
def g_stats(c):
    p = ROOT / 'docs' / 'video-stats.md'
    if not p.exists():
        return FAIL, 'docs/video-stats.md مش موجود'
    t = p.read_text(encoding='utf-8')
    key = (field(c.text, 'سجل الإحصائيات').split() or [c.slug])[0]
    if key not in t:
        return FAIL, f'«{key}» مش في docs/video-stats.md (المفتاح من سطر «سجل الإحصائيات»، وإلا الـslug)'
    return PASS, f'قسم «{key}» موجود في سجل الإحصائيات'


# ---- 3: البريف --------------------------------------------------------------
@gate('BRIEF-HEAD', 3, 'البريف فيه: الرقم/slug، التاريخ، المسار، حالة الموافقة على الفكرة', 'docs/video-brief-template.md (رأس القالب)', 'auto', 'pre_publish',
      ('brief',))
def g_bhead(c):
    miss = [k for k in ('الرقم/slug', 'التاريخ', 'المسار', 'حالة الموافقة') if k not in c.text]
    return (FAIL, f'ناقص في رأس البريف: {miss}') if miss else (PASS, 'الرأس كامل')


@gate('BRIEF-SECTIONS', 3, 'التسعة أقسام موجودة، ومنهم «إيه اللي هيستعمله بكرة؟»', 'docs/video-brief-template.md (أقسام 1-9)', 'auto', 'pre_publish',
      ('brief',))
def g_bsect(c):
    heads = ['1. الموضوع والمشاهد', '2. الزاوية', '3. المصادر الرسمية', '4. الدليل من الترند',
             '5. فكرة الهوك', '6. مراجعة معنى الكلمات', '7. المنصات والموعد', '8. قيود للإنتاج', '9. المطلوب إرجاعه']
    miss = [h for h in heads if h not in c.text]
    if miss:
        return FAIL, f'أقسام ناقصة: {miss}'
    if 'هيستعمله بكرة' not in c.text:
        return FAIL, 'سؤال «إيه اللي هيستعمله بكرة؟» مش موجود (الفكرة اللي مالهاش إجابة برة الخط)'
    return PASS, 'التسعة أقسام + سؤال الجمهور'


@gate('BRIEF-SOURCES', 3, 'جدول المصادر الرسمية فيه لينكات على الأقل', 'docs/video-brief-template.md (قسم 3)، docs/content-rule.md', 'auto', 'pre_publish',
      ('brief',))
def g_bsrc(c):
    seg = c.text.split('3. المصادر الرسمية', 1)[1][:1200] if '3. المصادر الرسمية' in c.text else ''
    links = re.findall(r'https?://\S+', seg)
    return (PASS, f'{len(links)} مصدر') if links else (FAIL, 'مفيش ولا لينك مصدر في قسم المصادر')


@gate('BRIEF-HOOK', 3, 'فكرة الهوك مكتوبة (أول ثانية، من غير «أهلاً»)', 'docs/video-brief-template.md (قسم 5)', 'auto', 'pre_publish',
      ('brief',))
def g_bhook(c):
    seg = c.text.split('5. فكرة الهوك', 1)[1][:600] if '5. فكرة الهوك' in c.text else ''
    return (PASS, 'الهوك موجود') if seg.strip() else (FAIL, 'قسم فكرة الهوك فاضي')


# ---- 4: مسح الترند ----------------------------------------------------------
@gate('SCAN-DATE', 4, 'ملف المسح بتاريخه في trends/ وفيه أقسام لكل منصة', 'docs/ROUTINES.md §2، README بند 10', 'auto', 'pre_publish',
      ('scan',))
def g_sdate(c):
    """تاريخ في الاسم مش كفاية: الملف نفسه لازم يكون بتاريخه وجواه عنوان لكل منصة، وكل منصة فيها دليل."""
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', c.slug):
        return FAIL, f'اسم الملف «{c.slug}» مش تاريخ YYYY-MM-DD'
    y, m, d = c.slug.split('-')
    ar = f'{int(d)} {AR_MONTHS.get(m, m)} {y}'
    if c.slug not in c.text and ar not in c.text:
        return FAIL, f'تاريخ المسح {c.slug} مش مكتوب جوه الملف (لا بالصيغة الرقمية ولا «{ar}») — الاسم لوحده مش دليل'
    plats = ('يوتيوب', 'إنستجرام', 'تيك توك', 'فيسبوك')
    per = {}
    for block in re.split(r'(?m)^#{1,4}\s*', c.text)[1:]:
        title, _, body = block.partition('\n')
        if any(k in title for k in plats):
            per[title.strip()] = body.strip()
    if len(per) < 2:
        return FAIL, f'أقسام منصات بعناوين: {sorted(per)} — المطلوب عنوان لكل منصة (2 على الأقل)'
    thin = [t for t, b in per.items() if not re.search(r'https?://|\d', b)]
    if thin:
        return FAIL, f'أقسام منصات مفيهاش أي لينك ولا رقم (يعني مفيش دليل مسح): {thin}'
    return PASS, f'التاريخ {c.slug} مكتوب جوه الملف، {len(per)} منصة بعنوان ودليل: {sorted(per)}'


@gate('SCAN-ANGLES', 4, 'لكل ترند زاوية أصلية من عندنا (الترند إشارة موضوع بس)', 'docs/ROUTINES.md §2، docs/trend-scan-method.md', 'auto', 'pre_publish',
      ('scan',))
def g_sangle(c):
    return (PASS, 'الزوايا مكتوبة') if any(k in c.text for k in ('زاوية', 'الزاوية')) else (FAIL, 'مفيش زاوية أصلية لأي ترند')


@gate('SCAN-SOURCES', 4, 'كل ترند بمصدر/لينك', 'docs/content-rule.md (كل ادعاء بمصدر)', 'auto', 'pre_publish',
      ('scan',))
def g_ssrc(c):
    links = re.findall(r'https?://\S+', c.text)
    return (PASS, f'{len(links)} لينك') if links else (FAIL, 'مفيش لينكات مصادر في المسح')


# ---- 5: الإحصائيات ----------------------------------------------------------
@gate('STATS-READS', 5, 'قراءات مسجلة بتاريخ ومنصة، والناقص «مش متاح» مش تخمين', 'docs/stats-tracking.md §3 و§4', 'auto', 'pre_publish',
      ('stats',))
def g_statsreads(c):
    if 'مش متاح' not in c.text and not re.search(r'\|\s*\d', c.text):
        return FAIL, 'مفيش أرقام ولا «مش متاح» — يعني مفيش قراءات مسجلة'
    return PASS, 'القراءات مسجلة'


def stamp_read():
    out = ROOT / 'out' / 'review.json'
    out.parent.mkdir(exist_ok=True)
    ev = json.loads(out.read_text()) if out.exists() else {}
    ev['RULES-READ'] = {'by': 'agent', 'when': __import__('time').strftime('%Y-%m-%d %H:%M:%S'),
                        'evidence': 'read ' + ', '.join(f for f in RULE_FILES if (ROOT / f).exists()),
                        'hashes': {f: sha(ROOT / f) for f in RULE_FILES if (ROOT / f).exists()}}
    out.write_text(json.dumps(ev, indent=1, ensure_ascii=False))
    print('stamped RULES-READ:', len(ev['RULES-READ']['hashes']), 'files')


def run_gate(g, c):
    """بوابة بتوقع باستثناء أو بترجع حاجة غريبة = FAIL بسبب مكتوب. مفيش بوابة بتختفي من غير ما حد يعرف."""
    try:
        res = g['fn'](c)
    except Exception as ex:
        import traceback
        tail = ' / '.join(x.strip() for x in traceback.format_exc().strip().split('\n')[-3:])
        return FAIL, f'البوابة وقعت باستثناء ({type(ex).__name__}: {ex}) — ده FAIL مش تخطي | {tail}'[:500]
    if not (isinstance(res, tuple) and len(res) == 2 and res[0] in (PASS, FAIL, NA, WARN)):
        return FAIL, f'البوابة رجّعت نتيجة مش معروفة ({res!r}) — ده FAIL'
    return res


def run(unit, stage='pre_publish'):
    try:
        c = Ctx(unit, stage)
    except Exception as ex:
        print(f'unit: {unit} — مش قادر أفتح الوحدة: {type(ex).__name__}: {ex}')
        return 1
    print(f'unit: {c.rel}  type={c.type}  stage={stage}')
    fails = warns = 0
    for g in GATES:
        if c.type not in g['types']:
            res, why = NA, f'البوابة مش على نوع الوحدة ({c.type})'
        elif g['stage'] not in ('both', stage):
            res, why = NA, f'مرحلة تانية ({g["stage"]})'
        else:
            res, why = run_gate(g, c)
        fails += res == FAIL
        warns += res == WARN
        print(f'  [{res:4}] {g["id"]:20} {g["title"][:52]}')
        print(f'         ← {why}')
    print(f'\n{len(GATES)} بوابة: {fails} FAIL، {warns} WARN — ' + ('عدّى' if not fails else 'مش هيمشي كده'))
    if warns:
        print('WARN = وضع التقرير: مابيوقّفش لسه، بس كان هيبقى FAIL لو ENFORCE_TASK_RULES = True')
    return 1 if fails else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('unit', nargs='?')
    ap.add_argument('--stage', choices=['pre_publish', 'post_publish'], default='pre_publish')
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--stamp-read', action='store_true')
    a = ap.parse_args()
    if a.stamp_read:
        return stamp_read()
    if a.list:
        print(f"{'id':22} {'stage':13} {'mode':7} {'step':5} title")
        for g in GATES:
            print(f"{g['id']:22} {g['stage']:13} {g['mode']:7} {g['step']:<5} {g['title']}")
        return None
    if not a.unit:
        ap.error('محتاج مسار الوحدة، مثال: queue/ai-day1.md')
    sys.exit(run(a.unit, a.stage))


if __name__ == '__main__':
    main()
