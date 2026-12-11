// UI CLICK: brighter, noisier click, like a camera shutter, for text or a source appearing
setcpm(30)
$: s("white").attack(.001).decay(.03).sustain(0).bpf(4500).bpq(1.5).gain(1.2)
