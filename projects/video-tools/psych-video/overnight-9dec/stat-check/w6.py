import sys; sys.path.insert(0,"/mnt/project-files/psych-video/analysis/models-v2"); import base, pandas as pd
O=base.oe()
x=O[(O.playername.astype(str).str.lower()=="369")&(O.date>="2026-01-01")]
print(x.groupby([x.date.dt.to_period("M"),"league","teamname"]).size().to_string())
