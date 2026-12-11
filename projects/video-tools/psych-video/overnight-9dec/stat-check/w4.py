import sys; sys.path.insert(0,"/mnt/project-files/psych-video/analysis/models-v2"); import base, pandas as pd
O=base.oe()
f=O[(O.date>="2026-11-14")&(O.date<"2026-11-16")&(O.position=="mid")]
print(f[["date","gameid","game","playername","teamname","golddiffat15","csdiffat15","result"]].to_string())
