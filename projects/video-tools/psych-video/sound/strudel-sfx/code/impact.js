// IMPACT: harder low hit, for a number or verdict that lands (use rarely)
setcpm(30)
$: stack(
  note("e2").s("sine").penv(18).pdecay(.08).decay(.35).sustain(0).gain(1),
  s("bd:3").lpf(2500).gain(.9),
  note("e3").s("triangle").decay(.2).sustain(0).lpf(1500).gain(.35)
).room(.25).roomsize(2)
