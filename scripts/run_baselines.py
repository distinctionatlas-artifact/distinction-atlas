#!/usr/bin/env python3
"""Score conventional trajectory-level baselines under the phase grammar."""
from __future__ import annotations
import os
for v in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(v,"1")
os.environ.setdefault("MPLCONFIGDIR","/tmp/distinction-atlas-matplotlib")
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
REPO=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(REPO/'src'))
from distinction_atlas.io import write_csv, write_json
from distinction_atlas.metrics import adjusted_rand_index, bounded_score, cluster_separation
from distinction_atlas.observers import _best_axis_two_means, _deterministic_two_means, _standardize
from distinction_atlas.protocols import BlindProtocolConfig, make_blind_challenges

def rel(p): return str(Path(p).resolve().relative_to(REPO.resolve()))

def score(df, name, labels, split, sep, features, selected, detail=''):
    mask=df['split_active'].astype(bool).to_numpy();
    if mask.sum()<4: mask=np.ones(len(df), dtype=bool)
    y=df.loc[mask,'true_regime'].to_numpy(int); labels=np.asarray(labels,int)
    true_split=bool(np.unique(df.loc[df['split_active']==1,'true_regime']).size>1)
    if true_split and len(y)>=4:
        ari=adjusted_rand_index(y, labels); read=bounded_score(ari) if split else 0.0
    elif not true_split:
        ari=0.0; read=1.0 if not split else 0.0
    else: ari=0.0; read=0.0
    fr=int((not true_split) and split); hc=int(true_split and not split); mis=int(true_split and split and bounded_score(ari)<0.50)
    return dict(run_id=str(df['run_id'].iloc[0]), mechanism=str(df['mechanism'].iloc[0]), data_seed=int(df['seed'].iloc[0]),
        challenge_id=str(df['challenge_id'].iloc[0]), challenge_order=int(df['challenge_order'].iloc[0]), baseline=name,
        features='+'.join(features), selected_feature=selected, separation=float(sep), split_detected=int(split), true_has_split=int(true_split),
        ari=float(ari), readability=float(read), false_regime_readout=fr, hidden_collapse=hc, misaligned_split=mis,
        misread_regime=int(fr or hc or mis), error_type='false_regime_readout' if fr else 'hidden_collapse' if hc else 'misaligned_split' if mis else 'none', detail=detail)

def evalX(df, features):
    mask=df['split_active'].astype(bool).to_numpy();
    if mask.sum()<4: mask=np.ones(len(df), dtype=bool)
    return _standardize(df.loc[mask, features].to_numpy(float)), mask

def observed_gap_threshold(df):
    f=['x','y']; X,_=evalX(df,f); lab,sep,j=_best_axis_two_means(X); split=sep>=5.0 and np.bincount(lab,minlength=2).min()/max(len(lab),1)>=.12
    return score(df,'observed_gap_threshold',lab,split,sep,f,f[j],'threshold=5.0')

def pca_two_means_visible(df):
    f=['x','y']; X,_=evalX(df,f); lab=_deterministic_two_means(X); sep=cluster_separation(X,lab); split=sep>=4.85 and np.bincount(lab,minlength=2).min()/max(len(lab),1)>=.12
    return score(df,'pca_two_means_visible',lab,split,sep,f,'pc1','threshold=4.85')

def cusum_prepost_changepoint(df):
    f=['x','y']; X=_standardize(df[f].to_numpy(float)); n=len(X); best=(0.0,n//2)
    for k in range(max(8,n//8), min(n-8,7*n//8)):
        val=float(np.linalg.norm(X[k:].mean(0)-X[:k].mean(0))*np.sqrt(k*(n-k)/n))
        if val>best[0]: best=(val,k)
    mask=df['split_active'].astype(bool).to_numpy();
    if mask.sum()<4: mask=np.ones(len(df), dtype=bool)
    lab=(df.loc[mask,'t'].to_numpy(int)>=best[1]).astype(int); split=best[0]>=8.0
    return score(df,'cusum_prepost_changepoint',lab,split,best[0],f,'time',f'cp={best[1]};threshold=8.0')

def full_feature_cluster(df):
    f=['x','y','z','tension']; X,_=evalX(df,f); lab,sep,j=_best_axis_two_means(X); split=sep>=5.0 and np.bincount(lab,minlength=2).min()/max(len(lab),1)>=.12
    return score(df,'full_feature_cluster',lab,split,sep,f,f[j],'threshold=5.0')

BASELINES=[observed_gap_threshold,cusum_prepost_changepoint,pca_two_means_visible,full_feature_cluster]

def summarize(r):
    g=r.groupby('baseline',as_index=False).agg(readability_mean=('readability','mean'), split_call_rate=('split_detected','mean'), false_regime_readout_rate=('false_regime_readout','mean'), hidden_collapse_rate=('hidden_collapse','mean'), misaligned_split_rate=('misaligned_split','mean'), mean_ari=('ari','mean'), n_challenges=('challenge_id','nunique'))
    hs=r[r.true_has_split==1]; ns=r[r.true_has_split==0]
    g=g.merge(hs.groupby('baseline')['split_detected'].mean().rename('split_rescue_rate'),on='baseline',how='left').merge((1-ns.groupby('baseline')['split_detected'].mean()).rename('null_rejection_rate'),on='baseline',how='left')
    order={fn.__name__:i for i,fn in enumerate(BASELINES)}; g['_o']=g.baseline.map(order)
    return g.fillna(0).sort_values('_o').drop(columns='_o').reset_index(drop=True)

def main():
    out=REPO/'outputs'/'baselines'; out.mkdir(parents=True, exist_ok=True)
    _,priv,full=make_blind_challenges(BlindProtocolConfig())
    rows=[]
    for _,df in full.groupby('challenge_id',sort=False):
        for fn in BASELINES: rows.append(fn(df.copy()))
    res=pd.DataFrame(rows).sort_values(['challenge_order','baseline']).reset_index(drop=True); summ=summarize(res)
    table=summ[['baseline','readability_mean','split_rescue_rate','null_rejection_rate','false_regime_readout_rate','hidden_collapse_rate','misaligned_split_rate']]
    write_csv(out/'baseline_results.csv',res); write_csv(out/'baseline_summary.csv',summ); write_csv(out/'paper_baseline_table.csv',table)
    rep={'benchmark':'DistinctionAtlas','version':'0.4.4','mode':'conventional_baselines','n_challenges':int(priv.shape[0]),'n_evaluations':int(res.shape[0]),'outputs':{'paper_table':rel(out/'paper_baseline_table.csv')}}
    write_json(out/'baseline_report.json',rep); print(json.dumps(rep,indent=2)); return 0
if __name__=='__main__': raise SystemExit(main())
