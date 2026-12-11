"""Rebuild RECORDING-SHEET-v19.md from script_v19b.py (lines 1 to 63) + the unchanged tail already in the sheet."""
import re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from script_v19b import S
P = os.path.join(os.path.dirname(__file__), '..', 'RECORDING-SHEET-v19.md')
tail = open(os.path.join(os.path.dirname(__file__), 'tail_v19.md')).read()   # pyramid to the end, with line ids
heads = {"1": "Cold open", "42p": "The recipe", "11": "The first problem: the data", "16a": "Skill, then who wins it",
         "22": "Trophies, then the trophy cabinet", "28": "Big games and clutch, then who tops the whole part", "32": "Team impact",
         "38a": "Longevity and recognition, their winners, then the test", "56": "How sure: the weights, then the Monte Carlo test"}
tag = {'KEEP': 'same as before', 'EDIT': 'changed', 'NEW': 'new'}
n_tail = len(re.findall(r'^\*\*\[', tail, re.M)); t_new = len(re.findall(r'^\*\*\[[^\]]+\]\*\* \*\*new', tail, re.M)); t_chg = len(re.findall(r'^\*\*\[[^\]]+\]\*\* \*\*changed', tail, re.M)); c = {k: sum(e['status'] == k for e in S) for k in tag}
out = ["# Recording sheet, League video, FINAL (v19f, 24 Nov 2026)", "",
"This is the final script, ready to read in one go. Every line of the video is here, in order: the recipe first, then",
"the first problems, and each part's winners straight after it. v19f adds your 20:09 notes: your own takes are about",
"League itself (Bin's Jax, Chovy like a robot, the Worlds 2024 comeback, the Summoner's Cup) and sit in different places",
"in each part, trophies at 30% is what GOAT models use, and the Elo example uses the model's real numbers (2 and 22).",
"Take your time: at a slower pace this comes out around 15 to 16 minutes.",
" From line 64 (the pyramid) to the end, the words are the same as the final,",
"taken from your recorded takes with the names fixed. Record them too if you're redoing the whole voice; otherwise the",
"old takes stay.", "", "**How to record**", "",
"- One OBS take, top to bottom. The number at the start of each line is just its place on the sheet; don't say it.",
"- Leave about a second of silence between lines. If you fluff one, stop, breathe, and say the whole line again; the",
"  edit keeps the last clean one.",
"- Where it says *(hold)*, leave about two seconds: a graph stays up there.",
"- Lift the payoff (the number or the name at the end of a sentence) a bit higher and louder, and drop down for asides",
"  like \"funny enough\" and \"honestly\". Same pace as last time is fine.",
"- \"same as before\" lines can be said exactly as you did last time. Only *new* and *changed* lines are different.", "",
f"{len(S)+n_tail} lines: {c['NEW']+t_new} new, {c['EDIT']+t_chg} changed, {c['KEEP']+n_tail-t_new-t_chg} same as before.", ""]
for e in S:
    if e['id'] in heads: out += ["", f"## {heads[e['id']]}", ""]
    t = tag[e['status']]
    out += [f"**[{e['id']}]** {('**' + t + '** ') if e['status'] != 'KEEP' else '_' + t + '_ '}· {e['say']}{' *(hold)*' if e['pause'] >= 0.8 else ''}", ""]
doc = '\n'.join(out).replace('\n\n\n', '\n\n').rstrip() + "\n\n" + tail
# one plain number per line, in reading order (ay 25 Nov 18:10); the old ids go to LINE-MAP.csv for the edit
ids = []
def _num(m):
    ids.append(m.group(1) or m.group(2)); return f"**{len(ids)}.** "
doc = re.sub(r"^\*\*(?:\[([^\]]+)\]|(\d+)\.)\*\* ", _num, doc, flags=re.M)
open(os.path.join(os.path.dirname(P), "LINE-MAP.csv"), "w").write("number,line_id\n" + "".join(f"{i},{x}\n" for i, x in enumerate(ids, 1)))
open(P, 'w').write(doc)

print(c, n_tail)
