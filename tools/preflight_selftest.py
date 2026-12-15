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

    print('== TIKTOK-*: قرارات 5 ديسمبر (Personal، كلمة كومنت، مفيش صوت ترند، 21:00 مبدئي)')
    tt_ai = '**علامة الـAI على تيك توك:** اتحطت — More > Advanced settings → ON، واتأكدت على الشاشة قبل Post — 5 ديسمبر\n'
    tt_head = ('# حزمة اختبار\n\n**موعد تيك توك:** 21:00 القاهرة (مبدئي — يتأكد من نشاط المتابعين)\n'
               '**كفر تيك توك:** اتراجع على قص 3:4، مفيش حاجة تحت 400px ولا يمين 150px — 5 ديسمبر\n'
               + tt_ai +
               '**صوت تيك توك:** الصوت اللي التطبيق حطه لوحده اتشال بـ X على شريحة الصوت قبل Next — 5 ديسمبر\n'
               '**ظهور تيك توك:** Everyone، واتأكدت على الشاشة — 5 ديسمبر\n')
    tt_tags = '**الوسوم لكل منصة:** يوتيوب: #a #b #c #Shorts — إنستجرام: #a #b #c — تيك توك: #a #b #c\n'
    tt_cap = '\n## كابشن تيك توك\nإزاي تطلب ميزانية من الـAI؟\nاكتب «ميزانية» وأنا أبعتهالك. #a #b #c\n'
    tt_full = tt_head + tt_tags + tt_cap
    write('queue/_st-tt.md', tt_full)
    for gid, needle in (('TIKTOK-TIME', '21:00'), ('TIKTOK-TAGS', '3 وسم'), ('TIKTOK-CAPTION', 'حرف'),
                        ('TIKTOK-COVER', '3:4'), ('TIKTOK-AI', 'Advanced'), ('TIKTOK-SOUND', 'اتشال'),
                        ('TIKTOK-VISIBILITY', 'Everyone'), ('TIKTOK-CTA', 'كلمة كومنت')):
        expect(f'حزمة تيك توك كاملة — {gid}', gid, 'queue/_st-tt.md', pf.PASS, needle)
    expect('وسوم إنستجرام ما بتتعدّش بوسوم تيك توك', 'HASHTAGS', 'queue/_st-tt.md', pf.PASS, 'إنستجرام 3')

    write('queue/_st-tt-empty.md', '# حزمة اختبار\n')
    for gid in ('TIKTOK-TIME', 'TIKTOK-TAGS', 'TIKTOK-CAPTION', 'TIKTOK-COVER', 'TIKTOK-AI', 'TIKTOK-SOUND',
                'TIKTOK-VISIBILITY', 'TIKTOK-CTA'):
        expect(f'من غير سطر — {gid}', gid, 'queue/_st-tt-empty.md', pf.FAIL)

    write('queue/_st-tt-time.md', tt_full.replace('21:00 القاهرة (مبدئي — يتأكد من نشاط المتابعين)', '22:00 القاهرة (مبدئي)'))
    expect('موعد تيك توك 22:00', 'TIKTOK-TIME', 'queue/_st-tt-time.md', pf.FAIL, 'مش 21:00')
    write('queue/_st-tt-time2.md', tt_full.replace('21:00 القاهرة (مبدئي — يتأكد من نشاط المتابعين)', '21:00 القاهرة'))
    expect('موعد من غير «مبدئي»', 'TIKTOK-TIME', 'queue/_st-tt-time2.md', pf.FAIL, 'مبدئي')

    write('queue/_st-tt-tags6.md', tt_full.replace('تيك توك: #a #b #c\n', 'تيك توك: #a #b #c #d #e #f\n'))
    expect('تيك توك 6 وسوم', 'TIKTOK-TAGS', 'queue/_st-tt-tags6.md', pf.FAIL, 'الحد 5')
    write('queue/_st-tt-tagsfyp.md', tt_full.replace('تيك توك: #a #b #c\n', 'تيك توك: #a #fyp #c\n'))
    expect('#fyp ممنوع', 'TIKTOK-TAGS', 'queue/_st-tt-tagsfyp.md', pf.FAIL, 'ممنوعة')

    long_cap = tt_head + tt_tags + '\n## كابشن تيك توك\n' + ('كلمة ' * 470) + 'اكتب «ميزانية» #a\n'
    write('queue/_st-tt-cap-long.md', long_cap)
    expect('كابشن أطول من حد الأدوات', 'TIKTOK-CAPTION', 'queue/_st-tt-cap-long.md', pf.FAIL, '2,200')
    write('queue/_st-tt-cap-nohash.md', tt_head + tt_tags + '\n## كابشن تيك توك\nسؤال بيحصل كل يوم. اكتب «ميزانية» وأنا أبعتهالك.\n')
    expect('كابشن من غير هاشتاجات', 'TIKTOK-CAPTION', 'queue/_st-tt-cap-nohash.md', pf.FAIL, 'هاشتاجات')
    write('queue/_st-tt-cap-tmpl.md', tt_head + tt_tags + '\n## كابشن تيك توك\n<سطر هوك + 5 هاشتاجات>\n')
    expect('كابشن لسه قالب', 'TIKTOK-CAPTION', 'queue/_st-tt-cap-tmpl.md', pf.FAIL, 'القالب')

    print('== CAPTION-LINES: الكابشن مقسوم سطور قصيرة بإيدينا (5 ديسمبر)')
    write('queue/_st-cap-good.md', '## كابشن إنستجرام\nشوف الفرق بنفسك\nسطر لكل فكرة\nاخر سطر: احفظ\n')
    expect('كابشن سطور قصيرة', 'CAPTION-LINES', 'queue/_st-cap-good.md', pf.PASS, 'جوّه 45 حرف')
    write('queue/_st-cap-long.md', '## كابشن إنستجرام\n' + 'ده سطر طويل جدا اكتبناه كله في سطر واحد عشان البوابة تشوفه وتفشل عليه\nاخر سطر: احفظ\n')
    expect('سطر أطول من 45', 'CAPTION-LINES', 'queue/_st-cap-long.md', pf.FAIL, 'هيتلف')
    write('queue/_st-cap-one.md', '## كابشن إنستجرام\nكله فقرة واحدة في سطر واحد وباخره احفظ\n')
    expect('كابشن فقرة واحدة', 'CAPTION-LINES', 'queue/_st-cap-one.md', pf.FAIL, 'سطر واحد')
    write('queue/_st-cap-mixed.md', '## كابشن إنستجرام\nجرب Claude Code النهارده وشوف الفرق\nاخر سطر: احفظ\n')
    expect('كلمة إنجليزي في الكابشن', 'CAPTION-LINES', 'queue/_st-cap-mixed.md', pf.FAIL, 'بالعربي')
    write('queue/_st-cap-arabic.md', '## كابشن إنستجرام\nجرب كلود كود النهارده\nوشوف الفرق بنفسك\nاخر سطر: احفظ\n')
    expect('الكلمة الإنجليزية مكتوبة بالعربي', 'CAPTION-LINES', 'queue/_st-cap-arabic.md', pf.PASS, 'مفيش لاتيني')
    write('queue/_st-cap-hash.md', '## كابشن إنستجرام\nشوف الفرق بنفسك\nاخر سطر: احفظ الفيديو #ai #Claude\n')
    expect('وسوم لاتينية في آخر سطر عربي', 'CAPTION-LINES', 'queue/_st-cap-hash.md', pf.PASS, 'مفيش لاتيني')
    approved = ('## كابشن إنستجرام\n11 سكيل مجانية في كلود\nبتظبط فيديو اليوتيوب من السكريبت\n'
                'لحد SEO \U0001F440\n\n#claude #ai #youtubetips #ذكاء_اصطناعي #صناعة_المحتوى\n')
    write('queue/_st-cap-approved.md', approved)
    expect('الكابشن المعتمد منه بالحرف', 'CAPTION-LINES', 'queue/_st-cap-approved.md', pf.PASS, 'مفيش لاتيني')
    write('queue/_st-cap-seo.md', '## كابشن إنستجرام\nبتظبط فيديو اليوتيوب\nلحد SEO \U0001F440\n')
    expect('سطر SEO لوحده', 'CAPTION-LINES', 'queue/_st-cap-seo.md', pf.PASS, 'مفيش لاتيني')
    write('queue/_st-cap-seo-mixed.md', '## كابشن إنستجرام\nبتظبط لحد SEO وكمان Claude\nاحفظ الفيديو\n')
    expect('SEO مع كلمة لاتينية ممنوعة', 'CAPTION-LINES', 'queue/_st-cap-seo-mixed.md', pf.FAIL, 'لاتيني')
    write('queue/_st-cap-seo-long.md', '## كابشن إنستجرام\nبتظبط الشغل كله لحد SEO بسرعة\nاحفظ الفيديو\n')
    expect('SEO في سطر طويل', 'CAPTION-LINES', 'queue/_st-cap-seo-long.md', pf.FAIL, 'سطر لوحده قصير')
    write('published/_st-cap-pub.md', '## كابشن إنستجرام\n' + ('سطر قديم طويل اتنشر قبل القاعدة ' * 2) + '\n')
    expect('حزمة منشورة قبل القاعدة', 'CAPTION-LINES', 'published/_st-cap-pub.md', pf.PASS, 'منشورة')

    write('queue/_st-tt-cover.md', tt_full.replace('مفيش حاجة تحت 400px ولا يمين 150px — 5 ديسمبر', 'اتراجع — 5 ديسمبر'))
    expect('سطر كفر من غير المناطق الممنوعة', 'TIKTOK-COVER', 'queue/_st-tt-cover.md', pf.FAIL, '400px')
    write('queue/_st-tt-ai.md', tt_full.replace(tt_ai.strip(), '**علامة الـAI على تيك توك:** لسه'))
    expect('علامة الـAI لسه', 'TIKTOK-AI', 'queue/_st-tt-ai.md', pf.FAIL, 'لسه')
    write('queue/_st-tt-ai-nopath.md', tt_full.replace(tt_ai.strip(), '**علامة الـAI على تيك توك:** اتحطت واتأكدت على الشاشة'))
    expect('علامة الـAI من غير مسار الخيار', 'TIKTOK-AI', 'queue/_st-tt-ai-nopath.md', pf.FAIL, 'Advanced')
    write('queue/_st-tt-ai-noscreen.md', tt_full.replace(tt_ai.strip(), '**علامة الـAI على تيك توك:** More > Advanced settings → ON — 5 ديسمبر'))
    expect('علامة الـAI من غير تأكيد على الشاشة', 'TIKTOK-AI', 'queue/_st-tt-ai-noscreen.md', pf.FAIL, 'الشاشة')

    write('queue/_st-tt-sound.md', tt_full.replace('الصوت اللي التطبيق حطه لوحده اتشال بـ X على شريحة الصوت قبل Next — 5 ديسمبر', 'لسه ما شفناهوش'))
    expect('صوت التطبيق مش قاطع', 'TIKTOK-SOUND', 'queue/_st-tt-sound.md', pf.FAIL, 'مش قاطع')
    write('queue/_st-tt-sound-none.md', tt_full.replace('الصوت اللي التطبيق حطه لوحده اتشال بـ X على شريحة الصوت قبل Next — 5 ديسمبر', 'الماستر زي ما هو'))
    expect('صوت من غير شيل الصوت التلقائي', 'TIKTOK-SOUND', 'queue/_st-tt-sound-none.md', pf.FAIL, 'شريحة الصوت')
    write('queue/_st-tt-sound-trial.md', tt_full.replace('الصوت اللي التطبيق حطه لوحده اتشال بـ X على شريحة الصوت قبل Next — 5 ديسمبر', 'صوت ترند متسجل: اسم الصوت — تجربة الفيديو الواحد'))
    expect('صوت ترند كتجربة', 'TIKTOK-SOUND', 'queue/_st-tt-sound-trial.md', pf.PASS, 'تجربة')

    write('queue/_st-tt-vis.md', tt_full.replace('**ظهور تيك توك:** Everyone، واتأكدت على الشاشة — 5 ديسمبر', '**ظهور تيك توك:** الأصدقاء بس'))
    expect('ظهور مش Everyone', 'TIKTOK-VISIBILITY', 'queue/_st-tt-vis.md', pf.FAIL, 'Everyone')
    write('queue/_st-tt-vis2.md', tt_full.replace('**ظهور تيك توك:** Everyone، واتأكدت على الشاشة — 5 ديسمبر', '**ظهور تيك توك:** Everyone'))
    expect('ظهور من غير تأكيد على الشاشة', 'TIKTOK-VISIBILITY', 'queue/_st-tt-vis2.md', pf.FAIL, 'الشاشة')

    write('queue/_st-tt-bio.md', tt_head + tt_tags + '\n## كابشن تيك توك\nسؤال بيحصل كل يوم. الرابط في البايو. #a #b #c\n')
    expect('CTA بلينك بايو', 'TIKTOK-CTA', 'queue/_st-tt-bio.md', pf.FAIL, 'البايو')
    write('queue/_st-tt-nocta.md', tt_head + tt_tags + '\n## كابشن تيك توك\nسؤال بيحصل كل يوم، تابعنا للمزيد. #a #b #c\n')
    expect('كابشن من غير كلمة كومنت', 'TIKTOK-CTA', 'queue/_st-tt-nocta.md', pf.FAIL, 'كلمة كومنت')

    print('== VOICE-SCRIPT: شكل السكريبت إلزامي (مفيش سكريبت صوت بره قالبنا)')
    vs_beats = ('\n## الـbeats\n| السطر | ملاحظة الصورة | المود |\n|---|---|---|\n'
                '| الهوك | كراكتر للكاميرا | حماس |\n| الأربع جمل | كروت على الشاشة | شرح |\n| الـCTA | كراكتر للكاميرا | ودّي |\n')
    vs_ok = ('# حزمة اختبار\n\n- **الطول:** 30 ثانية\n'
             '- **أساس الخبر:** تقرير منشور 2026-12-10 (https://example.com/budget)\n\n'
             '## بلوك الصوت (جاهز للـTTS)\n'
             'لو طلبت من الـAI ميزانية من غير الأربع جمل دول، هيرد عليك بكلام مفيش منه فايدة.\n\n[long pause]\n\n'
             'أول جملة: ميزانيتي عشرة آلاف جنيه في الشهر.\n\n[long pause]\n\n'
             'اكتب «ميزانية» في الكومنتات وأنا أبعتهالك الأربع جمل جاهزة.\n' + vs_beats +
             '\n## العنوان والكابشن\n\n- **كابشن إنستجرام:** ميزانيتك في أربع جمل\n'
             '\n## المصادر\n\n- التقرير: https://example.com/budget — ميزانية عشرة آلاف جنيه (2026-12-10)\n')
    write('queue/_st-vs.md', vs_ok)
    expect('سكريبت بصيغة المشروع', 'VOICE-SCRIPT', 'queue/_st-vs.md', pf.PASS, 'فاصل')
    write('queue/_st-vs-none.md', '# حزمة اختبار\n\n## السكريبت\nسطر أول\nسطر تاني\nسطر تالت\n' + vs_beats)
    expect('قائمة سطور من غير بلوك الصوت', 'VOICE-SCRIPT', 'queue/_st-vs-none.md', pf.FAIL, 'مش موجود')
    write('queue/_st-vs-bare.md', '# حزمة اختبار\n\n## بلوك الصوت\nسطر أول\nسطر تاني\nسطر تالت\n')
    expect('سطور خام من غير فواصل ولا beats', 'VOICE-SCRIPT', 'queue/_st-vs-bare.md', pf.FAIL, 'long pause')
    write('queue/_st-vs-num.md', vs_ok.replace('عشرة آلاف جنيه', '10,000 جنيه'))
    expect('رقم بعلامة جوه بلوك الصوت', 'VOICE-SCRIPT', 'queue/_st-vs-num.md', pf.FAIL, 'بالكلمات')
    write('queue/_st-vs-stage.md', vs_ok.replace('[long pause]\n\nأول جملة', '[موسيقى]\n\nأول جملة'))
    expect('إشارة مسرح جوه بلوك الصوت', 'VOICE-SCRIPT', 'queue/_st-vs-stage.md', pf.FAIL, 'مش مسموحة')
    write('queue/_st-vs-emoji.md', vs_ok.replace('جاهزة.', 'جاهزة 😀'))
    expect('إيموجي جوه بلوك الصوت', 'VOICE-SCRIPT', 'queue/_st-vs-emoji.md', pf.FAIL, 'إيموجي')

    print('== VOICE-SCRIPT: النص متصل (29 نوفمبر) والتشكيل والبلوك المسوّر')
    fenced = ('# حزمة اختبار\n\n## نص الصوت (انسخه زي ما هو)\n\n```text\n'
              'لو طلبت من الـAI ميزانية من غير الأربع جمل دول، هيرد عليك بكلام مفيش منه فايدة.\n\n[long pause]\n\n'
              'أول جملة: ميزانيتي عشرة آلاف جنيه في الشهر.\n\n[long pause]\n\n'
              'اكتب «ميزانية» في الكومنتات وأنا أبعتهالك الأربع جمل جاهزة.\n```\n\n' + vs_beats)
    write('queue/_st-vs-fenced.md', fenced)
    expect('نص الصوت جوه بلوك كود (زي الأرتيفاكتس)', 'VOICE-SCRIPT', 'queue/_st-vs-fenced.md', pf.PASS, 'فاصل')
    write('queue/_st-vs-artcols.md', vs_ok.replace('| السطر | ملاحظة الصورة | المود |', '| # | نص الصوت | ملاحظة بصرية | موود |'))
    expect('أعمدة جدول المشاهد القديمة', 'VOICE-SCRIPT', 'queue/_st-vs-artcols.md', pf.PASS, 'جدول beats')
    write('queue/_st-vs-scenes.md', vs_ok.replace('أول جملة: ميزانيتي', 'مشهد: ميزانيتي'))
    expect('بلوك مقسوم مشاهد', 'VOICE-SCRIPT', 'queue/_st-vs-scenes.md', pf.FAIL, 'متصل')
    write('queue/_st-vs-list.md', vs_ok.replace('أول جملة: ميزانيتي', '- ميزانيتي'))
    expect('بلوك على شكل لستة', 'VOICE-SCRIPT', 'queue/_st-vs-list.md', pf.FAIL, 'متصل')
    write('queue/_st-vs-tash.md', vs_ok.replace('أول جملة: ميزانيتي عشرة آلاف جنيه في الشهر.',
                                                'أَوَّلُ جُمْلَةٍ: مِيزَانِيَّتِي عَشَرَةُ آلَافِ جُنَيْهٍ فِي الشَّهْرِ.'))
    expect('تشكيل كامل جوه النص', 'VOICE-SCRIPT', 'queue/_st-vs-tash.md', pf.FAIL, 'تشكيل كامل')

    print('== SCRIPT-HANDOFF: مفيش تسليم نص خام (tools/script_handoff.py)')
    handoff = str(ROOT / 'tools' / 'script_handoff.py')
    raw = write('queue/_st-ho-raw.md', '# سكريبت\n\nبتحرق فلوس على الـAI.\nميزانيتك عشرة آلاف في الشهر.\nاكتب ميزانية في الكومنت.\n')
    r = sh([sys.executable, handoff, str(raw)])
    leaked = any(x in r.stdout for x in ('بتحرق فلوس', 'ميزانيتك عشرة آلاف', 'اكتب ميزانية في الكومنت'))
    ok = r.returncode == 1 and 'مرفوض' in r.stdout and not leaked
    results.append((ok, 'تسليم نص خام مرفوض ومفيش سطر خارج منه', 'SCRIPT-HANDOFF', 'rc=1', f'rc={r.returncode}', r.stdout.strip()[:160]))
    print(('  ok   ' if ok else '  FAIL ') + f'تسليم نص خام: متوقع rc=1 ومفيش سطر من السكريبت، طلع rc={r.returncode}')
    print(f'         ← {r.stdout.strip().replace(chr(10), " | ")[:200]}')

    good = write('queue/_st-ho-good.md', vs_ok)
    r = sh([sys.executable, handoff, str(good)])
    ok = (r.returncode == 0 and '## ' not in r.stdout and '|' not in r.stdout
          and '[long pause]' in r.stdout and 'ميزانية' in r.stdout)
    results.append((ok, 'تسليم بالشكل بيعدّي وبيطبع بلوك الصوت بعنوانه', 'SCRIPT-HANDOFF', 'rc=0', f'rc={r.returncode}', r.stdout.strip()[:160]))
    print(('  ok   ' if ok else '  FAIL ') + f'تسليم بالشكل: متوقع rc=0 والنص الجاهز، طلع rc={r.returncode}')

    r = sh([sys.executable, handoff, str(good)])
    ok = (r.returncode == 0 and '##' not in r.stdout and '|' not in r.stdout
          and '[long pause]' in r.stdout and 'ميزانية' in r.stdout)
    results.append((ok, 'وضع التسليم: بلوك الصوت بس (مفيش beats ولا كلام حواليه)', 'SCRIPT-HANDOFF', 'rc=0', f'rc={r.returncode}', r.stdout.strip()[:160]))
    print(('  ok   ' if ok else '  FAIL ') + f'وضع التسليم: متوقع rc=0 وبلوك بس، طلع rc={r.returncode}')
    r = sh([sys.executable, handoff, str(good), '--beats'])
    ok = r.returncode == 0 and r.stdout.strip().startswith('|') and 'المود' in r.stdout
    results.append((ok, 'وضع --beats بيطبع جدول المشاهد لوحده', 'SCRIPT-HANDOFF', 'rc=0', f'rc={r.returncode}', r.stdout.strip()[:160]))
    print(('  ok   ' if ok else '  FAIL ') + f'وضع beats: متوقع rc=0 وجدول، طلع rc={r.returncode}')

    nob = write('queue/_st-ho-nobeats.md', '# سكريبت\n\n## بلوك الصوت (جاهز للـTTS)\nسطر أول\n\n[long pause]\n\nسطر تاني\n\n[long pause]\n\nسطر تالت\n')
    r = sh([sys.executable, handoff, str(nob)])
    ok = r.returncode == 1 and 'beats' in r.stdout
    results.append((ok, 'بلوك صوت من غير جدول beats مرفوض', 'SCRIPT-HANDOFF', 'rc=1', f'rc={r.returncode}', r.stdout.strip()[:160]))
    print(('  ok   ' if ok else '  FAIL ') + f'من غير beats: متوقع rc=1، طلع rc={r.returncode}')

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


    print('== LIVE-QUALITY: جودة النشر على كل منصة (أمره 5 ديسمبر)')
    lq_head = ('# حزمة اختبار\n\n**الحالة:** منشور ✅ — 2026-12-05 21:00\n**تاريخ النشر:** 2026-12-05\n'
               '**المنصات:** يوتيوب (Shorts) + إنستجرام (Reels) — نفس الماستر.\n')
    lq_ok = lq_head + '**فحص الجودة على المنصات:** يوتيوب: حدة PASS | صوت PASS | غلاف PASS | أول فريم PASS — إنستجرام: حدة PASS | صوت PASS | غلاف PASS | أول فريم PASS\n'
    write('published/_st-lq-ok.md', lq_ok)
    expect('المنصتين عدّوا الأربعة', 'LIVE-QUALITY', 'published/_st-lq-ok.md', pf.PASS, 'كل المنصات عدّت')
    lq_fail = lq_head + '**فحص الجودة على المنصات:** يوتيوب: حدة PASS | صوت PASS | غلاف PASS | أول فريم PASS — إنستجرام: حدة PASS | صوت FAIL (مش متزامن) | غلاف PASS | أول فريم PASS\n'
    write('published/_st-lq-fail.md', lq_fail)
    expect('FAIL من غير دليل', 'LIVE-QUALITY', 'published/_st-lq-fail.md', pf.FAIL, 'دليل')
    ev_mp4 = ROOT / 'published/_st-lq-evid.mp4'
    ev_png = ROOT / 'published/_st-lq-evid.png'
    mp4(ev_mp4); TMP.append(ev_mp4)
    png(ev_png, 1080, 1920); TMP.append(ev_png)
    lq_ev = lq_fail + '**الملف:** `published/_st-lq-evid.mp4`\n**دليل الفشل:** published/_st-lq-evid.png — published/_st-lq-evid.mp4\n'
    write('published/_st-lq-fail-ev.md', lq_ev)
    expect('FAIL مع دليل = تحذير مش وقف', 'LIVE-QUALITY', 'published/_st-lq-fail-ev.md', pf.WARN, 'إنستجرام — صوت')
    write('published/_st-lq-fail-dec.md', lq_ev + '**قرار صاحب الحساب على الفشل:** كمّل، الفرق مش باين على الموبايل\n')
    expect('FAIL ودليله وقراره', 'LIVE-QUALITY', 'published/_st-lq-fail-dec.md', pf.PASS, 'قراره')
    write('published/_st-lq-note.md', lq_head + '**فحص الجودة على المنصات:** يوتيوب: حدة NOTE | صوت PASS | غلاف PASS | أول فريم PASS — إنستجرام: حدة NOTE | صوت PASS | غلاف NOTE | أول فريم PASS\n')
    expect('ملاحظات بس = مفيش تحذير', 'LIVE-QUALITY', 'published/_st-lq-note.md', pf.PASS, 'كل المنصات عدّت')
    lq_missing = lq_head + '**فحص الجودة على المنصات:** يوتيوب: حدة PASS | صوت PASS | غلاف PASS | أول فريم PASS\n'
    write('published/_st-lq-missing.md', lq_missing)
    expect('منصة من غير نتيجة', 'LIVE-QUALITY', 'published/_st-lq-missing.md', pf.FAIL, 'إنستجرام: مفيش نتيجة')
    write('published/_st-lq-none.md', lq_head)
    expect('مفيش سطر فحص جودة', 'LIVE-QUALITY', 'published/_st-lq-none.md', pf.FAIL, 'مش موجود')
    lq_old = lq_head.replace('2026-12-05', '2026-12-03')
    write('published/_st-lq-old.md', lq_old)
    expect('منشور قبل البوابة', 'LIVE-QUALITY', 'published/_st-lq-old.md', pf.NA, 'قبل ما البوابة')

    print('== SKILLS-OK: السجلين الاتنين (skills/ + .claude/skills)')
    expect('السجلين موجودين ومتوثقين', 'SKILLS-OK', 'queue/_st-read.md', pf.PASS, '.claude/skills')

    print('== SCRIPT-STANDARD: معيار السكريبت السبعة (أمر صاحب الحساب 15 ديسمبر 2026)')
    ss_good = (
        '# سكريبت اختبار المعيار\n\n'
        '- **الطول:** 24 ثانية\n'
        '- **أساس الخبر:** إعلان OpenAI يوم 2026-12-14 (https://example.com/skydive)\n\n'
        '## نص الصوت (انسخه زي ما هو)\n\n```text\n'
        'OpenAI نزّلت Skydive: الماك بيتشغل بصوتك.\n\n[long pause]\n\n'
        'بياخد فيديو مباشر للشاشة بدل سكرين شوت، وأسرع من عشرة مرات.\n\n[long pause]\n\n'
        'بس ده للي مشترك Pro على الماك، مش مجاني.\n```\n\n'
        '## المشاهد\n\n| # | نص الصوت | ملاحظة بصرية | المود |\n|---|---|---|---|\n'
        '| 1 | OpenAI نزّلت Skydive: الماك بيتشغل بصوتك. | الماوس بيتحرك لوحده والكلام بيتكتب | تركيز |\n'
        '| 2 | بياخد فيديو مباشر للشاشة بدل سكرين شوت، وأسرع من عشرة مرات. | سكرين شوت بتتشطب وبدالها فيديو متصل | شرح هادي |\n'
        '| 3 | بس ده للي مشترك Pro على الماك، مش مجاني. | كلمة Pro وعلامة دولار جنبها | حسم |\n\n'
        '## العنوان والكابشن\n\n- **كابشن إنستجرام:** الماك بيتشغل بالكلام\n\n'
        '## المصادر\n\n- صفحة الشركة: https://example.com/skydive — أسرع من عشرة مرات، للـPro (2026-12-14)\n'
    )
    write('queue/_st-ss-good.md', ss_good)
    expect('سكريبت مطابق للمعيار', 'SCRIPT-STANDARD', 'queue/_st-ss-good.md', pf.PASS, 'القواعد السبعة')
    write('queue/_st-ss-dup.md', ss_good.replace(
        'بس ده للي مشترك Pro على الماك، مش مجاني.',
        'بياخد فيديو مباشر للشاشة بدل سكرين شوت، وأسرع من عشرة مرات.'))
    expect('سطر مكرر = فكرة مش جديدة', 'SCRIPT-STANDARD', 'queue/_st-ss-dup.md', pf.FAIL, 'مفيش فكرة جديدة')
    write('queue/_st-ss-screen.md', ss_good.replace('| 3 | بس ده للي مشترك Pro على الماك، مش مجاني. | كلمة Pro وعلامة دولار جنبها | حسم |',
                                                    '| 3 | سطر تالت مختلف تماماً عن اللي فوق | — | حسم |'))
    expect('سطر بلا صورة = مرفوض', 'SCRIPT-STANDARD', 'queue/_st-ss-screen.md', pf.FAIL, 'مالوش صف')
    write('queue/_st-ss-num.md', ss_good.replace('## المصادر', '## ملاحظات').replace(
        'بياخد فيديو مباشر للشاشة بدل سكرين شوت، وأسرع من عشرة مرات.',
        'بياخد فيديو مباشر للشاشة، والموديل ستميه وستة وعشرين جيجا.'))
    expect('رقم بلا مصدر = مرفوض', 'SCRIPT-STANDARD', 'queue/_st-ss-num.md', pf.FAIL, 'من غير قسم')
    write('queue/_st-ss-words.md', ss_good.replace('- **الطول:** 24 ثانية', '- **الطول:** 40 كلمة'))
    expect('طول بالكلمات = مرفوض', 'SCRIPT-STANDARD', 'queue/_st-ss-words.md', pf.FAIL, 'مش بالثواني')
    write('queue/_st-ss-atomic.md', ss_good.replace('OpenAI نزّلت Skydive', 'الشركة نزّلت Skydive').replace('إعلان OpenAI يوم', 'إعلان الشركة يوم'))
    expect('وحدة ذرية مقسومة = مرفوض', 'SCRIPT-STANDARD', 'queue/_st-ss-atomic.md', pf.FAIL, 'وحدة ذرية مقسومة')
    write('queue/_st-ss-cap.md', ss_good.replace('- **كابشن إنستجرام:** الماك بيتشغل بالكلام',
                                                '- **كابشن إنستجرام:**\n  الماك بيتشغل بالكلام؟\n  والكلام بيشتغل و'))
    expect('كابشن سطرين وترقيم = مرفوض', 'SCRIPT-STANDARD', 'queue/_st-ss-cap.md', pf.FAIL, 'سطر واحد')
    import script_standard as ss
    twin = ss_good.replace('بس ده للي مشترك Pro على الماك، مش مجاني.', 'ومش هتلاقي الحكاية دي في مكان تاني خالص.')
    hits = ss.check_text(twin, None, peers=[('episode-99.md', ss_good, None)])
    ok = bool(hits) and any('نفس التمبلت' in m for _, m in hits)
    results.append((ok, 'نفس التمبلت بكلام جديد = مرفوض', 'SCRIPT-STANDARD', 'FAIL', 'FAIL' if ok else 'PASS',
                    '; '.join(m for _, m in hits)[:160]))
    print(('  ok   ' if ok else '  FAIL ') + 'نفس التمبلت بكلام جديد: متوقع FAIL')
    print('         ← ' + '; '.join(m for _, m in hits)[:200])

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
