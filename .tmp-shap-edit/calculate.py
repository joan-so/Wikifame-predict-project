import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '.tmp-shap-edit/deps'))
sys.path.insert(0, str(ROOT))
import json, math
import numpy as np
import pandas as pd
import joblib
from threadpoolctl import threadpool_limits
from scripts.train_full_peak_models import enrich, load_split

def main():
    train, test = enrich(load_split('train'), load_split('test'))
    articles = pd.read_csv(ROOT/'data/raw/full/articles.csv', dtype={'page_id':str})
    pid = articles.loc[articles.title.eq('Lionel Messi'), 'page_id'].iloc[0]
    x = test.loc[test.page_id.eq(pid) & pd.to_datetime(test.date).eq('2025-11-02')]
    assert len(x)==1
    stored = pd.read_csv(ROOT/'reports/peak_full/test_predictions.csv',dtype={'page_id':str})
    stored = stored.loc[stored.page_id.eq(pid)&stored.date.eq('2025-11-02')].iloc[0]
    background = train.sample(n=256, random_state=42)
    results={}
    for kind in ['global','local']:
        model=joblib.load(ROOT/f'models/peak_full/hist_gradient_boosting_{kind}.joblib')
        if isinstance(model,dict): model=model['deporte' if kind=='local' else 'all']
        cols=list(model.named_steps['preprocessing'].transformers_[0][2])+['topic_type']
        p=float(model.predict_proba(x)[0,1])
        assert abs(p-stored[f'hist_gradient_boosting_{kind}_score'])<1e-10,(p,stored)
        raw=float(model.decision_function(x)[0])
        values=[]
        for mask in range(1<<len(cols)):
            hybrid=background.copy()
            for j,col in enumerate(cols):
                if mask & (1<<j): hybrid[col]=x[col].iloc[0]
            values.append(float(model.decision_function(hybrid).mean()))
        phi=[]
        n=len(cols)
        for j in range(n):
            total=0
            for mask in range(1<<n):
                if mask & (1<<j): continue
                k=mask.bit_count()
                total += math.factorial(k)*math.factorial(n-k-1)/math.factorial(n)*(values[mask|(1<<j)]-values[mask])
            phi.append(total)
        assert abs(values[0]+sum(phi)-raw)<1e-10
        results[kind]=dict(probability=p,raw=raw,base=values[0],columns=cols,shap=phi,
                           feature_values={c:x[c].iloc[0] for c in cols})
        print(kind, results[kind],flush=True)
    (ROOT/'.tmp-shap-edit/results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')

if __name__=='__main__':
    with threadpool_limits(limits=1): main()
