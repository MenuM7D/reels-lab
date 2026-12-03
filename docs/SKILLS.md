# Skills

Installed third-party skills (sources, commits and licenses: skills/THIRD_PARTY.md). Setup check: `skills/setup.sh`. Picked as the highest install-count vetted skill per category via `npx skills find` (owner order, WhatsApp Dec 2 18:37-18:41). Smart wiring per unit: owner order Dec 2 18:54.

## Smart wiring (how skills are used per unit)

Not a fixed checklist: `python3 tools/skills_check.py fit <unit.md>` derives from the unit type (package / brief / scan / stats) which skills fit THIS unit and writes `out/skills_fit_<slug>.json` with a written reason per skill (fit or skip). For every fit skill, record real use in `out/skills_applied_<slug>.json`:

```json
{"<skill>": {"used_for": "what the skill offers that you used", "effect": "the concrete change, with a score (7/10), date, number or path"}}
```

The SKILLS-APPLIED gate (`tools/skills_check.py check`) verifies the fit list is current, every fit skill has evidence, each effect names a concrete artifact, and cross-checks pass: the ad-hook-analyzer effect carries the hook score (e.g. 5/10 revised to 8/10) and the youtube-seo effect references the actual title/description/keywords work. A skill listed but not really used fails the gate.

## Stage map: which skill, when

| stage | skill | use it for |
|---|---|---|
| idea / hook | ad-hook-analyzer | score hooks when choosing and ranking the next video idea |
| brief / script | short-form-video-script, copywriting | structure the short-form script and tighten the wording before it goes to the character repo |
| queue planning | content-strategy | plan and balance the video queue |
| publishing (YouTube) | youtube-seo, youtube-shorts | titles, descriptions, keywords, Shorts packaging and settings |
| publishing (Instagram) | instagram-reels-publishing | Reels checklist and settings |
| finding more skills | find-skills | `npx skills find` for new gaps; install only with the owner's approval |

## Notes
- The video brief handed to the character repo names the hook score and the skills used, so the build agent can cite them in its SKILLS-APPLIED evidence.
- Packaging text (titles, descriptions, hashtags) must match what the owner approved; these skills inform the draft, they do not approve it.
- find-skills: vet before install (free license, read every file, no network calls or obfuscated scripts), record source+commit+license in skills/THIRD_PARTY.md.

## Claude Code skills (`.claude/skills/`)

A second, separate set that Claude Code loads directly: the eleven `yt-*` skills from `youtube-agent-skill` (MIT, pinned; source and vetting in `.claude/skills/THIRD_PARTY.md`). Use rules in `docs/youtube-agent-skill.md`: `/yt-retention`, `/yt-shorts`, `/yt-edit`, `/yt-chapters` first, hook and title scores ignored on Arabic until tested, drafts only, nothing publishes.

