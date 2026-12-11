// THUMP: soft low hit with a short swell, for a punchline or a key statement (like Borgese and MacKelvie)
setcpm(30) // the sound plays once every 2 seconds so you can hear it
$: stack(
  note("a1").s("sine").attack(.1).decay(.5).sustain(0).penv(5).pdecay(.2).gain(1.3),
  note("a2").s("triangle").attack(.1).decay(.35).sustain(0).lpf(900).gain(.45)
)
