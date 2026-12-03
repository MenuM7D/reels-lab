# YouTube agent skill (third-party, local install)

Installed 2026-12-03 from https://github.com/Jakeschincariol/youtube-agent-skill at commit `a2feb2104981a375ffd4f87ee04f4f5344ac43c6`, MIT, stdlib-only python. The skills live in `.claude/skills/` so Claude Code loads them; source, pin and vetting are in `.claude/skills/THIRD_PARTY.md` and `skills/THIRD_PARTY.md`.

## How we use it here
- **Order matters.** Start with `/yt-retention`, `/yt-shorts`, `/yt-edit`, `/yt-chapters`. They work on things we actually have: a Studio retention export, a Shorts package, an edit pass, chapter markers.
- **Ignore the hook and title scores on Arabic until they are tested.** `hookscore.py` and `title.py` are tuned on English hooks and English title patterns. Their numbers on an Egyptian Arabic hook or title mean nothing yet: run them for reference, never to choose between two Arabic options, and never quote a score as a reason. If we want scoring, it has to be tested against our own published results first.
- **Drafts only.** Nothing in this skill set publishes, uploads or touches an account. Output is a draft for the owner: a retention read, a package, an edit list. Publishing stays with the publishing skills and the owner's approval.
- **The character repo owns production.** These skills do not change how a video is made (`m7d-character`): script format, voice, pacing, render and export rules stay there. Anything a yt-* skill proposes is a suggestion to that pipeline, not a rule over it.
- **Numbers rule.** Nothing here licenses inventing a number. If a skill's output needs a figure we cannot source, it does not go in.

## What each one is for
| skill | use it for |
|---|---|
| yt-retention | read a Studio retention export, say where viewers leave and what to change |
| yt-shorts | Shorts packaging and settings |
| yt-edit | find dead air and tighten an edit |
| yt-chapters | chapter markers from a transcript |
| yt-audit | channel-level audit |
| yt-package | title, description, thumbnail text as one package |
| yt-plan | plan a channel's next videos |
| yt-script | script structure |
| yt-seo | keywords and search-side metadata |
| yt-comment | comment handling |
| yt-viral | swipe-file and pattern study |
