# Section 7: files and storage

- One home: the project's shared folder. Anything made or downloaded on ay's PC is copied there (one folder per
  source) before any thread relies on it. Every new file gets a line in the project's file map. Notes nobody can
  reach don't exist.
- Shared files: re-read just before changing, change only your own paths, keep file names unique.
- Storage: check free space before big writes. Before deleting anything worth keeping, archive it to ay's PC
  `%USERPROFILE%\Videos\claude-archive\<video>\` (uncompressed zip in 24 MB parts + manifest), verify size and MD5
  (decoded stream MD5 for mp4), log it in the project's `ARCHIVE-MANIFEST.md`, then delete. The PC archive stays under
  50 GB. When a video ships, archive and then clear our own drafts, caches and cut footage without asking, and say what went and
  how to get it back (keep the final, scripts, notes, ledger, lessons and reference studies). ay's own recordings and projects are never part of it.
- Never write keys, tokens or passwords in chat, files, repos or memory. ay adds keys in the project's environment
  settings.

## Limits and traps of the shared folder (measured 25 Dec)
- A project holds 50 GB and 50,000 files. The file count fills up first: keep frames as sheets, or zip loose frames once a check is done.
- A write into a full folder is refused but looks saved. Read the file again about 10 s after writing.
- Counting: walk the folders about 10 at once (30 s). One `find` over everything takes minutes.
- The folder adds a few KB to media files, so size and SHA-256 of a video or picture change. Compare the decoded stream (`ffmpeg -f md5`). Zips stay the same.
- PC to cloud: up to 400 MB a file, 50 files a call. Cloud to PC: about 25 MB a file. Bigger: `zip -0` parts, never a raw `split` of an mp4.
- Each project's folder is closed to the others. Files cross through ay's PC or a repo.
