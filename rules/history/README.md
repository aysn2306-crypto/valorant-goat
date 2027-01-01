# History: where the old wording is

Kept, never in force. On 22 Dec 2026 ay asked for shorter rules in every project. The full text from just before that is in git at
commit `ce410fe`, word for word:

| Old text | Read it with | Where it lives now |
|---|---|---|
| `CLAUDE.md` (toolkit guide with a banner) | `git show ce410fe:CLAUDE.md` | `docs/toolkit-guide.md`; the banner became the start page |
| `rules/ALL.md` | `git show ce410fe:rules/ALL.md` | `ALL.md` (every thread), `VIDEO.md` (videos), `PAST-MISTAKES.md`, `ay-project-workflow` references |
| `ay-project-workflow` | `git show ce410fe:.claude/skills/ay-project-workflow/SKILL.md` | its table of sections, `references/`, `ALL.md` |
| `ay-video-rules`, sections 0 to 4 | `git show ce410fe:.claude/skills/ay-video-rules/SKILL.md` | the start page's job table, `ALL.md`, and sections 0 to 4 with only what is about videos |
| "Live rules" block in the other skills | `git show ce410fe:.claude/skills/<name>/SKILL.md` | five lines with the same command |

If the clone doesn't have the commit: `git fetch origin main --unshallow`, or read it on GitHub under that commit.

29 Dec 2026: the approval rules (`2026-12-29/ALL-questions-and-approvals.md`), replaced by "Decide, don't ask" in `ALL.md`.

1 Jan 2027: goat-script's voice guide and its targets for sentence length, replaced by `references/WRITE-A-PART.md`. Old text:
`git show b9139a8:.claude/skills/goat-script/references/AY-VOICE.md`, and `SKILL.md` and `scripts/voice_check.py` beside it.
