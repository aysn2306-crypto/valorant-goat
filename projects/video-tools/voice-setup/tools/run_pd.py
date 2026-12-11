import sys,os,time; sys.path.insert(0,'.')
from gem import *
P2="""Watch and listen to this whole video about the Maono PD300X microphone. First line: exact title, channel, length. Then report, each with mm:ss timestamps and exact numbers/labels read off the screen: 1) the DEFAULT out-of-the-box sound/DSP state (which Maono Link scene/EQ preset is active by default, any 'low' or bass-heavy mode, whether it is flat or not) and what the presenter says about it; 2) every Maono Link setting shown or recommended: scene, EQ preset/curve (frequencies, gains), high-pass/low-cut, compressor, limiter, noise gate, AI noise reduction level, gain value, monitor mix; read values directly off any settings screen; 3) USB vs XLR advice, gain knob use, recommended distance/angle and which end to speak into; 4) plosives, pop filter/foam, handling noise; 5) sound-test verdicts (what each setting sounds like); 6) complaints/problems and fixes. Rules: only what's actually said or shown, timestamp every item, quote the presenter briefly, mark unclear items (unsure)."""
P1=open('P1.txt').read()
T=[('9J9pQMJGSBU','pd-maonolink',P2),('5zJZAN3WHE4','pd-fullreview',P2),('RCsGz4nIWDo','pd-toogood',P2),('TACkH-Kw74c','pd-best2025',P2),
   ('7IqBZHa0cFA','boothjunkie-mic',P1),('SAjIcpgGESs','boothjunkie-room',P1),('j-87m02mEhQ','vo-compression',P1),('Rj7sbBng-T8','audacity-5-steps',P1)]
for vid,slug,P in T:
    out=f'gemout/tut-{slug}.md'
    if os.path.exists(out): continue
    try:
        t,u,m=ask([yt(vid),{"text":P}],tries=3)
        open(out,'w').write(f"# Gemini on {vid} ({slug})\nURL: https://www.youtube.com/watch?v={vid}\nModel: {m}. Usage: {u}\n\n"+t)
        print('done',slug,m,flush=True)
    except BaseException as e:
        print('FAIL',slug,repr(e)[:200],flush=True)
    time.sleep(15)
