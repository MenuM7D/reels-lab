---
id: reference-channels
type: procedure
---
# Reference channels (owner standing order, Dec 3 2026)

The owner gives us channels whose reels we watch and study one by one. The point is ideas for the daily scans and for new videos: hook, structure, format, pacing, why it works. Ideas are ours. We never copy footage, script, wording or layout.

## Rules
- Public viewing only. No sign-in, no account, no cookies, no downloads of private content. If a page needs a login, note that and move on.
- **الملاحظة بتتكتب للاكتشاف مش للريل** (٢٩ ديسمبر 2026): اللي بيتسجل هو اللي بيغيّر فرضية، ومكانه `ideas/format-findings.md` بالأرقام والتاريخ. الريل بياخد ملاحظة لوحده **بس لما يغيّر فرضية**؛ غير كده الأرقام بتتجمع في صف واحد جوه الملاحظة. السبب إن القراءة من الجريد والكابشن بس (من غير فتح فيديو) مابتديش «أول ثانيتين» ولا نغمة ولا إيقاع، فملاحظة لكل ريل بتطلع ملاحظة عن الكابشن مش عن الفيديو.
- Daily scans (the scheduled idea runs) read this list first. Which run does what is in "Daily schedule" below. What they learn becomes a concrete idea for our channel in our own style.
- Every new video's `out/review.json` carries a `REFERENCE-INSPIRATION` entry: the reference (channel @handle, `ref-NN` or link) and how our version differs, or `none:` plus a reason. Gate: REFERENCE-INSPIRATION (report mode first).
- Media stays local and gitignored (`reference/*.mp4`). Only notes are committed, and notes hold our own words, not transcripts.
- The owner keeps adding channels. Add each one to the list below the day he sends it, with the date.
- **الكونفيج بيشيل لوجين، مش مجرد متصفح** (29 ديسمبر 2026، بعد غلطة الوكيل اللي بيمسح القنوات): قبل أي منصة على أي كونفيج، **اتأكد مين مسجّل دخول عليه**. ومفيش **قراءة عامة لمنصة على كونفيج مسجّل دخول عليها**. والجلسة اللي اتفتحت لموقع **مش بتتنقل لموقع تاني** من غير التشييك ده.
- **أي قاعدة شغل حول بتسمّي الحاجة اللي ممنوع تلمسها في نفس الجملة اللي بتقول المطلوب** — وإلا الحل هيعمل مشكلة تانية. (قاعدة «جرّب كونفيج تاني» اتكتبت لصفحة بيضا وماقالتش إيه تاني ممكن يكون على الكونفيج، فالحل خلق فشل جديد.)

## Daily schedule (owner, Dec 3 01:44, Cairo time)
- 14:10 run: the dedicated deep pass over ALL reference channels. Study each video one by one (a note per video), take our own ideas, never copies.
- 02:10, 08:10 and 20:10 runs: only check each channel for new videos (list them in the channel note as "new, not studied yet"); no deep study.
- The deep pass studies new videos first, then the least recently studied ones.

## Channel list
| handle | platform | added | by | status |
|---|---|---|---|---|
| @abdallah.khraisat | TikTok, https://www.tiktok.com/@abdallah.khraisat | 2026-12-03 | owner (WhatsApp 00:38) | to study (owner: "very good channel") |
| @meftah.ai | TikTok, https://www.tiktok.com/@meftah.ai | 2026-12-03 | owner (WhatsApp, via main) | learning channel - to study |
| khaam.hq | Instagram, https://www.instagram.com/khaam.hq/ | 2026-12-03 | owner (WhatsApp, via main) | learning channel - to study |
| contentlab.cc | Instagram, https://www.instagram.com/contentlab.cc | 2026-12-05 | owner (via main, 4:25 AM) | learning channel - to study (owner called it "excellent", his words 2026-12-05 04:25) |
| jesserurka | Instagram, https://www.instagram.com/jesserurka | 2026-12-05 | owner (via main, 4:50 AM) | learning channel - to study (notes: `reference/channels/jesserurka.md`; his reel is reference video 02) |

Learning channels (the owner's own label, Dec 3): @meftah.ai and khaam.hq are added to learn from - hooks, structure, format - exactly like the other entries, with our own ideas and no copying. Links are as the owner supplied them; neither page could be opened from the agent side when added (TikTok timed out, Instagram refused the fetch), so the handles are recorded unverified and the first study pass confirms them.

## Study note format
Notes live in `reference/channels/<handle>.md`, one section per reel, newest first.

```
### <date studied> <reel link or id> (<duration>)
- Hook (first 2 s): what is on screen and said, why it stops the scroll
- Structure: beats in order with rough times, where the payoff sits
- Format: layout, type, colour, motion, real visuals used, captions
- Why it works: one or two sentences
- Idea for us: a concrete idea in our style (character, bespoke environment, Egyptian Arabic)
- How ours would differ: what we change so it is not a copy
```

## Where this connects
- **This file is the single home for channel notes** (owner decision, 5 Dec 2026 06:43). Notes on channels and on the single videos he sends live here, in the note format below — there is no second notes file. Duplicates were removed on 5 Dec 2026: the old pointer to a second notes file was dead, and there is no second notes file.
- `reference/videos/README.md`: the list of the single videos the owner sends (files are local and gitignored); the notes themselves go in this file.
- `docs/hooks-and-algorithm-2026-11-30.md and the daily scan notes`: trends from the daily scans. Cite the reference note a trend idea came from.
- the m7d-character repo carries the REFERENCE-INSPIRATION gate (tools/preflight.py).
