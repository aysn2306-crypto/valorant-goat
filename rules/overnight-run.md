# overnight-run: live rules

Read at the start of any thread that loads `overnight-run`, after `ALL.md`. Where this file and the skill
differ, this file wins. Add a new rule as a dated bullet at the end (`README.md` says how).

## Step 9
9. **No stalls (ay 14 Dec 01:23: "isnt over night skill tailored to that why would it stall"; 01:50, after five
   nights: "how can we get it so that you don't stall overnight and actually work for the 10 hours straight").**
   - Before ay sleeps, every working thread writes a NIGHT QUEUE at the top of its HANDOFF.md: ay-free tasks in order,
     enough for 10 hours (finish the job, then the step 6 upkeep for this video, then reference study for the next).
   - The coordinator schedules its own wake-ups (send_later) every 60-90 minutes through the night. At each one it
     reads every thread's checklist; a thread whose checklist didn't move gets its next queue item by message, and a
     finished thread gets a new queue item or is resolved with its work listed for the morning.
   - A thread never ends a turn idle while its queue has items. Long jobs (renders, separations, downloads) run
     through the shell tool's background option, split into parts that finish while the turn is still open, never a sleep
     loop. A 20 Dec handoff reports that detached `nohup` jobs were stopped after the turn ended.
   - Hours used and what each thread did go in the morning post, so ay can see the night was used.
