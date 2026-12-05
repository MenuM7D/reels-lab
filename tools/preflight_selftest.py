#!/usr/bin/env python3
"""إثبات حي لكل بوابة اتقفلت 5 ديسمبر 2026: بتفشل على الغياب والغلط، وبتعدّي على الصح.

كل حالة بتكتب وحدة مؤقتة في نفس مكان الحزم الحقيقي (queue/ أو trends/)، بتشغّل البوابة نفسها من
tools/preflight.py، وبتقارن النتيجة. الملفات المؤقتة بتتمسح في الآخر.

  python3 tools/preflight_selftest.py        # exit 1 لو أي حالة متوقعة مش طلعت زي ما المفروض
"""
import json, os, shutil, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import preflight as pf

ROOT = pf.ROOT
Q = ROOT / 'queue'
TR = ROOT / 'trends'
REVIEW = ROOT / 'out' / 'review.json'
TMP = []
results = []


def gate(gid):
    return next(g for g in pf.GATES if g['id'] == gid)


BACKUP = {}


def write(rel, text):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if p not in BACKUP:  # مفيش حالة اختبار تمسح ملف حقيقي: بناخد نسخة ونرجّعها في الآخر
        BACKUP[p] = p.read_text(encoding='utf-8') if p.exists() else None
    p.write_text(text, encoding='utf-8')
    TMP.append(p)
    return p


def run_gate_on(rel, gid, stage='pre_publish'):
    c = pf.Ctx(rel, stage)
    return pf.run_gate(gate(gid), c)


def expect(name, gid, rel, want, needle='', stage='pre_publish'):
    res, why = run_gate_on(rel, gid, stage)
    ok = res == want and (needle in why if needle else True)
    results.append((ok, name, gid, want, res, why))
    print(('  ok   ' if ok else '  FAIL ') + f'{name} | {gid}: متوقع {want}، طلع {res}')
    print(f'         ← {why[:200]}')


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def mp4(path, w=1080, h=1920, rate=60, mbps=10, secs=1):
    # CBR 12M عشان البت ريت الحقيقي يعدّي حد الـ 8 Mbps (testsrc المضغوط بينزل تحت 2 Mbps مهما طلبت)
    sh(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', f'testsrc=size={w}x{h}:rate={rate}',
        '-t', str(secs), '-c:v', 'libx264', '-b:v', f'{mbps}M', '-minrate', f'{mbps}M', '-maxrate', f'{mbps}M',
        '-bufsize', '2M', '-x264-params', 'nal-hrd=cbr:force-cfr=1', '-pix_fmt', 'yuv420p', str(path)])
    return path


def png(path, w, h):
    sh(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', f'color=c=black:s={w}x{h}', '-frames:v', '1', str(path)])
    return path


def real_mbps(path):
    j = json.loads(sh(['ffprobe', '-v', 'error', '-show_entries', 'format=duration,size', '-of', 'json', str(path)]).stdout)
    return int(j['format']['size']) * 8 / float(j['format']['duration']) / 1e6


def sha(path):
    import hashlib
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    print('== PUBLISH-FILE: الغياب = FAIL، والماستر الحقيقي = PASS')
    write('queue/_st-missing.md', '# حزمة اختبار\n\n**ملف النشر:** `m7d-character/projects/nope/out/nope.mp4` | sha256 '
          + 'a' * 64 + ' | 60fps | 10.1 Mbps | 78,925,324 بايت\n')
    expect('ماستر مش موجود على الجهاز', 'PUBLISH-FILE', 'queue/_st-missing.md', pf.FAIL, 'مش موجود على الجهاز')
    master = Q / '_st-master.mp4'
    mp4(master); TMP.append(master)
    write('queue/_st-upload.md', '# حزمة اختبار\n\n**ملف النشر:** `queue/upload/_st-master.mp4` | sha256 ' + sha(master)
          + ' | 60fps | 10.0 Mbps\n')
    expect('نسخة upload ممنوعة كملف نشر', 'PUBLISH-FILE', 'queue/_st-upload.md', pf.FAIL, 'upload')
    write('queue/_st-good.md', '# حزمة اختبار\n\n**ملف النشر:** `queue/_st-master.mp4` | sha256 ' + sha(master)
          + f' | 60fps | {real_mbps(master):.1f} Mbps | {master.stat().st_size} بايت\n')
    expect('ماستر حقيقي موجود ومطابق', 'PUBLISH-FILE', 'queue/_st-good.md', pf.PASS, 'انفحص')

    print('== COVER-TWO: المقاس الحقيقي مش الاسم')
    for n in ('1080x1920', '1080x1350'):
        p = Q / f'_stc-cover-{n}.png'; png(p, *map(int, n.split('x'))); TMP.append(p)
    cover_head = ('# حزمة اختبار\n\n**ملف النشر:** `queue/_st-master.mp4` | sha256 ' + sha(master)
                  + f' | 60fps | {real_mbps(master):.1f} Mbps\n\n### الغلاف\n- 1080×1920\n- 1080×1350\n')
    write('queue/_stc.md', cover_head)
    expect('غلافين بالمقاس الصح', 'COVER-TWO', 'queue/_stc.md', pf.PASS, '1080×1920')
    png(Q / '_stc-cover-1080x1350.png', 1920, 1080)   # الاسم 1350 والملف بالعرض
    expect('اسم 1350 وملف 1920×1080', 'COVER-TWO', 'queue/_stc.md', pf.FAIL, '1080×1350')

    print('== HASHTAGS: حدود كل منصة بالأرقام')
    write('queue/_st-tags-bad.md', '# حزمة اختبار\n\n**الوسوم لكل منصة:** يوتيوب: #a #b #c #Shorts — إنستجرام: #a #b #c #d #e #f\n')
    expect('إنستجرام 6 وسوم', 'HASHTAGS', 'queue/_st-tags-bad.md', pf.FAIL, 'الحد 5')
    write('queue/_st-tags-bad2.md', '# حزمة اختبار\n\n**الوسوم لكل منصة:** يوتيوب: #a #b #Shorts — إنستجرام: #a #b #c\n')
    expect('يوتيوب 2 بدل 3', 'HASHTAGS', 'queue/_st-tags-bad2.md', pf.FAIL, '3 بالظبط')
    write('queue/_st-tags.md', '# حزمة اختبار\n\n**الوسوم لكل منصة:** يوتيوب: #a #b #c #Shorts — إنستجرام: #a #b #c #d\n')
    expect('وسوم مطابقة للحدود', 'HASHTAGS', 'queue/_st-tags.md', pf.PASS, 'إنستجرام 4')

    print('== WORD-MEANING: سطر لكل كلمة')
    write('queue/_st-words-bad.md', '# حزمة اختبار\n\nقسم الكلمات معتمد.\n')
    expect('قسم مش موجود', 'WORD-MEANING', 'queue/_st-words-bad.md', pf.FAIL, 'مش موجود')
    write('queue/_st-words.md', '# حزمة اختبار\n\n## مراجعة معاني الكلمات\n\n| الكلمة | المعنى المقصود | إزاي بتتقرأ |\n|---|---|---|\n'
          '| مهارة | ملف تعليمات جاهز | «مهارة» عربي فصيح مفهوم |\n| CTA | طلب عمل واضح | تنطق سي تي إيه |\n'
          '| Hook | أول ثانية | تنطق هوك |\n')
    expect('٣ كلمات بمعناها', 'WORD-MEANING', 'queue/_st-words.md', pf.PASS, '3 كلمة')

    print('== SCAN-DATE: الملف بتاريخه وجواه عناوين منصات')
    write('trends/2099-01-01.md', '# مسح\n\nيوتيوب وإنستجرام فيهم ترندات كتير النهاردة.\n')
    expect('كلام من غير عناوين ولا دليل', 'SCAN-DATE', 'trends/2099-01-01.md', pf.FAIL)
    write('trends/2099-01-01.md', '# مسح 2099-01-01\n\n## يوتيوب\nترند: 120 ألف مشاهدة https://youtube.com/shorts/x\n\n'
          '## إنستجرام\nريل بـ 40 ألف لايك https://instagram.com/reel/y\n')
    expect('عنوان لكل منصة ودليل', 'SCAN-DATE', 'trends/2099-01-01.md', pf.PASS, '2 منصة')

    print('== VARIETY-DIFF: مقارنة بآخر حزمتين منشورتين')
    same = 'الهوك: عدد | الفيجوال: كراكتر+قائمة | المسار: سكيلز AI | الطول: طويل | CTA: تعليق بكلمة | الصيغة: قائمة'
    write('queue/_st-var.md', f'# حزمة اختبار\n\n**محاور التنويع:** {same}\n')
    expect('نفس محاور آخر حزمة منشورة', 'VARIETY-DIFF', 'queue/_st-var.md', pf.FAIL, 'محاور')
    write('queue/_st-var.md', '# حزمة اختبار\n\n**محاور التنويع:** الهوك: سؤال | الفيجوال: سكرين ريكورد | المسار: مقارنات | الطول: قصير | CTA: زيارة لينك | الصيغة: مقارنة\n')
    expect('محاور مختلفة', 'VARIETY-DIFF', 'queue/_st-var.md', pf.PASS, 'مختلفة')
    write('queue/_st-var.md', '# حزمة اختبار\n')
    expect('سطر المحاور ناقص', 'VARIETY-DIFF', 'queue/_st-var.md', pf.FAIL, 'مش موجود')

    print('== RULES-READ: ملف قواعد اتمسح بعد الإقرار')
    old = REVIEW.read_text(encoding='utf-8') if REVIEW.exists() else None
    cur = {f: pf.sha(ROOT / f) for f in pf.RULE_FILES if (ROOT / f).exists()}
    bad = dict(cur); bad['docs/_deleted-rule.md'] = 'deadbeefcafe'
    REVIEW.parent.mkdir(exist_ok=True)
    REVIEW.write_text(json.dumps({'RULES-READ': {'by': 'selftest', 'evidence': 'x', 'hashes': bad}}, ensure_ascii=False))
    write('queue/_st-read.md', '# حزمة اختبار\n')
    expect('ملف قواعد مشيل', 'RULES-READ', 'queue/_st-read.md', pf.FAIL, 'اتشالت')
    REVIEW.write_text(json.dumps({'RULES-READ': {'by': 'selftest', 'evidence': 'x', 'hashes': cur}}, ensure_ascii=False))
    expect('هاشات مطابقة', 'RULES-READ', 'queue/_st-read.md', pf.PASS, 'ملف مقروء')
    if old is None:
        REVIEW.unlink(missing_ok=True)
    else:
        REVIEW.write_text(old, encoding='utf-8')

    print('== بوابة بتوقع باستثناء = FAIL، مش تخطي')
    def boom(c):
        raise RuntimeError('انفجار مقصود')
    res, why = pf.run_gate({'id': 'BOOM', 'fn': boom}, pf.Ctx('queue/_st-read.md', 'pre_publish'))
    ok = res == pf.FAIL and 'انفجار' in why
    results.append((ok, 'استثناء جوه بوابة', 'BOOM', pf.FAIL, res, why))
    print(('  ok   ' if ok else '  FAIL ') + f'استثناء جوه بوابة: متوقع FAIL، طلع {res}')
    print(f'         ← {why[:200]}')
    res, why = pf.run_gate({'id': 'WEIRD', 'fn': lambda c: None}, pf.Ctx('queue/_st-read.md', 'pre_publish'))
    ok = res == pf.FAIL
    results.append((ok, 'بوابة بترجع None', 'WEIRD', pf.FAIL, res, why))
    print(('  ok   ' if ok else '  FAIL ') + f'بوابة بترجع None: متوقع FAIL، طلع {res}')

    print('== SKILLS-OK: السجلين الاتنين (skills/ + .claude/skills)')
    expect('السجلين موجودين ومتوثقين', 'SKILLS-OK', 'queue/_st-read.md', pf.PASS, '.claude/skills')

    bad = [r for r in results if not r[0]]
    print(f'\n{len(results)} حالة: {len(results) - len(bad)} صح، {len(bad)} غلط')
    return 1 if bad else 0


if __name__ == '__main__':
    try:
        rc = main()
    finally:
        for p in set(TMP):
            try:
                if BACKUP.get(p) is None:
                    p.unlink()
                else:
                    p.write_text(BACKUP[p], encoding='utf-8')
            except FileNotFoundError:
                pass
        # الغلاف اللي اتغيّر اسمه في حالة الفشل
        for extra in (Q / '_stc-cover-1080x1350.png',):
            pass
    sys.exit(rc)
