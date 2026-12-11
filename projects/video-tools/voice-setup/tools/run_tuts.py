import sys,os,time; sys.path.insert(0,'.')
from gem import *
T=[('G1VzeT9t24Y','obs-expensive'),('s09xLEq4mlI','obs-advanced'),('7IqBZHa0cFA','boothjunkie-mic'),('j-87m02mEhQ','vo-compression'),('Rj7sbBng-T8','audacity-5-steps'),('SAjIcpgGESs','boothjunkie-room')]
P="""Watch and listen to this whole tutorial. First line: the video's exact title and channel name as shown, and its length. Then list EVERY concrete, actionable recommendation about recording or processing a spoken voice, each with the mm:ss timestamp where it's said or shown, and the exact numbers used (filter names, order, thresholds, ratios, attack/release, EQ frequencies/gains, gain/levels in dB, target loudness, mic distance/angle, room treatment). Quote the presenter's own words in short quotes where possible. Then a 5-line summary of what the presenter says matters most. Rules: only what's actually said or shown, timestamp every item, mark anything unclear (unsure). No general knowledge."""
for vid,slug in T:
    out=f'gemout/tut-{slug}.md'
    if os.path.exists(out): continue
    try:
        t,u,m=ask([yt(vid),{"text":P}],tries=3)
        open(out,'w').write(f"# Gemini on tutorial {vid} ({slug})\nURL: https://www.youtube.com/watch?v={vid}\nModel: {m}. Usage: {u}\n\n"+t)
        print('done',slug,m,flush=True)
    except BaseException as e:
        print('FAIL',slug,repr(e)[:200],flush=True)
    time.sleep(20)
