# AGENTS.md

> **This fork is used for one YouTube channel's videos.** For that work, read these before the toolkit text below:
> 1. `CLAUDE.md`, the start page.
> 2. The live rules on `main`: `rules/ALL.md` and `rules/VIDEO.md`, then `rules/<skill>.md` for each skill the job names.
> 3. The skills themselves. They are plain folders: open `.claude/skills/<name>/SKILL.md` (start with
>    `ay-project-workflow`; `gpt-tandem` says how GPT and Claude split the work). No install or migration is needed.
> 4. `kit/README.md` for our own tools, and the project's own rules in its shared folder if you can reach it.
>
> This repo is public. Never add keys, PC paths with a user name, unreleased script lines, or other people's footage,
> audio or transcripts. `rules/README.md` has the check to run before a commit.

This is the [claude-code-video-toolkit](https://github.com/digitalsamba/claude-code-video-toolkit) — an AI-native video production workspace. It's built around [Claude Code](https://claude.ai/code) and `CLAUDE.md`, with experimental bridges to other agent runtimes.

For full toolkit guidance (workflow, conventions, timing rules, design patterns, tool catalog) read **[docs/toolkit-guide.md](./docs/toolkit-guide.md)**. Everything in there applies equally to a Codex (or other-agent) session.

**What can this toolkit make, and which route fits?** [skills/video-toolkit/SKILL.md](./skills/video-toolkit/SKILL.md)
opens with a routes table (a short explainer as a one-prompt `job`; a product walkthrough rebuilt from an app's
source, a data chart, a sprint review or a marketing demo as a working `session` with the skill each names), and
`uv run tools/video_job.py catalog` lists every template, example build, brand and design source from the registry
with demo links.

## Codex setup

If you're using this repo from Codex, run the migration script once to install the toolkit's skills under `~/.codex/skills/`:

```bash
uv run scripts/migrate_to_codex.py --force
```

That installs 25 entries (11 toolkit skills + 13 command wrappers + 1 overview). The script can also sync the full `docs/toolkit-guide.md` content into a generated block at the end of this file; re-run `--force` after editing it to keep the synced block fresh. Manual content above the generated block (i.e. everything you're reading now) is preserved.

To uninstall:

```bash
uv run scripts/migrate_to_codex.py --reset
```

See [README.md § Using with Codex](./README.md#using-with-codex) for details.
