#!/usr/bin/env python3
"""حارس الفئات الممنوعة: بيفشل البناء قبل ما أي حاجة ممنوعة تدخل الريبو.

  python3 tools/ci_forbidden.py     # exit 1 لو فيه أي FAIL

بيشتغل على الشجرة المرحّلة بس (`git ls-files`)، يعني اللي في CI هو نفسه اللي بيتفحص هنا.

فئات الريبو:
  SCRIPT-PER-VIDEO  سكريبت فيديو جديد في scripts/، أو تعديل على سكريبت أرشيفي (الهاش اتغيّر)، أو ملف أرشيفي اتشال.
                    المسموح هو اللي في tools/ci_scripts_allowlist.json بهاشه بالظبط. scripts/README.md مستثنى (توثيق مش سكريبت).
  SECRET            مفتاح أو توكن أو ملف اعتماد، بالاسم أو بالمحتوى.
  LICENSED-ASSET    خط أو صوت أو ملف تصميم أو أرشيف أو ميديا برة الأماكن المسموحة، أو ملف أكبر من الحد.
  INDEX-BROKEN      فهرس القواعد مش متزامن (UNREGISTERED / STALE / DANGLING).
  UNIT-ORPHAN       وحدة شغل مفيش أي ملف بيتكلم عنها، أو حزمة منشورة مش في السجل/الإحصائيات.

فئات النشر (من PUBLISH_EPOCH ورايح، واللي قبله N/A بسبب مكتوب زي بقية بوابات الريبو):
  PUBLISH-AI-LABEL  تسمية المحتوى المولّد بالـAI مكتوبة لكل منصة في الحزمة — المصدر: README بند 8 + docs/publishing-rule.md.
  PUBLISH-COVERS    الغلافين موجودين بالمقاسين الحقيقيين (1080×1920 و1080×1350)، والكراكتر كامل فيهم مفحوص بتاريخه
                    — المصدر: docs/publishing-rule.md (حزمة النشر بند 1)، والبوابة COVER-TWO للحزم في queue/.
  QUEUE-ORPHAN      ملف ميديا في queue/ مش تابع لأي حزمة (فيديو اتشال وساب ملفاته)، أو حزمة معلّمة «اتشالت» لسه في الطابور
                    — المصدر: docs/video-queue-system.md §1.
  QUEUE-UNAPPROVED  حزمة في queue/ من غير سطر موافقة بتاريخه — المصدر: docs/video-queue-system.md §2 وdocs/video-brief-template.md.

سبب وجود الملف: أمر صاحب الحساب 7 ديسمبر 2026 (23:20 و23:22) — البوابات والـpreflight لازم يشتغلوا في GitHub Actions
عشان أي حاجة ممنوعة ما تعديش، والحارس نفسه لازم يبان فاشل لما نكسر حاجة بالعمد.
"""
import hashlib
import json
import re
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SELF = 'tools/ci_forbidden.py'
ALLOWLIST = ROOT / 'tools' / 'ci_scripts_allowlist.json'
SIZE_LIMIT = 30 * 1024 * 1024  # 30 ميجا: أكبر ملف في الريبو 23.8 ميجا (ماستر منشور)
MEDIA_PREFIX = ('published/', 'study/videos/', 'queue/', 'reference/videos/')
PUBLISH_EPOCH = '2026-12-08'  # بوابات النشر الجديدة بتحكم من التاريخ ده ورايح، والأرشيف بيتحاكمش على بوابة أحدث منه

FONTS = {'ttf', 'otf', 'woff', 'woff2', 'eot'}
AUDIO = {'mp3', 'wav', 'aiff', 'aif', 'flac', 'm4a', 'ogg', 'opus'}
DESIGN = {'psd', 'ai', 'indd', 'sketch', 'fig', 'xcf', 'eps'}
ARCHIVE = {'zip', 'rar', '7z', 'tar', 'gz', 'tgz', 'bz2', 'xz', 'dmg', 'pkg', 'exe', 'msi', 'apk', 'ipa'}
MEDIA = {'mp4', 'mov', 'm4v', 'webm', 'mkv', 'avi', 'png', 'jpg', 'jpeg', 'webp', 'gif', 'heic', 'tif', 'tiff', 'bmp'}

NAME_PATTERNS = [
    (re.compile(r'(^|/)\.env(\..*)?$'), '.env'),
    (re.compile(r'\.(pem|key|p12|pfx|jks|keystore|ppk)$', re.I), 'ملف مفتاح'),
    (re.compile(r'(^|/)id_(rsa|dsa|ecdsa|ed25519)(\.pub)?$'), 'مفتاح SSH'),
    (re.compile(r'(^|/)(credentials|secrets?)\.(json|ya?ml|txt|ini)$', re.I), 'ملف اعتماد'),
    (re.compile(r'(^|/)\.(netrc|npmrc|pypirc)$'), 'ملف اعتماد'),
]

# الأنماط دي نفسها مكتوبة هنا، فالملف ده مستثنى من فحص المحتوى (سطر SELF فوق).
CONTENT_PATTERNS = [
    (re.compile(r'-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----'), 'مفتاح خاص'),
    (re.compile(r'\bgh[pousr]_[A-Za-z0-9]{20,}'), 'GitHub token'),
    (re.compile(r'\bgithub_pat_[A-Za-z0-9_]{20,}'), 'GitHub PAT'),
    (re.compile(r'\bsk-[A-Za-z0-9]{20,}'), 'API key'),
    (re.compile(r'\bxox[baprs]-[A-Za-z0-9-]{10,}'), 'Slack token'),
    (re.compile(r'\bAKIA[0-9A-Z]{16}\b'), 'AWS access key'),
    (re.compile(r'\bAIza[0-9A-Za-z_\-]{30,}'), 'Google API key'),
    (re.compile(r'\b\d{6,}:[A-Za-z0-9_\-]{30,}\b'), 'bot token'),
]

ON_WORDS = ('ON', 'مفعّل', 'مفعل', 'اتفعّل', 'اتفعل', 'اتعلمت', 'اتحطت')
FAILS = []
NOTES = []


def fail(cid, msg):
    FAILS.append((cid, msg))


def note(msg):
    NOTES.append(msg)


def tracked():
    out = subprocess.run(['git', 'ls-files', '-z'], cwd=ROOT, capture_output=True)
    if out.returncode != 0:
        print('مش قادر أقرا git ls-files — الحارس لازم يشتغل جوه مستودع git')
        sys.exit(2)
    return [p for p in out.stdout.decode('utf-8', 'replace').split('\0') if p]


def is_text(path):
    try:
        head = (ROOT / path).open('rb').read(8192)
    except OSError:
        return False
    return b'\0' not in head


def sha256(path):
    h = hashlib.sha256()
    with (ROOT / path).open('rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def png_size(path):
    try:
        head = (ROOT / path).open('rb').read(24)
    except OSError:
        return None
    if len(head) < 24 or head[:8] != b'\x89PNG\r\n\x1a\n':
        return None
    return struct.unpack('>II', head[16:24])


def check_scripts(files):
    allowed = json.loads(ALLOWLIST.read_text(encoding='utf-8')) if ALLOWLIST.exists() else {}
    seen = set()
    for f in files:
        if not f.startswith('scripts/') or f.endswith('/README.md'):
            continue
        seen.add(f)
        if f not in allowed:
            fail('SCRIPT-PER-VIDEO', f'{f}: سكريبت فيديو مش في القايمة المسموحة — ملفات الفيديو مش بتطلع للريبو')
        elif sha256(f) != allowed[f]:
            fail('SCRIPT-PER-VIDEO', f'{f}: سكريبت أرشيفي اتعدّل (الهاش اتغيّر) — الأرشيف بيتفضل زي ما هو')
    for f in sorted(set(allowed) - seen):
        fail('SCRIPT-PER-VIDEO', f'{f}: سكريبت أرشيفي اتشال من الريبو — مفيش مسح')


def check_secrets(files):
    for f in files:
        for pat, what in NAME_PATTERNS:
            if pat.search(f):
                fail('SECRET', f'{f}: اسم ملف {what}')
                break
        if f == SELF or not is_text(f):
            continue
        try:
            text = (ROOT / f).read_text(encoding='utf-8', errors='ignore')
        except OSError:
            continue
        for pat, what in CONTENT_PATTERNS:
            m = pat.search(text)
            if m:
                line = text[:m.start()].count('\n') + 1
                fail('SECRET', f'{f}:{line}: {what} مكتوب جوه الملف')


def check_assets(files):
    for f in files:
        ext = f.rsplit('.', 1)[-1].lower() if '.' in f.rsplit('/', 1)[-1] else ''
        if ext in FONTS:
            fail('LICENSED-ASSET', f'{f}: ملف خط — الخطوط بترخيص، مش بتتحفظ في الريبو')
        elif ext in AUDIO:
            fail('LICENSED-ASSET', f'{f}: ملف صوت — الموسيقى والأصوات بترخيص')
        elif ext in DESIGN:
            fail('LICENSED-ASSET', f'{f}: ملف تصميم/أصل مصدري')
        elif ext in ARCHIVE:
            fail('LICENSED-ASSET', f'{f}: أرشيف أو مثبّت')
        elif ext in MEDIA and not f.startswith(MEDIA_PREFIX):
            fail('LICENSED-ASSET', f'{f}: ميديا برة الأماكن المسموحة ({", ".join(MEDIA_PREFIX)})')
        try:
            size = (ROOT / f).stat().st_size
        except OSError:
            continue
        if size > SIZE_LIMIT:
            fail('LICENSED-ASSET', f'{f}: {size // (1024 * 1024)} ميجا — أكبر من الحد ({SIZE_LIMIT // (1024 * 1024)} ميجا)')


def check_index():
    tool = ROOT / 'tools' / 'rules_index_check.py'
    p = subprocess.run([sys.executable, str(tool), '--strict'], cwd=ROOT, capture_output=True, text=True)
    out = p.stdout + p.stderr
    for label in ('UNREGISTERED', 'STALE', 'DANGLING'):
        m = re.search(label + r'\s+(\d+)', out)
        if m and int(m.group(1)):
            fail('INDEX-BROKEN', f'فهرس القواعد: {label} = {m.group(1)}')
    if p.returncode != 0 and not any(c == 'INDEX-BROKEN' for c, _ in FAILS):
        fail('INDEX-BROKEN', 'rules_index_check --strict رجع فشل')


def unit_files(files):
    units = [f for f in files
             if (f.startswith(('published/', 'queue/', 'trends/')) and f.endswith('.md') and not f.endswith('README.md'))]
    if 'docs/video-stats.md' in files:
        units.append('docs/video-stats.md')
    return sorted(units)


def check_units(files):
    md = [f for f in files if f.endswith('.md')]
    texts = {}
    for f in md:
        try:
            texts[f] = (ROOT / f).read_text(encoding='utf-8', errors='ignore')
        except OSError:
            texts[f] = ''
    register = texts.get('docs/publication-register.md', '')
    stats = texts.get('docs/video-stats.md', '')
    for u in unit_files(files):
        stem = u.rsplit('/', 1)[-1][:-3]
        refs = [f for f in md if f not in (u, 'docs/RULES_INDEX.md') and (u in texts[f] or stem in texts[f])]
        if not refs:
            fail('UNIT-ORPHAN', f'{u}: مفيش أي ملف بيتكلم عن الوحدة دي')
        if u.startswith('published/'):
            if stem not in register:
                fail('UNIT-ORPHAN', f'{u}: مش في docs/publication-register.md')
            if stem not in stats:
                fail('UNIT-ORPHAN', f'{u}: مش في docs/video-stats.md')


# ---- جانب النشر -------------------------------------------------------------

def packages(files):
    return [f for f in files if f.startswith(('queue/', 'published/')) and f.endswith('.md') and not f.endswith('README.md')]


def field(text, label):
    m = re.search(r'\*\*' + re.escape(label) + r'[^*]*\*\*[:\s]*(.*)', text)
    return m.group(1).strip() if m else ''


def pub_date(text):
    for lab in ('تاريخ النشر', 'وقت النشر'):
        m = re.search(r'(\d{4}-\d{2}-\d{2})', field(text, lab))
        if m:
            return m.group(1)
    m = re.search(r'(\d{4}-\d{2}-\d{2})', field(text, 'الحالة'))
    return m.group(1) if m else ''


def in_scope(path, text):
    """الحزمة في الطابور دايمًا في النطاق (لسه هتتنشر)، والمنشورة من PUBLISH_EPOCH ورايح بس."""
    if path.startswith('queue/'):
        return True
    d = pub_date(text)
    if not d:
        return True  # حزمة منشورة من غير تاريخ = الحالة نفسها فيها FAIL في repo_check، وهنا بنحاكمها
    return d >= PUBLISH_EPOCH


def check_publish(files):
    pkg = packages(files)
    skipped = []
    for f in pkg:
        try:
            text = (ROOT / f).read_text(encoding='utf-8', errors='ignore')
        except OSError:
            continue
        if not in_scope(f, text):
            skipped.append(f)
            continue
        stem = f.rsplit('/', 1)[-1][:-3]
        folder = f.rsplit('/', 1)[0]

        # التسمية: سطر/قسم «علامة الـAI» بيغطي كل منصة بتنشر عليها الحزمة
        ai = re.search(r'علامة[^\n]{0,20}AI|AI label|تسمية[^\n]{0,20}AI', text)
        if not ai:
            fail('PUBLISH-AI-LABEL', f'{f}: مفيش سطر «علامة الـAI» — README بند 8 بيلزم التسمية على كل منصة')
        else:
            seg = text[ai.start(): ai.start() + 900]
            if 'إنستجرام' not in seg and 'Instagram' not in seg:
                fail('PUBLISH-AI-LABEL', f'{f}: التسمية مش مكتوبة لإنستجرام — README بند 8')
            if 'يوتيوب' not in seg and 'YouTube' not in seg:
                fail('PUBLISH-AI-LABEL', f'{f}: التسمية مش مكتوبة ليوتيوب — README بند 8')
            if not any(w in seg for w in ON_WORDS):
                fail('PUBLISH-AI-LABEL', f'{f}: مفيش إن التسمية اتفعّلت فعليًا (ON/اتفعّلت) — README بند 8')

        # الغلافين: الملفين موجودين بالمقاس الحقيقي + الكراكتر كامل مفحوص بتاريخه
        covers = {name: f'{folder}/{stem}-cover-{name}.png' for name in ('1080x1920', '1080x1350')}
        for want, path in covers.items():
            if path not in files:
                fail('PUBLISH-COVERS', f'{path}: ملف الغلاف مش موجود — docs/publishing-rule.md (حزمة النشر بند 1)')
                continue
            size = png_size(path)
            expect = tuple(int(x) for x in want.split('x'))
            if size and size != expect:
                fail('PUBLISH-COVERS', f'{path}: المقاس الحقيقي {size[0]}×{size[1]} مش {want} — docs/publishing-rule.md')
        if not re.search(r'الكراكتر\s*(كامل|مش متقطع|مش مقصوص)', text):
            fail('PUBLISH-COVERS', f'{f}: مفيش سطر إن الكراكتر كامل في الغلافين (فحص بعين بتاريخه) — docs/publishing-rule.md')

        # الطابور: موافقة مكتوبة بتاريخها
        if f.startswith('queue/'):
            appr = re.search(r'(معتمد|الموافقة)[^\n]*', text)
            if not appr or not re.search(r'\d{4}-\d{2}-\d{2}', appr.group(0)):
                fail('QUEUE-UNAPPROVED', f'{f}: مفيش سطر موافقة بتاريخه — docs/video-queue-system.md §2')
            if re.search(r'اتشال|اتشالت|superseded|متجاوَز', text):
                fail('QUEUE-ORPHAN', f'{f}: حزمة معلّمة إنها اتشالت ولسه في queue/ — docs/video-queue-system.md §1')
    if skipped:
        note(f'حزم قبل {PUBLISH_EPOCH} (N/A بسبب مكتوب): {len(skipped)}')


def check_queue_files(files):
    """كل ملف ميديا في queue/ لازم يكون تابع لحزمة md — فيديو اتشال مايسيبش ملفاته."""
    qmd = [f for f in files if f.startswith('queue/') and f.endswith('.md')]
    texts = {f: (ROOT / f).read_text(encoding='utf-8', errors='ignore') for f in qmd}
    for f in files:
        if not f.startswith('queue/') or f.endswith('.md'):
            continue
        if f.rsplit('.', 1)[-1].lower() not in MEDIA:
            continue
        if not any(f in t or f.rsplit('/', 1)[-1] in t for t in texts.values()):
            fail('QUEUE-ORPHAN', f'{f}: ملف ميديا في queue/ مش تابع لأي حزمة — docs/video-queue-system.md §1')


def main():
    files = tracked()
    check_scripts(files)
    check_secrets(files)
    check_assets(files)
    check_index()
    check_units(files)
    check_publish(files)
    check_queue_files(files)

    print('== حارس الفئات الممنوعة')
    print(f'  ملفات مرحّلة: {len(files)} | وحدات: {len(unit_files(files))} | حزم: {len(packages(files))}')
    for n in NOTES:
        print(f'  - {n}')
    if not FAILS:
        print('  كله تمام: مفيش FAIL')
        return 0
    for cid, msg in FAILS:
        print(f'  [FAIL] {cid}: {msg}')
    print(f'\n{len(FAILS)} FAIL')
    return 1


if __name__ == '__main__':
    sys.exit(main())
