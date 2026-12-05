# قواعد الإنتاج (نص كامل) لتنقل لمشروع m7d-character

**الحالة:** نسخة نقل مؤقتة، 1 ديسمبر 2026. حسب قرار صاحب الحساب (عبر Main، 01:10) المالك الوحيد لقواعد الإنتاج هو مشروع `m7d-character` (كيف الفيديو بيتعمل). الملف ده بيجمع **النص الكامل بالحرف** لكل قاعدة إنتاج كانت جوه `reels-lab`، عشان تتنقل هناك من غير أي ضياع. بعد ما تتنسخ في `m7d-character`، الأماكن الأصلية هنا بتفضل فيها إشارة لهناك، والنص الكامل يتشال من هنا في commit لاحق (التاريخ بيحفظ كل حاجة).

**قرارات 1 ديسمبر 2026 (اليوزر عبر Main):** مفيش طول ثابت (بند 4 والبند 3 في «قواعد لكل فيديو» اتلغوا)، الإنترو الثابت بيفضل على كل فيديو، الـfps 30 افتراضي و60 للنهائي لو الحجم يسمح. **قرارات 01:24:** الكراكتر V7 المرسوم هو الرسمي (بند 6 تاريخ فقط)، والسكريبتات القديمة أرشيف. **مثال غلاف ai_day1 اتحسم (01:31): «توقعت / حصل».** مفيش حاجة مفتوحة. التفاصيل في `OWNERSHIP.md`. النص تحت بالحرف زي ما كان (للتاريخ) وبعض بنوده اتغيّر بالقرارات دي.

---

## أ) قواعد من README (بند 4 و5 و6 و9)
4. **الطول أقل من 30 ثانية** (سقف 35).
5. **مصري عامي** + كابشن محروق على الفيديو + هوك في أول ثانية (مفيش مقدمة).
6. **الكراكتر:** النسخة الواقعية (V5) بس. النسخة الكرتونية اتلغت بقرار صاحب المشروع يوم 30 نوفمبر 2026 — متستخدمهاش.
9. **ماستر واحد نضيف** 1080×1920 بدون أي ووترمارك، وكابشن/هاشتاجات مختلفة لكل منصة.

## ب) قواعد لكل فيديو (من docs/content-strategy.md)
1. هوك في أول ثانية: سؤال / رقم / نتيجة. مفيش "أهلاً".
2. كابشن محروق على الفيديو (80% بيتفرجوا بدون صوت).
3. أقل من 30 ثانية، وإيقاع كتس كل 3–5 ثواني.
4. نهاية بسؤال أو مفاجأة تخلّي الناس تعلّق.
5. ماستر واحد نضيف، وكابشن مختلف لكل منصة.

## ج) سكريبت: ما كان مكتوب في README (قواعد الشغل)
- أي سكريبت جديد يتحط في `scripts/` بترقيم متسلسل، وفيه: الهوك، المشاهد بالثواني، الكلام، على الشاشة، الكابشن، ومقياس النجاح.

## د) شكل السكريبت وقواعد نص الصوت (تعليمات صاحب الحساب في المحادثة، مسجّلة في ملاحظات المشروع، مش في ملف سابق)
- بلوك صوت عربي نضيف جاهز للـTTS: سطر واحد لكل مشهد، و`[long pause]` بين المشاهد.
- بعده جدول الـbeats (السطر / ملاحظة الصورة / المود)، وبعدها الكابشن لكل منصة، والمصادر، وحدود الصدق (إيه اللي ما اتجرّبش).
- جملة اليوزر الثابتة **كليب منفصل ومابتدخلش نص الصوت أبدًا**. نص الجملة نفسه وصياغته مصدره الوحيد `docs/mesh3arf-voice.md` (مش هنا) — الملف ده بيحكم الإنتاج بس.
- المصطلحات التقنية بتفضل لاتينية في نص الصوت (AI، ChatGPT، prompt، index، select)، والأرقام بالكلمات، ومفيش إيموجي في بلوك الصوت.
- كل ادعاء بمصدر، ولو الفكرة محتاجة تجربة فعلية نقول إن التجربة ما اتعملتش.

## هـ) مراجعة معاني الكلمات (للسكريبت والكلمات على الشاشة)
(النسخة الكاملة بالحرف من `docs/publishing-rule.md`. هي بتفضل كمان في `reels-lab` لأنها بتخص العنوان والكابشن والهاشتاجات.)

**القاعدة (تعليمات صاحب الحساب، 30 نوفمبر 2026، واتساب 17:44 و17:45):** قبل استخدام أي كلمة أو مصطلح — في الفيديو، الغلاف، العنوان، الكابشن، أو الهاشتاجات — لازم نفهم معناه بالظبط ونتأكد إنه بيتقرأ بالمعنى المطلوب عند الجمهور. **ممنوع أي كلمة عشوائية أو نص فاهمينها نص فهم.**

**إزاي بنطبقها:**
1. اكتب الكلمة ومعناها اللي إحنا قاصدينه في سطر واحد.
2. اسأل: القارئ المصري العادي هيقراها بنفس المعنى؟ ولا ليها معنى تاني؟
3. لو الكلمة ممكن تتقرأ بمعنى تاني أو ملهاش معنى واضح → تتغير، أو نسأل صاحب الحساب قبل ما نستخدمها.
4. الكلمات المتقابلة لازم تبقى **عكس بعض فعلًا** في المعنى، مش قريبة من بعض.

**المثال اللي خلى القاعدة توجد (غلاف فيديو ai_day1):**
- الغلاف الأول كان فيه كلمتين حسّ إنهم بيدّوا نفس المعنى، فطلب توضيح.
- **القرار النهائي:** الكلمتين **«توقعت / حصل»** هما المعتمدين، وصاحب الحساب راجعهم وأكد إنهم مظبوطين وإن اعتراضه الأول كان سوء فهم من ناحيته.
- الدرس: **لو كلمة ممكن تتقري بمعنى تاني، اسأل صاحب الحساب قبل ما تغيّر شغل معتمد** — التخمين في الاتجاهين بيضيّع وقت.

## و) مواصفات التصدير وفحصه (من docs/export-and-post-publish-checks.md، قسم 1 و4 و5)
### قبل التصدير
- **الأبعاد:** 1080×1920، نسبة 9:16، SAR 1:1، من غير rotation.
- **الفيديو:** H.264 High، progressive، 4:2:0، فريم ريت ثابت. 30 fps يكفي لمحتوانا (60 مش لازم).
- **البت ريت:** من 8 إلى 12 Mbps. توصية يوتيوب الرسمية لـ1080p: 8 Mbps (24/25/30 fps) و12 Mbps (48/50/60 fps). المصدر: https://support.google.com/youtube/answer/1722171. إنستجرام: تحت 25 Mbps والمتداول 8 إلى 12 (مصادر ثانوية: reeling.app، vidova.ai، makemoonshot.co).
- **اللون:** BT.709 صريح (وسم الملف يتأكد بـffprobe). يوتيوب بيفترض 709 لو غير محدد، لكن ai_four كان موسوم bt470bg.
- **الصوت:** AAC-LC، 128 kbps mono (توصية يوتيوب).
- **الملف:** moov في أول الملف، المدة أقل من 3 دقايق.
- **المنتصف الآمن:** الجملة والنص والعناصر المهمة في المنتصف. شبكة بروفايل إنستجرام 3:4 بتقص حوالي 240px من أعلى وأسفل، والفيد 4:5 حوالي 285px (lainagency.com، رقم من موقع ثانوي). الواجهة بتغطي الأسفل (حوالي 670px) واليمين (حوالي 120px) (revid.ai، تقريبي).
- **فحص:** `ffprobe` على الملف قبل الرفع، وتسجيل الأبعاد والبت ريت في ملف البيانات.

### السبب الجذري المؤكد لمشكلة ai_four
السبب الجذري المؤكد لمشكلة ai_four (1 ديسمبر 2026، من Main)
- **إنستجرام:** رافع الويب اختار افتراضيًا قص 1:1، فاتخزن الفيديو 720×720 بدل رأسي. **الحل:** قبل Share نضبط القص على 9:16 أو Original ونتأكد من معاينة كاملة الطول، وبعد النشر نتأكد إن الفيديو المخزّن رأسي (مش مربع).
- **يوتيوب:** المعالجة كانت سليمة. النعومة جت من التصدير بحوالي 1 Mbps.

### قواعد ثابتة
قواعد ثابتة من دلوقتي
1. نصدّر دايمًا بـ8 إلى 12 Mbps، ووسم BT.709 صريح، ومن الإطارات الأصلية (مش من نسخة مضغوطة قبل كده).
2. بعد النشر: نفحص على موبايل حقيقي (النسبة، الوضوح، الكابشن).
3. على يوتيوب: نستنى معالجة الـHD قبل ما نحكم على الجودة.
4. على إنستجرام ويب: القص 9:16 أو Original، والمعاينة كاملة الطول قبل Share، وبعد النشر نتأكد إن المخزّن رأسي.

## Dec 2 21:40 owner rules mirrored from m7d-character (commit 4fbf22b)
- Each video gets a bespoke physical place fitted to its own idea, a new metaphor every time. ai_day1 and ai_four are quality baselines to beat, never templates to reuse.
- Dark + neon glow only when the idea needs it and the brief says why; never on consecutive videos (gate NEON-DEFAULT).
- Every on-screen element has a one-line purpose; no progress bars, timelines, scrubbers, playheads or LED/decor strips (gate PURPOSE-ONLY).
- A video deleted from the platforms and rebuilt later keeps its row in the structure log, flagged superseded (history and numbers stay).
- Publishing stays strictly 60fps. The character has no glow.
Before queueing a video here, confirm those gates passed in m7d-character preflight.

## Dec 3 owner rules mirrored from m7d-character (commit b297035)
- Reference channels: the owner gives channels to learn from (first: @abdallah.khraisat on TikTok). Watch their reels one by one, public viewing only, no sign-in, one study note per reel (hook, structure, format, why it works, an idea for us, how ours differs), ideas are ours and never copies. List and note format: docs/reference-channels.md. Daily scans read this list first.
- Published-video lessons: captions stay at y 260 or lower (safe area); status stamps (OFF) never cover labels; the content area is never empty (first element within 1.0 s, no gap over 1.5 s); a caption change means re-render, re-encode and a new sha256 in the package text.
- motion_check fix: edge frames and masked slide samples no longer leak into the pulse measure; real pulses still fail.
- Large upload files go to the publisher as split parts (`split -b 12700000`, `.part1.bin` / `.part2.bin`) with the full-file sha256 and the reassembly command `cat part1 part2 > file.mp4`.
- New preflight gates in m7d-character: REFERENCE-INSPIRATION and CONTENT-COVERAGE (report mode first).
