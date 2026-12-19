from pathlib import Path
import pandas as pd
import numpy as np
root=Path(__file__).resolve().parents[1]/'outputs'
def read(i,k):return pd.read_csv(root/f'问题{i}计算结果'/(k+'.csv'))
def test_ties():
 for i,name,n in [('四','备用门复核',42),('五','增员备用门复核',36)]:
    x=read(i,name)
    assert len(x)==n and (x[['dT','daud','dR','dRa']]==0).all().all()
    if i=='四':
        assert (x.E2+x.E3+x.E4==6000).all()
        z=x.query("case=='S1_E3' and arm=='O'")
        assert len(z)==2 and (z.E2==2994).all() and (z.E4==3006).all()
def test_b1():
 x=read('四','定向短栏')
 assert len(x)==118 and x.n.sum()==236000 and not x.pass180.any()
 for k in ['W','E']:
    assert (x[k+'match']<=x[k+'assigned']).all() and (x[k+'match']<=x[k+'target']).all()
    assert (x[k+'target']<=x[k+'source']).all()
    a=x.query("case=='S0'")
    assert (a[k+'match']==a[k+'assigned']).all()
 assert a.set_index('group').dR.to_dict()==dict(A=-10,C=7)
 assert not x.query("case=='S1_P1'").Wassigned.any()
 assert not x.query("case=='S2_P1'").Wmatch.any()
 v=read('四','定向短栏风险')
 assert len(v)==1180 and v.query("lower>0").groupby('group').case.nunique().to_dict()==dict(A=53,C=59)
def test_budget():
 a=read('五','定向短栏预算')
 b=read('五','成本账').query("arm=='B'")
 assert len(a)==len(b)==18 and np.allclose(a.EAC,2*b.EAC)
