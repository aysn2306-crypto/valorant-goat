---
name: "spread-the-work"
description: "Use when a message from ay holds several jobs, when a new ask lands in a thread that already has work, or when the main chat decides who does what: count the jobs, keep one goal per thread, hand the rest to other threads or a helper agent."
---

# spread-the-work: no thread carries everything

ay, 23 Dec 2026: "That thread doesn't have to be so over tasked [...] It should always be spreading out with other agents and other
threads". ay writes everything in one place, wherever that is. The split is our work: ay never has to sort, repost or approve it.

## 1. Count the jobs
Split the message into rows in ay's words (`rules/ALL.md`, "Start of a thread"), then group the rows into jobs.
- **One job** = one result ay can look at by itself. Ten notes on the same picture are one job. A car, a shop and a name plate are three.
- Rows that change the same file, menu or clip belong to one job, even when they sound different.
- A question is answered right away by whoever got it. It is not a job.

## 2. Keep or hand off
A thread has one goal: the one in its title.

| The job | Where it goes |
|---|---|
| Part of this thread's goal | Stays |
| A small fix (minutes) in files this thread owns | Stays |
| Changes something another thread owns | To that thread |
| Its own result, not this goal | A new thread, through the main chat |
| Part of this goal, but the thread already has about three real jobs open | The ones that share no files with the rest go to a new thread |
| Long reading, searching or checking, where only the answer matters | A helper agent inside this thread (section 4) |

Don't start a thread for a job of a few minutes: every new thread first has to read the rules and files. Bundle small ones that touch the same thing.

## 3. How to hand off
**A thread** sends the main chat one message, in the same turn, with ay's message attached: each job in ay's words, the files or menu it
touches, what is already known, and what it keeps itself. It tells ay in one line what it keeps and what moves, then goes on
with its own job without waiting. It can't start threads itself. Until the main chat confirms, the job stays on its list as "handed over, not confirmed".

**The main chat** then, without asking ay:
1. Looks at the threads that exist. If one already owns that work, the job goes there. Otherwise it starts a new one with a brief
   (`ay-project-workflow`, section 2), one goal and a title that says it.
2. Names the owner of every file, menu or clip in the brief, and what the thread must not touch.
3. Stays within the number of working threads in `rules/ALL.md`, "Models and usage". When that is full, the job waits in a numbered queue in project
   memory, most important first by ay's words, and starts when a thread finishes. A thread waiting on ay doesn't count as working.
4. Tells ay in one post: how many jobs, which thread has each (with links), and what is queued. Every row of the message is in it.

## 4. Helper agent or thread
- **Helper agent:** the piece is short, needs nothing from ay, and only its answer comes back: search many files, read a long
  transcript, check a finished piece with fresh eyes. One or two at a time. Give it the goal, the paths and what not to
  touch. Open its result yourself before you call it true.
- **Thread:** ay will want to see it, comment on it or come back to it, or it takes more than one round.
- **Stopping a job doesn't stop its helpers.** Stop each helper and background command by its own id, then look at the task list again: helpers
  left behind keep using up the plan (open Claude Code bug reports, checked 29 Dec 2026).
- Never a swarm, and never xhigh or max to go faster, unless ay asks in that message.

## 5. One owner each
- Each file, menu, clip and shared tool has one owning thread. Anyone else sends the owner the change they need and doesn't edit it.
- Two jobs in the same file go to the same thread, one after the other. Splitting them costs more than it saves.
- When two threads build parts that must fit, the main chat writes the names, sizes and the order of joining into both briefs first.
- Things only one can use at a time (an open editor, ay's PC) belong to one thread. The others give it finished packs.

## 6. Check before the turn ends
- Every row of ay's message has a place: done, kept, handed to a named thread, or queued. None is only in your head.
- No file has two owners.
- This thread's open jobs all fit its title. If not, go back to section 2.

## 7. Fresh threads (ay 23 Dec 2026: yes)
A long thread re-reads everything in it at each turn, and old choices crowd out new ones. So:
- **New work goes to a fresh thread** when the old one's job is done, when it has been idle for over an hour, or after its second compaction. The brief
  is its HANDOFF.md. A note from ay on something the thread just showed stays there, however old it is.
- **Before a thread is left,** it writes its HANDOFF.md, merges or closes its PRs, and puts what waits on ay in the main chat's list.
- **The main chat resolves finished threads**, at least once a day: the work is in, nothing waits on ay, no open PR, no pack waiting to go in. ay can
  reopen one with a message. When not sure, it stays open.
- **The brief names the know-how:** where the repo has a `KNOW-HOW.md`, the row; else the skills and files. The main chat compares the thread's
  `Files opened:` line with it before it tells ay the work is done.
