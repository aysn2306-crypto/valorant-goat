// PSYCH VIDEO - TEST LOOP 01: chill lo-fi (slot M2 "warm, relaxed")
// 84 BPM, 4/4, D minor, 4-bar loop. Instrumental, made to sit low under the voice.
// Paste all of this into https://strudel.cc, press Ctrl+Enter to play, Ctrl+. to stop.
// Mute a part: put _ in front of its $: (so it reads _$:). Unmute: delete the _.

setcpm(84/4) // 84 BPM (one cycle = one bar of 4 beats). Try 80/4 or 90/4.

// KEYS: warm electric piano, one chord per bar, soft and dull so the voice sits on top
$: chord("<Dm9 G13 C^9 A7b13>")
  .voicing()
  .s("gm_epiano1")
  .struct("x@3 [~ x]")
  .velocity(.6)
  .lpf(1600)
  .room(.5)
  .gain(.55)

// BASS: round low notes on beat 1 and a push into the next bar
$: note("<d2 g2 c2 a1>")
  .struct("x ~ ~ [~ x]")
  .s("triangle")
  .lpf(300)
  .decay(.5).sustain(.4)
  .gain(.7)

// DRUMS: slow boom-bap, swung hats, all filtered so they feel far away
$: stack(
  s("bd ~ ~ ~ ~ bd ~ ~").gain(.8),
  s("~ ~ sd ~ ~ ~ sd ~").gain(.45).room(.3),
  s("hh*8").gain("[.3 .18]*4").swingBy(1/3, 4)
).bank("RolandTR808").lpf(3000)

// VINYL HISS: very quiet noise for the lo-fi feel
$: s("pink").gain(.03).hpf(2500)

// MELODY (muted by default, it fights the voice): unmute for music-only breaths and the intro
_$: n("<[4 ~ 2 ~] [~ 1 ~ ~] [2 ~ 0 ~] [~ ~ ~ ~]>")
  .scale("D4:minor:pentatonic")
  .s("gm_vibraphone")
  .room(.6).delay(.25)
  .gain(.4)
