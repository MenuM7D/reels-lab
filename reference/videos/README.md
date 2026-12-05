---
id: reference-videos
type: procedure
---
# Reference videos the owner sends (owner standing order, Dec 5 2026)

Single videos the owner sends to learn from, the same way he sends channels in `docs/reference-channels.md`. Same rules: public viewing only, one note per video, our own ideas, never a copy of footage, script, wording or layout. The video files stay local and gitignored (`reference/videos/*.mp4`); only this note is committed.

## List
| # | file | sent | by | what it is |
|---|---|---|---|---|
| 01 | reference/videos/2026-12-05-ref-01.mp4 | 2026-12-05 04:26 (via main) | owner | 49.6 s, 478x850, 30 fps. Cartoon avatar talking in the lower half over full-screen recordings of real AI certification pages (LinkedIn Learning, Anthropic Claude Certified Architect, Google AI Essentials, AWS Certified AI Practitioner, IBM SkillsBuild), counted off as a numbered list; big bold captions with a yellow-green marker on the key words. |
| 02 | reference/videos/2026-12-05-ref-02.mp4 | 2026-12-05 04:50 (via main) | owner | 54.7 s, 720x1280, 30 fps. No presenter: designed mockup panels plus captions. Explains Git and GitHub to people building with AI ("vibe coding essentials") - big centred captions, one line at a time, one word in green, a green progress dot, one idea per held shot. It is jesserurka's own reel DfVpRJEmVAI. |
| 03 | reference/videos/2026-12-05-ref-03.mp4 | 2026-12-05 04:55 (via main) | owner | 48.5 s, 720x1280, 30 fps. Arabic tutorial on five text moves (Mask Reveal, Stagger, Whip Pan, Slice, Zoom Through), each one a numbered lower-third card; it is the source of the five moves now in the m7d-character engine. |

## 01 - sent 2026-12-05 04:26
- File: `reference/videos/2026-12-05-ref-01.mp4`, 9,443,802 B, sha256 aac7e7d7f2eae20775751fb2e35cde9ce7df5ecee9fcafe05598fc5ac83a4293. 49.6 s, 478x850, 30 fps, h264 + AAC.
- What it is: an AI-certifications listicle. A numbered count ("Number 1 ...") of certificates and badges, each item shown as a real screen recording of the credential page (LinkedIn Learning paths, Claude Certified Architect - Foundations, Google AI Essentials, AWS Certified AI Practitioner, IBM SkillsBuild), with a cartoon avatar gesturing in the lower half of the frame and the screen capture filling the top half.
- Style in one line: split-frame - real screen recording on top, talking avatar below - with a numbered list, big bold white captions and a yellow-green highlight box on the words that carry the point.
- How it holds attention: the list gives a reason to stay to the end; every item is a real page rather than a claim, so the proof is on screen; the caption rewrites the sentence on each cut, so it reads fine with the sound off.
- Watched from the file itself (six sampled frames across the 49.6 s). The audio track is present; I did not transcribe it.
- Idea for us: a numbered "X credentials/badges worth having" run in our own style - our character talking, real pages of the actual tools we use on screen, Egyptian Arabic captions with our own highlight treatment.
- How ours would differ: our character and its own environment, our own list and reasoning, our own wording and layout; no reuse of this video's script, captions or edits.

## 02 - sent 2026-12-05 04:50
- File: `reference/videos/2026-12-05-ref-02.mp4`, 8,334,875 B, sha256 80647f95a348744d90d012304a341771d634f161ff4276eb7c135acb294714b9. 54.7 s, 720x1280, 30 fps, h264 + AAC, English.
- What it is: a vertical explainer on what GitHub is and why it runs on Git, aimed at people who build with AI and were never taught the tooling. Its own caption calls it "Part 2: Vibe Coding Essentials". It is jesserurka's reel DfVpRJEmVAI (published 2026-11-04, 48K likes) - the same account now on the channel list in `docs/reference-channels.md`. The last shot is his own Instagram profile with a Follow button.
- Format: no presenter anywhere. No face, no avatar, no hands. The frame is designed mockup panels plus captions: a floating code window, a Finder window, a GitHub repo card, a commit graph with small avatar nodes, and a 3D-ish terrain with a green git line running through it. The screens are built for the story, not recorded off a real app.
- Captions: large, centred, one line at a time, with a single word in green. A small green progress element sits mid-frame.
- Structure as it reads on screen: the GitHub repo page ("and why") -> "GitHub runs on Git" -> "it starts with a commit" (a Claude Code terminal and the files it wrote) -> "to the last commit that worked" (a habits app) -> "a habit over" (3D terrain, 199%) -> "nobody showed you" (Finder) -> "of every file in your project" -> "that's your app's timeline" -> "it's gone" -> "and the whole timeline does the same in reverse" -> "a second" (branch graph) -> "and if not, like v1" -> "tell Claude" -> his profile card, "vibe coding essentials".
- Editing rhythm: one idea per shot on a held frame. The panel changes when the line changes; it is not a cut every two seconds. Sampled frames 3.5 s apart across the whole 54.7 s show 16 distinct panels and no presenter at any point.
- How it differs from 01: 01 is raw screen recordings of real credential pages with a cartoon avatar talking in the lower half, 478x850, 49.6 s. 02 is designed mockups with no presenter, 720x1280, 54.7 s. Different schools: 01 shows real pages and a face, 02 builds every screen for the story.
- What we can build today: the no-presenter caption-driven format; held frames with one idea per shot (our engine already locks the camera per scene); big captions with one word in the accent colour (our theme carries an accent); numbered parts and a comment-keyword CTA (we already use "اكتب skills في التعليقات"); real screen material where a real page helps.
- What we cannot build today: the floating panel look is only partly reachable - flat or 2.5D panels (skew, shadow, glow) composed from real screenshots with PIL and ffmpeg are doable, but the repo has no 3D renderer, so the 3D terrain and true depth shots are not.
- Not ours to copy: his script, his compositions and his wording. Ideas only, in our own style.

## 03 - sent 2026-12-05 04:55
- File: `reference/videos/2026-12-05-ref-03.mp4`, 2,734,372 B, sha256 015f7d4984623ded7e76c03ec6a6afba45b4b5841e1832e6ed7ade27b25dce0. 48.5 s, 720x1280, 30 fps, h264 + AAC.
- What it is: an Arabic tutorial on five text moves, told as a short story (chat bubbles, then each move demonstrated on a big Arabic word). Each move gets a numbered lower-third card with the Arabic name, the English name, and one line on how to do it.
- The five, in the order they appear on screen:
  - 01 كشف بالقناع - Mask Reveal: «طلع العنوان بحركة Mask Reveal من ورا».
  - 02 التتابع - Stagger: «دخل الحروف بحركة Stagger وحدة ورا وحدة».
  - 03 السحبة السريعة - Whip Pan: «انتقل بين المشاهد بـ Whip Pan مع Motion Blur».
  - 04 القص المايل - Slice: «قص الكلمة بخط مايل Slice وافتحها على اللي بعدها».
  - 05 الدخول في الحرف - Zoom Through: «سو Zoom Through داخل حرف الهاء للمشهد الجاي».
- The detail that matters (Zoom Through, about 31-36 s): the camera does not zoom into the word, it dives into the enclosed counter of one letter (the loop), which is filled with the red diamond mark, so the inside of the letter becomes the next scene. On-screen caption at the dive: «الكاميرا تدخل», then «ونطلع في المشهد الجاي». This is the exact behaviour our engine's `zoomThrough` is aiming at, and the reason a flat scale-up reads wrong.
- Why it is here: it is the video the owner sent at 04:55 on 2026-12-05 for the five moves that are now in the m7d-character engine, and he had to resend it because it could not be found anywhere. It is filed so it cannot be lost again.
- Watched from the file itself (frames sampled at 1, 3, 5, 8, 11, 14, 17, 20, 23, 26, 29, 31, 33, 35, 38, 43, 45 and 47 s). The audio track is present; I did not transcribe it.
- Ending: a lead-magnet card (براند «خام», «استلم ملفك المجاني») with a line saying the free file runs on a computer with a paid Claude subscription. The closing brand looks like the same «خام» as channel 3 in `docs/reference-channels.md`, but that is not confirmed, so it is not recorded as a fact. We do not chase the freebie: it needs a paid plan.
- Not ours to copy: the wording, the story, the cards and the edits. The moves themselves are technique, and our versions are already in our own engine with our own colours and timing.
