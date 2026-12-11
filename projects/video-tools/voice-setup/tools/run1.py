import sys; sys.path.insert(0,'.')
from gem import *
P="""You are a professional YouTube audio engineer and voice coach. Listen carefully.

CLIP A (the first audio part) is 3 minutes of a small YouTuber's RAW narration for a gaming video essay, exactly as recorded: Razer Seiren Mini USB condenser mic on a desk stand about 15 cm from the mouth, no pop filter, recorded in OBS with only OBS's built-in noise suppression on, no EQ, no compression, no loudness normalisation, no music. It is a raw take, so it includes restarts and gaps; ignore those (they get edited out).

REFERENCE 1 and REFERENCE 2 (the two YouTube videos, only the given time ranges) are finished, professionally mixed narration from well-regarded YouTube video essays (music underneath at times).

Compare CLIP A's VOICE SOUND against the references. For each heading give: what you hear in Clip A (with mm:ss timestamps inside Clip A), how the references differ, and a concrete fix with numbers (EQ frequency/gain/Q, compressor threshold/ratio, de-esser frequency, target loudness, mic distance/angle) and whether the fix belongs at RECORDING time or in POST.
Headings: 1) Tone (bass/warmth, mud, boxiness, nasal, brightness/clarity, air). 2) Room sound and echo/reverb. 3) Background noise, hiss, hum, and any artefacts from noise suppression (watery/robotic sound, chopped word endings). 4) Plosives (p/b pops) and mouth noise. 5) Sibilance (harsh s/sh/t). 6) Loudness and consistency (words that jump out or fall away). 7) Pacing and pauses. 8) Energy, pitch variety and emphasis compared to the references.
Then: the 5 changes that would make Clip A sound most like the references, ranked by impact, split into recording-time vs post.
Rules: only report what you actually hear; give a Clip A timestamp for every claim about Clip A; mark anything you're unsure of with (unsure); don't guess from the mic model."""
parts=[{"text":"CLIP A:"},{'file_data':{'mime_type':'audio/mp3','file_uri':'https://generativelanguage.googleapis.com/v1beta/files/b8qrtkedu3ib'}},{"text":"REFERENCE 1 (Jxmy):"},yt('IVdJ6Z9jluc',150,330),{"text":"REFERENCE 2 (Kyle MacKelvie):"},yt('qIG1ZT3-a_A',520,700),{"text":P}]
t,u,m=ask(parts,tries=3)
open('gemout/run1-voice-vs-refs.md','w').write(f"# Gemini run 1: ay raw take vs Jxmy + MacKelvie\nModel: {m}. Usage: {u}\n\n"+t)
print(m,u)
