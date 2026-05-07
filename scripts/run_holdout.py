#!/usr/bin/env python3
"""Run a small generator-family holdout check."""
from __future__ import annotations
import os
for v in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(v,"1")
os.environ.setdefault("MPLCONFIGDIR","/tmp/distinction-atlas-matplotlib")
import json, sys
from pathlib import Path
import pandas as pd
REPO=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(REPO/'src'))
from distinction_atlas.io import write_csv, write_json
from distinction_atlas.observers import default_observers
from distinction_atlas.protocols import BlindProtocolConfig, make_blind_challenges, run_blind_recognition, summarize_blind_protocol

def rel(p): return str(Path(p).resolve().relative_to(REPO.resolve()))
CAL=("null_stationary","manifest_split","hidden_split","edge_tension")
HELD=("compression_trap","feedback_closure")
SELECT={"single_manifest_high","tension_observer","audit_high","full_ecology"}

def run(mechs,seeds,label):
    _,_,full=make_blind_challenges(BlindProtocolConfig(mechanisms=mechs,seeds=seeds,shuffle_seed=411 if label=='calibration' else 719))
    obs=[o for o in default_observers() if o.name in SELECT]
    res=run_blind_recognition(full,obs); res['split']=label
    summ=summarize_blind_protocol(res); summ['split']=label; summ['mechanism_families']='+'.join(mechs)
    return res,summ

def main():
    out=REPO/'outputs'/'holdout'; out.mkdir(parents=True, exist_ok=True)
    r1,s1=run(CAL,tuple(range(8)),'calibration')
    r2,s2=run(HELD,tuple(range(12)),'heldout_supported_families')
    res=pd.concat([r1,r2],ignore_index=True); summ=pd.concat([s1,s2],ignore_index=True)
    table=summ[summ.observer.isin(SELECT)][['split','observer','blind_readability_mean','split_rescue_rate','hidden_collapse_rate','mean_ari','n_challenges','mechanism_families']].sort_values(['split','blind_readability_mean'],ascending=[True,False]).reset_index(drop=True)
    write_csv(out/'holdout_results.csv',res); write_csv(out/'holdout_summary.csv',summ); write_csv(out/'paper_holdout_table.csv',table)
    rep={'benchmark':'DistinctionAtlas','version':'0.4.4','mode':'generator_family_holdout','calibration_families':list(CAL),'heldout_families':list(HELD),'outputs':{'paper_table':rel(out/'paper_holdout_table.csv')}}
    write_json(out/'holdout_report.json',rep); print(json.dumps(rep,indent=2)); return 0
if __name__=='__main__': raise SystemExit(main())
