# Section 0: a new project, or an old one brought up to date

The main chat does this once; a thread that finds a gap fixes it or reports it.

0. Every project gets the FULL toolset, whatever it is for (ay 13 Dec: "you might as well just give it the same
   tools. There's not any harm"): all skills, the repo kit, the video tools and references, GPT in tandem. A new
   VIDEO project runs `video-project-bootstrap`. Any other new project (sales, health, basketball,
   mice, anything), and any OLD project being brought up to date, follows the pack on ay's PC
   `%USERPROFILE%\Documents\project-upgrade-pack\` (`SETUP-RUNBOOK.md`, modes NEW and UPGRADE): its own
   rules and memory, plus the video kit and references from the next-video pack, ending in `PROJECT-CHECK.md` and
   `SETUP-CHECK.md`. Video skills load when a job makes a video.
1. Project instructions carry the line "Every thread and the main chat load ay-project-workflow
   first", and a short "Keep the project's notes current" paragraph (`rules/ALL.md`, "Keep the notes true"); an old project brought up to date
   gets it too, and its instructions and memory are read through once for lines that are no longer true. Project memory has a coordinator checklist that is pasted into every thread's instructions.
2. Skills: load each one the project needs with the Skill tool by its plain name (the repo copy in `.claude/skills/`).
   Not listed means the repo isn't attached or the skill was merged after this session started: read
   `git show origin/main:.claude/skills/<name>/SKILL.md` and say so. Never ask ay to upload a skill.
3. Repo attached and its tools present (the toolkit repo; our own tools live in the repo's `kit/` and the
   `video-project-bootstrap` skill copies them into the shared folder; the live rules are in its `rules/`). Smoke-test
   each tool once and log what fails;
   never assume a tool from an old project works.
4. Shared folder: it is the one home. Check free space and file count (writes are refused silently when full).
5. ay's PC: a new project needs its own folder permission, a prompt only ay can answer. Day one, the setup thread (video-project-bootstrap, or the
   project-upgrade-pack runbook) calls
   connect_device if it has no remote-devices tools, then, if list_devices shows `%USERPROFILE%\Documents` and
   `%USERPROFILE%\Videos` are not both approved for the project, makes ONE device_request_folder_access (read and
   write) for the ones missing, reason "the handoff pack, voice takes, GPT packs and the archive" (Videos covers
   `Videos\voiceover-takes` and `Videos\claude-archive`). After that Documents and Videos are open to the project, and no thread
   makes another folder request.
6. Keys: check the needed key NAMES exist in the cloud environment (never print values). Network: test each host the
   work needs (stats sites, model downloads) and tell ay which to allow.
7. Old briefs and handoffs: read them line by line and move every rule into this skill or the project's rules file
   the same day (a brief rule that stayed in a brief was lost for 25 days).
