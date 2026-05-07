#!/usr/bin/env python3
"""Supplementary hybrid noisy-background demonstration.

This is not a real external-domain validation. It embeds the controlled split in
an AR-style noisy background so reviewers can inspect that the interface test is
not tied to the closed-form toy traces used by the main phase module.
"""
from __future__ import annotations
import os
for v in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(v,"1")
os.environ.setdefault("MPLCONFIGDIR","/tmp/distinction-atlas-matplotlib")
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
REPO=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(REPO/'src'))
from distinction_atlas.io import write_csv, write_json
from distinction_atlas.observers import default_observers, observe_trajectory
from distinction_atlas.protocols import summarize_blind_protocol

def rel(p): return str(Path(p).resolve().relative_to(REPO.resolve()))

def make(seed=0, n=160, split_time=80):
    rng=np.random.default_rng(seed); t=np.arange(n)
    bg=np.zeros((n,2))
    for i in range(1,n): bg[i]=0.86*bg[i-1]+rng.normal(0,0.38,2)
    phase=0.20*(t-split_time)+rng.normal(0,0.25,n); branch=(np.sin(phase)>0).astype(int); branch[t<split_time]=0
    sign=np.where(branch==1,1.0,-1.0); sign[t<split_time]=0.0
    x=bg[:,0]+0.08*sign+rng.normal(0,.25,n)
    y=bg[:,1]+0.05*sign+rng.normal(0,.25,n)
    z=0.35*bg[:,0]+2.7*sign+rng.normal(0,.35,n)
    tension=np.clip((t-(split_time-30))/30,0,1)+rng.normal(0,.05,n)
    return pd.DataFrame({'t':t,'true_regime':branch,'split_active':(t>=split_time).astype(int),'x':x,'y':y,'z':z,'tension':tension,'mechanism':'hybrid_noisy_background','seed':seed,'run_id':f'hybrid_noisy_background-{seed}','challenge_id':f'hybrid-{seed:03d}','challenge_order':seed})

def main():
    out=REPO/'outputs'/'hybrid_demo'; out.mkdir(parents=True,exist_ok=True)
    full=pd.concat([make(s) for s in range(12)],ignore_index=True)
    obs=[o for o in default_observers() if o.name in {'single_manifest_high','audit_high','full_ecology'}]
    rows=[]
    for _,df in full.groupby('challenge_id',sort=False):
        for o in obs:
            r=observe_trajectory(df.copy(),o); r['challenge_id']=df.challenge_id.iloc[0]; r['challenge_order']=int(df.challenge_order.iloc[0]); rows.append(r)
    res=pd.DataFrame(rows); summ=summarize_blind_protocol(res)
    write_csv(out/'hybrid_challenges.csv', full); write_csv(out/'hybrid_results.csv',res); write_csv(out/'hybrid_summary.csv',summ)
    fig,ax=plt.subplots(figsize=(8.5,4.2)); example=full[full.challenge_id=='hybrid-000']
    ax.plot(example.t, example.x, label='manifest x')
    ax.plot(example.t, example.z, label='audit z')
    ax.axvline(80, linestyle='--', linewidth=1)
    ax.set_title('Hybrid noisy-background demo: manifest access can hide a supported split')
    ax.set_xlabel('time'); ax.set_ylabel('observed value'); ax.legend(loc='upper right', fontsize=8)
    fig.tight_layout(); fig.savefig(out/'fig_hybrid_demo.png', dpi=180); plt.close(fig)
    rep={'benchmark':'DistinctionAtlas','version':'0.4.4','mode':'hybrid_noisy_background_demo','not_external_domain_validation':True,'outputs':{'summary':rel(out/'hybrid_summary.csv'),'figure':rel(out/'fig_hybrid_demo.png')}}
    write_json(out/'hybrid_report.json', rep); print(json.dumps(rep,indent=2)); return 0
if __name__=='__main__': raise SystemExit(main())
