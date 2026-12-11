// CHAPTER STING: about 2.5 s for a chapter title card. Air swells in, a soft low hit and a ringing chord land on the card.
setcpm(60/4) // one cycle = 4 s
$: s("pink ~ ~ ~").attack(1).decay(.01).sustain(0).bpf(1800).bpq(.7).bpenv(2).bpattack(1).gain(1.6)
$: note("~ a1 ~ ~").s("sine").attack(.03).decay(.9).sustain(0).penv(4).pdecay(.15).gain(1.2)
$: note("~ [a3,e4,c5] ~ ~").s("triangle").attack(.005).decay(1.8).sustain(0).room(.6).roomsize(5).gain(.45)
