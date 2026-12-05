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
**التعريف النهائي لشكل السكريبت الصوتي — بيجمع قاعدتين مع بعض (5 ديسمبر 2026):**
1. **النص متصل في فقرة واحدة** بالعامية المصرية، **مش مقسوم لمشاهد**. تقسيم المشاهد داخلي للسكريبت البصري والتوقيت بس (قاعدته 29 نوفمبر 2026 — `knowledge/procedures/elevenlabs-voice-on-phone`: «one continuous text, not split per scene»).
2. **`[long pause]` تاجات جوه النص المتصل** — تاج تنسيق في ElevenLabs v3، مش كلام بيتقال ولا تقطيع لمشاهد، وبيتفضل في النص وممنوع يتشال (تصحيحه 5 ديسمبر 2026، 12:58).
3. **جدول المشاهد (الـbeats) بعده** — `#` / `نص الصوت` / `ملاحظة بصرية` / `المود`: للصورة والمود بس، ومش طريقة لتقسيم النص.
4. **بدون تشكيل كامل** — التشكيل الكامل بيخلي ElevenLabs يقرا فصحى (قاعدته 29 نوفمبر). التشكيل بس على كلمات محتاجة نطق (براندات، ومصطلحات إنجليزي مكتوبة صوتيًا).
5. **إعدادات الصوت في رسالة التسليم** (Haytham، Stability 0.40، Similarity 0.75، الموديل) — مش جوه السكريبت.
6. **قبل النص الكامل، سطر تجربة واحد** يتولّد ويتشاف (قاعدته 29 نوفمبر).

بوابة `VOICE-SCRIPT` بتتحقق من 1–4 ميكانيكيًا: تقسيم مشاهد أو لستة = FAIL، تشكيل كامل = FAIL، و[long pause] أقل من اتنين = FAIL. و5–6 في إجراء التسليم (`tools/script_handoff.py`).
- بعده الكابشن لكل منصة، والمصادر، وحدود الصدق (إيه اللي ما اتجرّبش).
- جملة اليوزر الثابتة **كليب منفصل ومابتدخلش نص الصوت أبدًا**. نص الجملة نفسه وصياغته مصدره الوحيد `docs/mesh3arf-voice.md` (مش هنا) — الملف ده بيحكم الإنتاج بس.
- المصطلحات التقنية بتفضل لاتينية في نص الصوت (AI، ChatGPT، prompt، index، select)، والأرقام بالكلمات، ومفيش إيموجي في بلوك الصوت.

**شكل السكريبت إلزامي — مفيش سكريبت صوت بره الشكل ده (5 ديسمبر 2026):**
```
## نص الصوت (انسخه زي ما هو)

```text
<النص المتصل بالعامية — و[long pause] جوه النص في مكان السكتة>

[long pause]

<باقي النص المتصل>
```

## المشاهد
| # | نص الصوت | ملاحظة بصرية | المود |
|---|---|---|---|
| 1 | <الجزء من النص> | <إيه اللي على الشاشة> | <المود> |
```
**الشكل اللي الأرتيفاكتس الحقيقية استخدمته — تحقيق 5 ديسمبر 2026 من الملفات نفسها:**
- **الدليل:** `scripts/launch-01-five-stages-ai.md` لـ`scripts/launch-06-grandma-ai.md` (آخر تعديل 30 نوفمبر 2026، والستة بنفس الشكل). و`scripts/001`–`003` (نفس اليوم) كانوا بشكل أقدم — جدول بالثواني (`الثواني / الكلام / على الشاشة / الصورة`) — واتسابوا لصالح الشكل اللي تحت.
- **النص بيتحط جوه بلوك كود** تحت عنوان «## نص الصوت (انسخه زي ما هو)» — عشان اللي بيحوّل ينسخه زي ما هو من غير ما يلمس حاجة.
- نفس النص المتصل، و`[long pause]` بين أجزائه (تاج ElevenLabs v3، بيفضل في النص). الأرتيفاكتس كانت بتسمي كل جزء «مشهد» وتكتبه في سطر — **التسمية دي اتصلحت**: النص متصل والتقسيم داخلي.
- **ملاحظة مع البلوك:** «لو هتولّد مشهد مشهد، كل سطر لوحده في توليدة».
- **بعده جدول المشاهد بأربع أعمدة:** `#` / `نص الصوت` / `ملاحظة بصرية` / `موود`. (نفس جدول «السطر / ملاحظة الصورة / المود» بأسماء تانية — الاتنين بيعدّوا البوابة.)
- **المود:** الأرتيفاكتس استخدمت تاجات لاتينية قصيرة — `q`، `sweat`، `dizzy`، `anger`، `sparkle_eyes`، `heart_eyes`، `none`. الحزم الجديدة بتكتب وصف عربي («شرح»، «حماس هادي»). العمود إجباري، والقيمة لازم تبقى مفهومة لمين بينفّذ.
- **إعدادات الصوت مش جوه السكريبت:** الأرتيفاكتس كانت بتقول «الصوت: Haytham. الإعدادات بتتبعت في رسالة التسليم، مش جوه الملف». القاعدة: إعدادات الـTTS (الصوت، Stability، Similarity، الموديل) بتروح في رسالة التسليم مع الملف، ومابتدخلش جوه السكريبت.

- **ممنوع** قائمة سطور خام من غير قسم «بلوك الصوت»/«نص الصوت» ومن غير جدول المشاهد.
- **ممنوع** جوه بلوك الصوت: أي قوس غير `[long pause]` (توجيه أداء أو موسيقى)، أو أي رقم بعلامة (الأرقام بالكلمات)، أو إيموجي، أو سطر توجيه بين قوسين.
- الإنترو والأوتر الثابتين كليبين منفصلين ومابيدخلوش بلوك الصوت.
- البوابة `VOICE-SCRIPT` في `tools/preflight.py` بتفشل على أي واحدة من دول، و`tools/preflight_selftest.py` بيثبت الحالات.

**تسليم أي سكريبت صوتي للتحويل — الشكل إجباري، مفيش استثناء (أمر صاحب الحساب 5 ديسمبر 2026، 12:55):**
- أي سكريبت بيتسلم لحد يتحوّل لصوت (تسجيل بصوته، TTS، أي أداة) **لازم** يكون بالشكل اللي فوق: بلوك صوت + `[long pause]` بين المشاهد + جدول beats بعمود المود. **ممنوع تسليم نص خام**، حتى لو اللي طلبه قال «ابعتلي النص بس عشان ألزقه في الأداة».
- **السبب في سطر:** النص الخام بيتوه منه ترتيب المشاهد والفواصل وجدول الـbeats، واللي بيستلمه بيسجّل ترتيب تاني غير اللي اتعتمد.
- **التسليم = البلوك كامل بالفواصل:** `[long pause]` بتفضل في النص (تاج ElevenLabs v3)، وممنوع تتشال في أي مرحلة قبل التحويل أو بعده.
- **التسليم رسالة واحدة فيها السطور والفواصل بس (أمره 5 ديسمبر 2026، 13:00، واتأكد منه بنفسه 13:01:02):** اللي بيتبعت له على واتساب هو **النص بس — السطور والفواصل**، خلاص. **من غير العنوان «## بلوك الصوت (جاهز للـTTS)»**، ومن غير جدول الـbeats، ومن غير أي كلام حواليه. جرّب التلاتة وقال على السطور لوحدها «بالظبط كدا». **العنوان وجدول المشاهد مكانهم الأرتيفاكت في الريبو**، مش الرسالة. أي شرح أو إعدادات صوت رسالة منفصلة، قبلها أو بعدها.
- **الطريقة الوحيدة المسموحة للتسليم:** `python3 tools/script_handoff.py <الملف>` بيطبع **السطور والفواصل بس** — مفيش عنوان ولا جدول ولا ملاحظات. وجدول المشاهد بيتقرا من الأرتيفاكت أو بـ`--beats` للصورة، ومش بيتبعت في رسالة التحويل. لو الملف مش بالشكل، الأداة **بترفض** وبتطبع أسباب الرفض، ومش بتطبع ولا سطر من السكريبت — يعني مفيش نص خام بيخرج منها. مفيش فلاج بيتخطى التشيك.
- الأداة بتستخدم نفس تشيك بوابة `VOICE-SCRIPT` (نسخة واحدة من القاعدة)، و`tools/preflight_selftest.py` بيثبت حالتين: خام مرفوض، وشكل صح بيعدّي.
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

## ز) تقسيم سطور الكابشن (منقولة من docs/publishing-rule.md، 5 ديسمبر 2026)
**القاعدة:** الكابشن بيتقسم سطور قصيرة بإيدينا — سطر واحد لفكرة واحدة، أقصى 45 حرف للسطر، وأول سطر هوك قصير (25 حرف أو أقل هو الأضمن) عشان يظهر كامل قبل «المزيد» من غير لف. **ومفيش لاتيني في نص الكابشن:** الكلمة الإنجليزية أو المصطلح التقني بيتكتب بالحرف العربي زي ما بيتنطق (Claude ← كلود، skill ← سكيل) — والاستثناءات المسماة بس (دلوقتي `SEO` لوحده، في سطر قصير ومكانه أول السطر أو آخره) والوسوم تفضل لاتيني؛ وأي استثناء جديد بموافقته هو. كده مفيش لاتيني يتقطع ولا سطر يتلف لما المنصة ترتّب النص.

**السبب:** صاحب الحساب شاف كابشن متلخبط على موبايله (5 ديسمبر 2026) ورفضه، وبعدها حدد الحل: «خلي الكلام الانجليزي عربي ف الكابشن عادي» (كلود وسكيل)، واستثنى «seo» بس («وال seo بس الي زي ما هي»). البوابة `CAPTION-LINES` في reels-lab بتفشل على السطر الطويل وعلى الكابشن الفقرة الواحدة.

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

## Dec 5 12:28 owner rules for TikTok, mirrored from reels-lab (commit e14c68a)

The owner asked for TikTok in the publishing set, studied to the same depth as YouTube and Instagram. Five things are settled and apply from now; four stay open until the study and the emulator test land. Nothing in the open list may be filled in by guesswork in either repo.

**Settled five:**
1. **TikTok is an official publishing platform** for the project, alongside YouTube Shorts and Instagram Reels. Every new package counts all three.
2. **Account identity:** `@mesh3arf.official` (same brand name as `docs/mesh3arf-voice.md`).
3. **Format:** 9:16 vertical, 1080×1920, from the same clean master with no watermark. A file carrying another platform's watermark is never used.
4. **The AI-generated-content label is a required step on TikTok**, the way it already is on Meta. It is recorded in the package as a step that was done, not just written down.
5. **Slot:** the same slot as the other platforms, one video a day at 21:00 Cairo. TikTok gets no separate slot.

**Now settled from the TikTok study (5 Dec 2026, `docs/tiktok-study-2026-12-05.md`; full detail in `docs/publishing-quality-per-platform.md` section 3):**
- **Caption:** 4,000 characters in the app, 2,200 if any tool or API touches it. Hook in the first line (under 60 characters), then a sentence or two carrying the search words, 150-400 characters total. Hashtags sit inside the caption and count against the 4,000.
- **Hashtags:** exactly 5; a sixth turns into plain text. Five slots, one job each: topic anchor, Arabic niche, Arabic broad, today's verified trend, our series tag. `#fyp`, `#foryou` and `#viral` are banned. Verify each tag inside the app on publish day.
- **Cover:** the same 9:16 cover, title 3-5 big words in the middle, nothing below 400px and nothing on the right 150px (the feed covers them); the profile grid crops 3:4, about 240px off the top and bottom, the same number as Instagram, so one design serves both.
- **AI label:** mandatory here (our voice is generated and realistic), from the publish flow itself: app Next - More options - AI-generated content; web See more - the option. TikTok says it does not affect distribution, and an automatic label cannot be removed.
- **Audio:** a Business account only sees the Commercial Music Library, and that licence lives inside TikTok and CapCut only, so the shared master is never built on a CML track. Never lay a trending sound over our voiceover.
- **Scheduling:** TikTok Studio on the web, up to 10 days ahead, videos only. Slot stays 21:00 Cairo, provisional until Studio's follower-activity tab gives real numbers.
- **Account type: Personal, the owner's decision 5 Dec 2026** (Business needs verification documents and he wants that later). There is no bio link before 1,000 followers, so **the TikTok call to action is a comment word, never a bio link**. That reverses once the account passes 1,000 followers and a link exists.
- **Audio: the default is still no trending sound on TikTok; one trial is open** (the owner, 5 Dec 2026: "if something helps the climb through engagement, try it"). The video goes out as the master. The trial: the first video uploaded to TikTok gets one trending sound added in the app, once, and the package records the sound name and states that the TikTok copy is not the master. We judge it afterwards on TikTok views against the same video on YouTube and Instagram, completion in TikTok analytics, traffic sources (For You, sound page, search, profile), and saves/shares/comments. Why it stays a trial and not a rule: the master has one sha256 that gets verified, an in-app sound breaks that match, the sound is not recorded in the package and cannot be checked after publishing, and a trending sound sits over a voiceover. One video cannot settle it; it only tells us whether the trial is worth repeating.

**Open, kept open on purpose:**
- **Transport:** whether a video can be published from the TikTok app inside the cloud emulator. It is under test right now. No method is written and no route is proven.
- The study's own honest gaps stay visible: no official TikTok cover spec and no grid-crop number from TikTok (3:4 and 240px are secondary sources), no published app upload size limit, 60fps in the app is undocumented, the five-hashtag cap was applied without a formal announcement, and the 4,000 caption limit dates from an August 2023 change with no current help page repeating it.

**Rule until then:** nothing gets published on TikTok, and no package may be marked ready for TikTok.

**What to copy into `m7d-character`:** these five facts and the open list, into the same places the YouTube and Instagram publishing rules already live (the platform list wherever platforms are enumerated, and the AI-label step wherever the publish checklist is written). Keep the open list visible there too, so no agent fills the transport in on its own.
