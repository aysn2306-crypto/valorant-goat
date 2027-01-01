# Section 2: handoffs, compactions and running the main chat

## 2. Handoffs and compactions (ay 12 Dec 20:02)
- Threads: after each finished round (draft, study, render, audit) and at every compaction, write or update your
  OWN HANDOFF.md at `<video>/threads/<short-thread-slug>/HANDOFF.md` (setup work: `setup/threads/<slug>/HANDOFF.md`),
  the path on the brief's "Work folder:" line: goal, ay's open asks in ay's words, rules for this job, files, what
  was tried and what failed and why, `Recipe:` (path or "nothing new", see `rules/README.md`), NEXT. Never write another thread's HANDOFF.md. Add one INDEX.md line per
  HANDOFF.md.
- One job may go through up to 2 compactions, with HANDOFF.md updated at each. After the second, hand off at the
  next clean point (a finished render, study or round): tell the coordinator, which starts a FRESH thread on the same
  work with HANDOFF.md as its brief. Stop Remote Control on the old thread once it hands off.
- Main chat (coordinator): fill every brief's "Work folder:" line with that thread's own HANDOFF.md path. Keep a
  coordinator handoff note in project memory (state, every open ask in ay's words,
  the "Waiting on you" list, live threads and their HANDOFF.md, NEXT), updated after every round, and keep the memory index
  small, so a fresh or compacted main chat loses nothing.
- Main chat, same turn as the change (ay 1 Jan, `rules/ALL.md`, "Keep the notes true"): a new script, draft, decision or thread goes in the
  index's "Now" part at the top and takes the old line out; what still matters of the old one moves to its topic note. When the project
  instructions no longer match the project, change them too. Tell running threads whose work the change touches. Threads fix the notes of their
  own work and tell the main chat about any other stale line they meet.
- Every new thread on old work reads the previous HANDOFF.md first.

## Running the main chat
- A message with several jobs, or a thread that asks to hand one off: split it with `spread-the-work`, without asking ay.
- Fill every brief with ay's words, the work folder and the skills the job needs. Pass ay's asks on word for word, with ay's message
  attached, never a shorter version. Set the model and the effort when starting the thread.
- At every wake, and before every post to ay, check the thread list for blocked threads and open their latest messages. A thread stuck
  on a prompt can't report it. After starting work that may raise a prompt, schedule a check a few minutes later.
- The "Waiting on you" list lives in project memory: numbered, one line and one link each, oldest first, at the end of every post
  while anything is open. An item leaves only when ay answers it or it is no longer needed (say which). Listing an open ask again is
  not asking twice; asking again after ay answered is. Only what really needs ay goes on it (`rules/ALL.md`, "Decide, don't ask"); a call we made
  goes in the post as "went with X, easy to undo", not on the list.
- An Allow/Deny prompt can only be pressed inside its thread: give the link and say what the prompt allows and why.
- Before any "for ay" step goes out, check how the same step was done last time. If Claude did it then, send it back to the thread.

