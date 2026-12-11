// RISER: short low build (under a second) that peaks right on the reveal
setcpm(30)
$: note("[a1,e2]").s("sawtooth").penv(7).pattack(.9).attack(.9).decay(.08).sustain(0).lpf(350).lpenv(2).lpattack(.9).gain(.6)
