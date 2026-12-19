"""核查五问现有结果。只读正式表，另在内存中重放代表场。不依赖旧版归档。"""
from pathlib import Path
import hashlib,json,os,sys
root=Path(__file__).resolve().parents[1]
os.chdir(root)
sys.path.insert(0,str(root/'code'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for ix in '一二三四五':
 meta=json.loads(Path(f'outputs/问题{ix}计算结果/复现.json').read_text('utf8'))
 files=meta.get('files',meta.get('sha256'))
 wrong=[k for k,v in files.items() if not Path(k).exists() or sha(Path(k))!=v]
 print(ix,len(files),'nonmatching',wrong,flush=True)
 assert not wrong
from pathlib import Path
import pandas as pd,numpy as np,hashlib
def base(i):return Path(f'outputs/问题{i}计算结果')
def read(i,n):return pd.read_csv(base(i)/(n+'.csv'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
s=read("一","全体条件逐场");t=read("四","日常")
assert len(s)==500 and np.array_equal(s.Taud_cond,t.base)
print('Q1',np.percentile(s.Taud_cond,[5,50,95]))
b=read("二","情景汇总").set_index('case');c=read("三","情景").set_index('case')
print('extra',set(b.index)-set(c.index))
q=read("四","逐场索引");f=read('四','正式配对')
assert len(q)==413 and len(f)==354
assert all(sha(base('四')/'逐场'/r.file)==r.sha256 for r in q.itertuples())
pro=0; worst=0;dd=[];dif=[]
for k in c.index:
 u={}
 for typ,ix in [('A','二'),('C','三')]:
    x=np.load(base(ix)/'明细'/(k+'.npz'))['exits']; assert x.shape==(2000,1335 if typ=='A' else 1329)
    y=x[:,:1329];z=y[:,:1326]
    assert np.isfinite(x).all() and (x>0).all()
    u[typ]=np.column_stack([x.max(1),(x>=180).sum(1),y.max(1),(y>=180).sum(1)])
    assert (z.max(1)<=y.max(1)).all() and (y.max(1)<=x.max(1)).all()
    pro+=len(x)
    d=q[(q['group']==typ)&(q['case']==k)].set_index('arm')
    v={a:np.load(base('四')/'逐场'/p) for a,p in d.file.items()}
    assert np.array_equal(u[typ],v['O'][:,:4])
    if typ=='A': assert np.allclose(np.median(u[typ],0),b.loc[k,['Tall','R180','Taud','R_aud']].values.astype(float),atol=.0001,rtol=0)
    for h in f[(f['group']==typ)&(f['case']==k)].itertuples():
        dx=v[h.arm]-v[h.ref]
        dd.append([np.median(dx[:,0])-h.dT, np.median(dx[:,1])-h.dR,np.median(dx[:,3])-h.delta_Ra])
    if k=='S0':
        print(typ,'O min',v['O'][:,0].min(),'Twalk vs aud',np.sum(y.max(1)!=z.max(1)))
 a=u['A'];l=u['C'];real=np.median(np.c_[a[:,2],l[:,2],a[:,3],l[:,3],l[:,2]-a[:,2],l[:,3]-a[:,3]],0)
 dif.append(real-c.loc[k,['A','C','RA','RC','dT','dR']].values.astype(float))
assert pro==236000 and len(dd)==354 and np.abs(dif).max()<1e-5 and np.abs(dd).max()<1e-5
print(pro,'q3 error',np.abs(dif).max(0),'q4',np.abs(dd).max(0))
idx=read('五','逐场索引')
assert all(sha(base('五')/'逐场'/r.file)==r.sha256 for r in idx.itertuples())
print(len(idx),'checks')
d=read('五','配对2000')
m=f.query("group=='A'").merge(d,on=['case','arm','ref'])
assert len(m)==236 and all(abs(m[i+'_x']-m[i+'_y']).max()<1e-5 for i in ['T','R','dT','dR','aud','Ra']) and abs(m.delta_Ra-m.dRa).max()==0
print('Q4-Q5',len(m),[(i,abs(m[i+'_x']-m[i+'_y']).max()) for i in ['T','R','dT','dR','aud','Ra']],abs(m.delta_Ra-m.dRa).max())
print('Q2 sensitivities',read('二','敏感性').shape,read('二','追加配对').shape)
print('P',read('四','正式配对').groupby('group').minT.min())

from 问题四 import batch4
for g in 'AC':
 x=batch4(g,'S1_E3',1,2000,True)
 print(g,'WC gates',np.unique(x[:,3426:3429],return_counts=True))
 for b in [1,8]:
    x,y=[batch4(g,'S0',1,100,b=b,p=p) for p in [0,1]]
    print('S0 p=0 vs p=1',g,b,np.array_equal(x,y),'errors',x[:,22].mean(),y[:,22].mean())
 for k in ['S0','half_S2_P2']:
    a=batch4(g,k,200001,100)
    for h in [1,2,4,8]:
        z=batch4(g,k,200001,100,b=h)
        print('screen',g,k,h,np.median(z[:,:2]-a[:,:2],0).round(2))
s=read('三','厅门')
print('H1-H3',s[s.H.le(3)&s.case.isin(['S2_P1','S2_P2'])].groupby('case').C.sum())
import sys

from 问题五统计 import arms,pairs,cases
import 问题五统计 as stat
# Force cache-only access for the formal Q5 verification.
def no_batch(*args,**kwargs):raise FileNotFoundError('Q5 cache missing')
stat.run.__globals__['batch']=no_batch
dat=stat.dat
base=stat.base
import numpy as np,pandas as pd
from pathlib import Path
o5=Path('outputs/问题五计算结果')
def testq5():
 keys=[*base,*arms]
 totals=[]
 for n in [2000,4000]:
    frame=pd.read_csv(o5/f'配对{n}.csv').set_index(['case','arm','ref'])
    r=pd.read_csv(o5/f'风险{n}.csv')
    assert len(frame)==len(pairs)*len(cases)==2183 and not frame.index.has_duplicates
    assert len(r)==21830
    harm=r.assign(bad=r.lower>0).groupby(['case','arm','ref']).bad.any().reindex(frame.index)
    assert (harm==frame.harm).all()
    best=10000;passed=0;err=0
    for k in cases:
        d={h:dat(h,k,n)[:,:4] for h in keys}
        for h,x in d.items():
            assert x.shape==(n,4) and (x[:,0]>=x[:,2]).all() and (x[:,1]>=x[:,3]).all() and (x[:,1]-x[:,3]<=6+(len(arms[h][1]) if h in arms else 0)).all()
            passed+=int((x[:,0]<180).sum())
            assert ((x[:,0]<180)==(x[:,1]==0)).all()
            best=min(best,x[:,0].min())
        for h,t in pairs:
            a=frame.loc[(k,h,t)]
            w=np.median(d[h]-d[t],axis=0)
            err=max(err,abs(w-np.array([a.dT,a.dR,a.daud,a.dRa])).max())
    print('q5',n,err,best,passed)
    assert err<1e-7 and not passed
testq5()
from 问题五成本 import bill
for k in (1,2):
 cost=lambda n:bill('L',N=n)['EAC']-bill('M'+str(k),N=n)['EAC']
 first=next(n for n in range(81) if cost(n)<0)
 print(k,first,cost(first-1),cost(first))
 assert first==(18 if k==1 else 8)
print('current cross-question numeric checks passed')