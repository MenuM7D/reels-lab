# Third-party skills in .claude/skills

These are the Claude Code copies. The canonical registry (with the full license and vetting notes) is `../../skills/THIRD_PARTY.md`.

## youtube-agent-skill (yt-*)
- Source: https://github.com/Jakeschincariol/youtube-agent-skill
- Pinned commit: a2feb2104981a375ffd4f87ee04f4f5344ac43c6 ("The YouTube agent skill: eleven skills, six tools")
- License: MIT. Text kept as `yt-agent-skill-LICENSE.txt`; upstream README as `yt-agent-skill-README.md`.
- Copied 2026-12-03: eleven skills (`yt-audit`, `yt-chapters`, `yt-comment`, `yt-edit`, `yt-package`, `yt-plan`, `yt-retention`, `yt-script`, `yt-seo`, `yt-shorts`, `yt-viral`), 152 KB.
- Vetting: read before install. Python is stdlib only (six scripts: `swipe.py`, `retention.py`, `hookscore.py`, `deadair.py`, `title.py`, `chapters.py`); a scan of the whole tree found no network calls, no `subprocess`/`os.system`, no `eval`/`exec`, no sockets and no keys or tokens.
- Use notes for our content are in `../../docs/youtube-agent-skill.md`: the hook and title scores are tuned on English and are ignored on Arabic until tested; retention, shorts, edit and chapters come first; output is drafts only, nothing publishes.
