#!/usr/bin/env python3
"""فحص المشروع كله مرة واحدة: الحالة ضد الواقع، والروابط الميتة، وكل وحدة بتعدّي بواباتها.

  python3 tools/repo_check.py            # exit 1 لو فيه أي FAIL
  python3 tools/repo_check.py --units    # زوّد تشغيل preflight على كل وحدة (بطيء شوية)

اللي بيتفحص:
  QUEUE-STATE      مفيش حزمة في queue/ حالتها «منشور»، ومفيش slug في المكانين.
  PUBLISHED-STATE  كل حزمة في published/ حالتها «منشور» + تاريخ نشر + لينكين + قسم في سجل الإحصائيات.
  MEDIA            مفيش ملف mp4/png يتيم، وكل حزمة منشورة ملفاتها موجودة أو غيابها مكتوب بتاريخه وسببه.
  REGISTER-SYNC    docs/publication-register.md والحزم في published/ متطابقين في الاتجاهين.
  DEAD-PATHS       أي مسار ملف مكتوب بين backticks في أي md لازم يكون موجود.
  RULES-INDEX      tools/rules_index_check.py --strict يعدّي (مفيش UNREGISTERED/STALE/DANGLING).
  UNITS            (بـ--units) preflight على كل وحدة شغل، وكلها لازم تخرج 0.
  UNIT-ORPHAN      (بـ--units) مفيش out/rules_used_*.json لوحدة مش موجودة.

وبيطبع قسم تقرير (مش بوابة): عمر آخر مسح ترند، والحالات المسجلة كـ«نزل من غير تسجيل كامل».
"""
import re, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAILS = []
NOTES = []

# مسارات بتشاور على مشروع تاني أو على أرشيف خارجي — مش بتتفحص هنا
ALLOW = {'AGENTS.md', 'docs/FPS.md', 'CONFIG_REFERENCE.md'}
SKIP_PREFIX = ('m7d-character/', 'projects/', 'engine/', 'out/', '~/', '/')


def fail(cid, msg):
    FAILS.append((cid, msg))


def md_files():
    out = []
    for pat in ('*.md', 'docs/*.md', 'published/*.md', 'queue/*.md', 'trends/*.md', 'trends/archive/*.md',
                'ideas/*.md', 'reference/*.md', 'reference/videos/*.md', 'plan/*.md', 'scripts/*.md', 'skills/*.md', 'skills/*/*.md'):
        out += sorted(ROOT.glob(pat))
    return sorted(set(out))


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


def packages():
    return [p for p in sorted((ROOT / 'published').glob('*.md')) if p.name != 'README.md']


def check_queue():
    q = sorted((ROOT / 'queue').glob('*.md'))
    pub = {p.stem for p in packages()}
    for f in q:
        t = f.read_text(encoding='utf-8')
        st = field(t, 'الحالة')
        if st.startswith('منشور'):
            fail('QUEUE-STATE', f'{f.name}: حالتها «منشور» وهي لسه في queue/ — لازم تتنقل published/')
        elif not any(st.startswith(x) for x in ('جاهز', 'مجدول', 'متأجل')):
            fail('QUEUE-STATE', f'{f.name}: الحالة «{st[:40]}» مش من الأربعة')
        if f.stem in pub:
            fail('QUEUE-STATE', f'{f.stem}: موجود في queue/ وpublished/ — نسختين من نفس الحزمة')
    NOTES.append(f'queue: {len(q)} حزمة، published: {len(pub)}')


def check_published():
    stats = (ROOT / 'docs' / 'video-stats.md').read_text(encoding='utf-8') if (ROOT / 'docs' / 'video-stats.md').exists() else ''
    for f in packages():
        t = f.read_text(encoding='utf-8')
        st = field(t, 'الحالة')
        if not st.startswith('منشور'):
            fail('PUBLISHED-STATE', f'{f.name}: حالتها «{st[:40]}» مش «منشور»')
        if not pub_date(t):
            fail('PUBLISHED-STATE', f'{f.name}: مفيش «**تاريخ النشر:** YYYY-MM-DD»')
        links = re.findall(r'https?://\S+', t)
        if len(links) < 2:
            fail('PUBLISHED-STATE', f'{f.name}: {len(links)} لينك بس — المطلوب لينك لكل منصة')
        key = (field(t, 'سجل الإحصائيات').split() or [f.stem])[0]
        if key not in stats:
            fail('PUBLISHED-STATE', f'{f.name}: «{key}» مش في docs/video-stats.md')


def check_media():
    refs = set()
    for f in packages() + sorted((ROOT / 'queue').glob('*.md')):
        t = f.read_text(encoding='utf-8')
        refs |= set(re.findall(r'`((?:published|queue)/[^`\s]+\.(?:mp4|png))`', t))
    for d in ('published', 'queue'):
        for p in sorted((ROOT / d).glob('*')):
            if p.suffix not in ('.mp4', '.png'):
                continue
            rel = str(p.relative_to(ROOT))
            if rel not in refs:
                fail('MEDIA', f'{rel}: ملف مش مذكور في أي حزمة (يتيم)')
    for f in packages():
        t = f.read_text(encoding='utf-8')
        missing = [r for r in re.findall(r'`(published/[^`\s]+\.(?:mp4|png))`', t) if not (ROOT / r).exists()]
        if missing:
            declared = re.search(r'\*\*الملفات:\*\*[^\n]*مش موجودة[^\n]*', t)
            if declared and re.search(r'20\d\d-\d\d-\d\d', declared.group(0)):
                NOTES.append(f'{f.name}: {len(missing)} ملف غايب ومكتوب سببه وتاريخه في الحزمة')
            else:
                fail('MEDIA', f'{f.name}: ملفات مذكورة ومش موجودة ({missing[:3]}) ومفيش سطر «**الملفات:** مش موجودة — السبب (التاريخ)»')


def check_register():
    reg = ROOT / 'docs' / 'publication-register.md'
    if not reg.exists():
        return fail('REGISTER-SYNC', 'docs/publication-register.md مش موجود')
    t = reg.read_text(encoding='utf-8')
    in_reg = set(re.findall(r'`(published/[^`\s]+\.md)`', t))
    have = {f'published/{f.name}' for f in packages()}
    for p in sorted(have - in_reg):
        fail('REGISTER-SYNC', f'{p}: حزمة منشورة ومش في سجل المنشور')
    for p in sorted(in_reg - have):
        fail('REGISTER-SYNC', f'{p}: مذكورة في سجل المنشور ومش موجودة')
    # اللينكات في السجل لازم تكون في الحزمة كمان
    for line in t.split('\n'):
        m = re.search(r'`(published/[^`\s]+\.md)`', line)
        if not m:
            continue
        pkg = ROOT / m.group(1)
        if not pkg.exists():
            continue
        pt = pkg.read_text(encoding='utf-8')
        for u in re.findall(r'https?://\S+', line):
            u = u.strip('|').strip()
            if u not in pt:
                fail('REGISTER-SYNC', f'{m.group(1)}: لينك السجل {u} مش في الحزمة')
    NOTES.append(f'سجل المنشور: {len(in_reg)} حزمة')


def resolve_path(p, base=None):
    """مسار مكتوب بين backticks: بيتحسب موجود لو لقيناه في مكانه أو في مجلد معروف لاسم من غير مجلد."""
    if p in ALLOW or p.startswith(SKIP_PREFIX) or '*' in p:
        return True
    if re.search(r'YYYY|MM|DD|<|>|\{|\}', p):
        return True   # نموذج/placeholder مش مسار حقيقي
    if p.startswith('reference/videos/') and p.endswith('.mp4'):
        return True   # فيديوهات المرجع محلية ومتجاهلة في git (توجد على جهاز صاحب الحساب)
    cands = [p]
    if base is not None:
        cands.append(str((base / p).relative_to(ROOT)) if (base / p).is_absolute() else str(base / p))
    if '/' not in p:
        cands += [f'docs/{p}', f'scripts/{p}', f'published/{p}', f'queue/{p}', f'trends/{p}',
                  f'ideas/{p}', f'tools/{p}', f'reference/{p}', f'reference/videos/{p}', f'skills/{p}']
    if any((ROOT / c).exists() for c in cands):
        return True
    if '/' not in p and list((ROOT / '.claude' / 'skills').glob(f'*/{p}')):
        return True
    return False


def check_dead_paths():
    pat = re.compile(r'`([A-Za-z0-9_][A-Za-z0-9_./-]*\.(?:md|py|json|sh|mp4|png|txt|yml))`')
    for f in md_files():
        rel_f = str(f.relative_to(ROOT))
        if rel_f == 'docs/RULES_INDEX.md':
            continue   # فهرس مولّد من نصوص القواعد (فيه صفوف محفوظة تاريخيًا)؛ المصادر نفسها بتتفحص فوق
        if rel_f.startswith('skills/') and rel_f.count('/') >= 1 and rel_f not in ('skills/THIRD_PARTY.md', 'skills/README.md'):
            continue   # جوه سكيل طرف تالت (نسخة مثبّتة بترخيصها): مش بنعدّل نصها، فمراجعها الداخلية مش شغلنا
        t = f.read_text(encoding='utf-8')
        for m in pat.finditer(t):
            p = m.group(1)
            if p.endswith(('.mp4', '.png')) and rel_f.split('/')[0] in ('published', 'queue'):
                continue   # الملفات دي بيتفحص وجودها في MEDIA (ومعاها استثناء الغياب المكتوب)
            if not resolve_path(p, f.parent.relative_to(ROOT)):
                fail('DEAD-PATHS', f'{rel_f}: «{p}» مش موجود')


def check_rules_index():
    p = subprocess.run([sys.executable, str(ROOT / 'tools' / 'rules_index_check.py'), '--strict'], capture_output=True, text=True)
    tail = (p.stdout + p.stderr).strip().split('\n')[-1]
    if p.returncode != 0:
        fail('RULES-INDEX', tail[:200])


def check_units():
    units = [f'published/{p.name}' for p in packages()]
    units += [f'queue/{p.name}' for p in sorted((ROOT / 'queue').glob('*.md'))]
    units += [f'trends/{p.name}' for p in sorted((ROOT / 'trends').glob('*.md')) if re.fullmatch(r'\d{4}-\d{2}-\d{2}\.md', p.name)]
    if (ROOT / 'docs' / 'video-stats.md').exists():
        units.append('docs/video-stats.md')
    for u in units:
        stage = 'post_publish' if u.startswith('published/') else 'pre_publish'
        p = subprocess.run([sys.executable, str(ROOT / 'tools' / 'preflight.py'), u, '--stage', stage], capture_output=True, text=True)
        if p.returncode != 0:
            bad = [l for l in p.stdout.split('\n') if l.strip().startswith('[FAIL]')]
            fail('UNITS', f'{u}: {len(bad)} بوابة فاشلة — ' + '، '.join(b.split(']')[1].split()[0] for b in bad[:6]))
    # إعلان وحدة لمسار مش موجود بيفضل في out/ ومحدش بيشوفه (اسم الوحدة من غير مجلدها، أو README)
    known = {Path(u).stem for u in units}
    for f in sorted((ROOT / 'out').glob('rules_used_*.json')):
        slug = f.stem[len('rules_used_'):]
        if slug not in known:
            fail('UNIT-ORPHAN', f'out/{f.name}: مفيش وحدة اسمها «{slug}» — إعلان لمسار غلط أو لوحدة اتشالت')
    NOTES.append(f'units: {len(units)} وحدة اتفحصت')


def check_idea_numbers():
    """رقم الفكرة هو مفتاحها: لو اتكرر، كل إشارة ليه بقت غامضة."""
    dups = {}
    total = 0
    for f in sorted((ROOT / 'ideas').glob('*.md')):
        rel = str(f.relative_to(ROOT))
        seen = {}
        for i, line in enumerate(f.read_text(encoding='utf-8').split('\n'), 1):
            m = re.match(r'^#{2,4}\s+(\d+)\.', line)
            if m:
                seen.setdefault(m.group(1), []).append(i)
        total += len(seen)
        for n, lines in seen.items():
            if len(lines) > 1:
                dups[f'{rel}#{n}'] = lines
    for key, lines in sorted(dups.items()):
        fail('IDEA-DUP', f'{key}: نفس رقم الفكرة في {len(lines)} إدخال (سطور ' + '، '.join(map(str, lines)) + ')')
    if not dups:
        NOTES.append(f'أرقام الأفكار: {total} رقم، مفيش تكرار')


def report():
    tr = [p for p in sorted((ROOT / 'trends').glob('*.md')) if p.name != 'README.md']
    if tr:
        newest = max(tr, key=lambda p: p.stat().st_mtime)
        age = (time.time() - newest.stat().st_mtime) / 3600
        NOTES.append(f'آخر مسح ترند مسجّل: trends/{newest.name} (عمره {age:.0f} ساعة) — الإيقاع المطلوب كل 6 ساعات (docs/ROUTINES.md قسم 2)')
    else:
        NOTES.append('مفيش أي مسح ترند مسجّل في trends/ — الإيقاع المطلوب كل 6 ساعات، والسجل بقى في الريبو بقرار 5 ديسمبر')
    reg = ROOT / 'docs' / 'publication-register.md'
    if reg.exists():
        n = len(re.findall(r'\| — \| مش معروف \|', reg.read_text(encoding='utf-8')))
        if n:
            NOTES.append(f'منشور من غير تسجيل كامل (مسجل في السجل نفسه): {n}')


def main():
    check_queue()
    check_published()
    check_media()
    check_register()
    check_dead_paths()
    check_idea_numbers()
    check_rules_index()
    if '--units' in sys.argv:
        check_units()
    print('== تقرير')
    for n in NOTES:
        print('  - ' + n)
    print('\n== نتائج')
    if not FAILS:
        print('  كله تمام: مفيش FAIL')
        return 0
    for cid, msg in FAILS:
        print(f'  [FAIL] {cid}: {msg}')
    print(f'\n{len(FAILS)} FAIL')
    return 1


if __name__ == '__main__':
    sys.exit(main())
