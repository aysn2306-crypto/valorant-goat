// STING: short soft pitched note for a chapter card or a turn in the story
setcpm(30)
$: note("[a4,e5]").s("triangle").attack(.005).decay(.5).sustain(0).release(.3).room(.5).roomsize(3).gain(.7)
