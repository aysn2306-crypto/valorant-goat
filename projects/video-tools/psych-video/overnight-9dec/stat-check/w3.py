import sys; sys.path.insert(0,"/mnt/project-files/psych-video/analysis/models-v2"); import base, pandas as pd
G=base.games()
p=G[G.intl].OverviewPage.str.replace(r"/.*","",regex=True).value_counts()
print(p.to_string())
