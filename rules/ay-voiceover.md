# ay-voiceover: live rules

Read at the start of any thread that loads `ay-voiceover`, after `ALL.md`. Where this file and the skill
differ, this file wins. Add a new rule as a dated bullet at the end (`README.md` says how).

## ay's recording notes (ay 21 Dec)
ay listed how they record; the skill had the first three, these bullets add the rest.
- **Tell ay before every recording:** if a line stumbles or cuts out, pause about a second and say the WHOLE line again
  from its start, never a patch from the middle. The edit keeps the last full go of each line (step 4 already does this).
- **Shorts are read faster and punchier than a long video, with the hook in the first second.** Keep ay's pace: re-time
  the cut to the take, never slow the voice or pad it to the old scratch timing. A sentence ay recorded in two halves
  (a restart of the second half only) is joined with a natural comma pause of about 0.3 s.
- **Clean-up after every take:** cut the breaths and dead gaps between lines, remove noise only when the measured
  floor in the pauses is above about -60 dB (a quieter room needs none), declip short overs if the gain ran hot,
  even out the volume (compressor, then loudness to -14 LUFS), and keep any music under the voice
  (`stats-video-sound`). The Seiren EQ in `chain.sh` is not used until it is retuned for the mic in use.
- **ay's own wording wins over the script** when the last take says it differently; screen text that names a number
  or a name is checked against the new words.

## Before and after a take (21 Dec, from the December recording sessions)
- **Ten second test before every session.** Check in the test file that the chosen microphone is the real one (not the
  webcam or headset) and that loud words peak between -10 and -6 dB. Set gain by that meter, not by a knob number. One take
  came back silent and one came from the wrong mic.
- **Use the last CLEAN read of each phrase.** "Last take wins" does not cover a last take that stumbles. Match loosely, since
  a phrase is often reworded on the retake. A note spoken during the take goes in the log, never in the video.
- **One gain for the whole take, and no added pauses at splices.** Gain per line makes neighbours sound like different
  rooms. Save the gain, so one line can be run again later and still match.
- **Transcribe the assembled lines, not only the raw take.** Cuts create doubled and clipped words the raw transcript can't
  show. After a line is replaced, apply its old trims and timing edits again: they do not carry over.
- Tools: `kit/voice-setup/tools/rerecord_intake.py` (picks, levels and swaps re-recorded lines), `chain_lines.py`,
  `breath_pass.py`; rows in `kit/README.md`.
