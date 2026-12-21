# ay-voiceover: live rules

Read at the start of any thread that loads `ay-voiceover`, after `ALL.md`. Where this file and the skill
differ, this file wins. Add a new rule as a dated bullet at the end (`README.md` says how).

No rules beyond the skill yet.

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
