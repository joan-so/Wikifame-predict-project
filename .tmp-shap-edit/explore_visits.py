import sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'.tmp-shap-edit/deps'))
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
data=pd.read_csv(R/'data/raw/full/pageviews.csv',dtype={'page_id':str},parse_dates=['date'])
pairs=[('97851','Australian Open'),('2150841','Lionel Messi'),('30498','Tour de France'),('38252','Radiohead'),('8716','Dolly Parton'),('17443','Kate Bush')]
fig,axes=plt.subplots(3,2,figsize=(14,9))
for ax,(pid,title) in zip(axes.flat,pairs):
    s=data.loc[data.page_id.eq(pid)&data.date.dt.year.eq(2024)].set_index('date').views
    y=s/s.median()
    ax.plot(y);ax.set_title(title);ax.axhline(1,color='gray',linestyle='--');print(title,'median',s.median(),'max ratio',y.max(),flush=True)
fig.tight_layout();fig.savefig(R/'.tmp-shap-edit/visits-explore.png',dpi=120)
