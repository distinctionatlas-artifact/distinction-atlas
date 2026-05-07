#!/usr/bin/env python3
"""Run threshold, audit-noise, and audit negative-control stress checks."""
from __future__ import annotations
import os
for v in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(v,"1")
os.environ.setdefault("MPLCONFIGDIR","/tmp/distinction-atlas-matplotlib")
import json, sys
from dataclasses import replace
from pathlib import Path
import numpy as np, pandas as pd
REPO=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(REPO/'src'))
from distinction_atlas.io import write_csv, write_json
from distinction_atlas.observers import default_observers
from distinction_atlas.protocols import BlindProtocolConfig, make_blind_challenges, run_blind_recognition, summarize_blind_protocol

def rel(p): return str(Path(p).resolve().relative_to(REPO.resolve()))
def select(names): return [o for o in default_observers() if o.name in names]

def threshold_sweep(full):
    rows=[]; sums=[]
    for fac in [0.8,1.0,1.2,1.5]:
        obs=[replace(o,detection_threshold=o.detection_threshold*fac) for o in default_observers()]
        r=run_blind_recognition(full,obs); r['stress_type']='threshold_multiplier'; r['stress_level']=fac
        s=summarize_blind_protocol(r); s['stress_type']='threshold_multiplier'; s['stress_level']=fac
        rows.append(r); sums.append(s)
    return pd.concat(rows,ignore_index=True), pd.concat(sums,ignore_index=True)

def audit_noise(full):
    rows=[]; sums=[]; obs=select({'single_manifest_high','audit_low','audit_high','full_ecology'}); zstd=float(full.z.std())
    for sig in [0.0,0.5,1.0,2.0]:
        rng=np.random.default_rng(20260427+int(sig*100)); p=full.copy(); p['z']=p['z']+rng.normal(0,sig*zstd,len(p))
        r=run_blind_recognition(p,obs); r['stress_type']='audit_z_noise_sigma'; r['stress_level']=sig
        s=summarize_blind_protocol(r); s['stress_type']='audit_z_noise_sigma'; s['stress_level']=sig
        rows.append(r); sums.append(s)
    return pd.concat(rows,ignore_index=True), pd.concat(sums,ignore_index=True)

def permute_z(full):
    rng=np.random.default_rng(20260507); out=[]
    for _,df in full.groupby('challenge_id',sort=False):
        df=df.copy(); df['z']=rng.permutation(df.z.to_numpy(float)); out.append(df)
    return pd.concat(out,ignore_index=True)

def irrelevant_z(full):
    rng=np.random.default_rng(20260508); mu=float(full.z.mean()); sd=float(full.z.std()); p=full.copy(); p['z']=rng.normal(mu,sd,len(p)); return p

def audit_controls(full):
    obs=select({'single_manifest_high','audit_high','full_ecology'})
    conds=[('unaltered_audit',full.copy()),('permuted_audit_within_challenge',permute_z(full)),('irrelevant_audit_noise',irrelevant_z(full))]
    rows=[]; sums=[]
    for label,p in conds:
        r=run_blind_recognition(p,obs); r['control_condition']=label
        s=summarize_blind_protocol(r); s['control_condition']=label
        rows.append(r); sums.append(s)
    res=pd.concat(rows,ignore_index=True); summ=pd.concat(sums,ignore_index=True)
    table=summ[['control_condition','observer','blind_readability_mean','split_rescue_rate','hidden_collapse_rate','null_rejection_rate']].rename(columns={'control_condition':'condition','blind_readability_mean':'readability'})
    return res,summ,table

def pick(summary, typ, lev, obs):
    return summary[(summary.stress_type==typ)&(summary.stress_level==lev)&(summary.observer==obs)].iloc[0]

def paper_table(ts,ns):
    out=[]
    for label,typ,lev in [('baseline','threshold_multiplier',1.0),('threshold x0.8','threshold_multiplier',0.8),('threshold x1.5','threshold_multiplier',1.5),('audit z noise 1.0 sigma','audit_z_noise_sigma',1.0),('audit z noise 2.0 sigma','audit_z_noise_sigma',2.0)]:
        s=ts if typ=='threshold_multiplier' else ns; f=pick(s,typ,lev,'full_ecology'); m=pick(s,typ,lev,'single_manifest_high')
        out.append({'condition':label,'full_ecology_readability':float(f.blind_readability_mean),'full_ecology_false_regime_readout':float(f.false_worldhood_rate),'full_ecology_hidden_collapse':float(f.hidden_collapse_rate),'single_manifest_high_readability':float(m.blind_readability_mean)})
    return pd.DataFrame(out)

def main():
    out=REPO/'outputs'/'stress_tests'; out.mkdir(parents=True, exist_ok=True)
    _,priv,full=make_blind_challenges(BlindProtocolConfig())
    tr,ts=threshold_sweep(full); nr,ns=audit_noise(full); cr,cs,ct=audit_controls(full); pt=paper_table(ts,ns)
    for name,df in [('threshold_sweep_results',tr),('threshold_sweep_summary',ts),('audit_noise_results',nr),('audit_noise_summary',ns),('audit_control_results',cr),('audit_control_summary',cs),('paper_stress_table',pt),('paper_audit_control_table',ct)]: write_csv(out/f'{name}.csv',df)
    rep={'benchmark':'DistinctionAtlas','version':'0.4.4','mode':'stress_tests','n_challenges':int(priv.shape[0]),'audit_negative_controls':['permuted_audit_within_challenge','irrelevant_audit_noise'],'outputs':{'paper_stress_table':rel(out/'paper_stress_table.csv'),'paper_audit_control_table':rel(out/'paper_audit_control_table.csv')}}
    write_json(out/'stress_report.json',rep); print(json.dumps(rep,indent=2)); return 0
if __name__=='__main__': raise SystemExit(main())
