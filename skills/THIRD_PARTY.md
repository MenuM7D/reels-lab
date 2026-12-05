# Third-party skills

Every skill under skills/ is third-party, vetted before install (license allows free redistribution, contents read, no network calls or suspicious scripts) and documented here with its source and commit. skills/setup.sh verifies the set. Picked as the highest install-count vetted skill per category via `npx skills find` (owner order, WhatsApp Dec 2 18:37-18:41). The stage map (which skill when) is docs/SKILLS.md.

## instagram-reels-publishing
- Source: https://github.com/social-media-skills/skills (folder `skills/instagram-reels-publishing`)
- Commit when copied (2026-12-02): f28cef2b7067ec64e79c9d85421c022c06659e03
- License: MIT (skills/instagram-reels-publishing/LICENSE* kept in the folder)
- Why it is here: Reels publishing checklist and settings

## youtube-shorts
- Source: https://github.com/social-media-skills/skills (folder `skills/youtube-shorts`)
- Commit when copied (2026-12-02): f28cef2b7067ec64e79c9d85421c022c06659e03
- License: MIT (skills/youtube-shorts/LICENSE* kept in the folder)
- Why it is here: YouTube Shorts publishing and packaging

## youtube-seo
- Source: https://github.com/kostja94/marketing-skills (folder `skills/platforms/youtube`)
- Commit when copied (2026-12-02): ac823a127782355339f21aef6c87f1ccff751c84
- License: MIT (skills/youtube-seo/LICENSE* kept in the folder)
- Why it is here: YouTube titles, descriptions and keywords

## content-strategy
- Source: https://github.com/coreyhaines31/marketingskills (folder `skills/content-strategy`)
- Commit when copied (2026-12-02): 68882ca594fc09dccb6385118df4b06ded66a26e
- License: MIT (skills/content-strategy/LICENSE* kept in the folder)
- Why it is here: content planning for the queue

## copywriting
- Source: https://github.com/coreyhaines31/marketingskills (folder `skills/copywriting`)
- Commit when copied (2026-12-02): 68882ca594fc09dccb6385118df4b06ded66a26e
- License: MIT (skills/copywriting/LICENSE* kept in the folder)
- Why it is here: captions, titles and CTA copy

## ad-hook-analyzer
- Source: https://github.com/mbfinotti/advertising-skills (folder `skills/ad-hook-analyzer`)
- Commit when copied (2026-12-02): ab1eb51a249978c9b7bd24b3d589c713a6198fd3
- License: MIT (skills/ad-hook-analyzer/LICENSE* kept in the folder)
- Why it is here: hook analysis when choosing the next video idea

## short-form-video-script
- Source: https://github.com/social-media-skills/skills (folder `skills/short-form-video-script`)
- Commit when copied (2026-12-02): f28cef2b7067ec64e79c9d85421c022c06659e03
- License: MIT (skills/short-form-video-script/LICENSE* kept in the folder)
- Why it is here: short-form script structure for briefs

## find-skills
- Source: https://github.com/vercel-labs/skills (folder `skills/find-skills`), commit 281623211e5a315d8c60dc08bf5cd911c1d8fd46, pulled 2026-11-30 (see skills/find-skills/SOURCE.md)
- License: MIT (skills/find-skills/LICENSE)
- Why it is here: discover new vetted skills with `npx skills find` (owner order Dec 2). Never install or run an outside skill without the owner's approval.

## youtube-agent-skill (yt-*, Claude Code copies)
- Source: https://github.com/Jakeschincariol/youtube-agent-skill
- Pinned commit: a2feb2104981a375ffd4f87ee04f4f5344ac43c6
- License: MIT (LICENSE kept as `.claude/skills/yt-agent-skill-LICENSE.txt`)
- Installed 2026-12-03 into `.claude/skills/` (not `skills/`): eleven skills — `yt-audit`، `yt-chapters`، `yt-comment`، `yt-edit`، `yt-package`، `yt-plan`، `yt-retention`، `yt-script`، `yt-seo`، `yt-shorts`، `yt-viral` — stdlib-only python, no network calls, no subprocess, no eval, no keys. Vetting note and use rules: `docs/youtube-agent-skill.md`. البوابة `SKILLS-OK` بتتأكد إن كل مجلد في `.claude/skills` مذكور هنا وفي `.claude/skills/THIRD_PARTY.md`.
- Why it is here: retention diagnosis, Shorts packaging, edit passes and chapters from a real YouTube Studio export.

