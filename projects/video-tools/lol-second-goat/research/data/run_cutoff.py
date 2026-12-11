import os, sys, re
import pandas as pd
CUT=int(os.environ["CUT"])
_rc=pd.read_csv
def rc(f,*a,**k):
    d=_rc(f,*a,**k)
    name=str(f)
    if not isinstance(d,pd.DataFrame): return d
    def yr(col): return pd.to_numeric(d[col].astype(str).str[:4],errors='coerce')
    for col in ['year','Year','First','Date']:
        if col in d.columns:
            y=yr(col); return d[(y<=CUT)|y.isna()] if col!='year' else d[y<=CUT]
    for col in ['OverviewPage','Page','Event']:
        if col in d.columns:
            y=pd.to_numeric(d[col].astype(str).str.extract(r'(20\d\d)')[0],errors='coerce'); return d[(y<=CUT)|y.isna()]
    return d
pd.read_csv=rc
sys.path.insert(0,'scoring'); import score
score.CSV_OUT=None
score.main()
