from 问题三 import *
sens={'k50':dict(response=.5),'k75':dict(response=.75),'k125':dict(response=1.25),'fast':dict(fast=1),'speed':dict(bv=1.08),'legacy':dict(legacy=1),'half_bias':dict(bh=.5*ln2),'no_bias':dict(bh=0),'no_follow':dict(bs=0),'double_follow':dict(bs=2*ln2),'joint':dict(response=.75,bh=0)}
shared={f'{k}_{v}':{k:v} for k,vs0 in dict(zw=[.78,1.1],low=[.5,1.5],wc=[30,120],relay=[2,10,1e-10],verify=[0,5]).items() for v in vs0}
music={'know10':dict(know=.1),'know50':dict(know=.5)}
def loadC(k):
    return np.load(o/'明细'/(k+'.npz'))['exits']
def yr(e):
    return np.column_stack([e[:,:1329].max(1),(e[:,:1329]>=180).sum(1)])
def sim(k,g,n,c,start=1):
    x=batch3(k,g,n,start,**c);check(x,g)
    return yr(x[:,64:1393])
def experiments(grid_only=False):
    base={k:dict(A=yr(baseline(k)[0]),C=yr(loadC(k))) for k in small}
    rng=np.random.default_rng(20261218)
    rows=[]
    for k in small:
        a,c=base[k].values()
        b=d=np.empty((0,2))
        for n in [400,1000,2000]:
            b=np.vstack((b,sim(k,'B',n-len(b),{},len(b)+1)))
            d=np.vstack((d,sim(k,'D',n-len(d),{},len(d)+1)))
            inter=c[:n]-d-b+a[:n]
            ix=rng.integers(0,n,(1000,n))
            ci=np.percentile(inter[ix].mean(1),[2.5,97.5],axis=0)
            if ((ci[1]-ci[0]<=[4,10])&(inter[:n//2].mean(0)*inter[n//2:].mean(0)>=0)).all():break
        np.savez(o/('四格_'+k+'.npz'),A=a[:n],B=b,C=c[:n],D=d)
        for i,unit in enumerate(['time','R']):
            z=np.array([a[:n],b,c[:n],d])[:,:,i]
            aa,bb,cc,dd=z.mean(1)
            assert np.allclose((z[2]-z[3])-(z[1]-z[0]),(z[2]-z[1])-(z[3]-z[0]))
            rows.append([k,unit,n,aa,bb,cc,dd,bb-aa,cc-dd,cc-bb,dd-aa,inter[:,i].mean(),*ci[:,i]])
        print(k,n,flush=True)
    save(pd.DataFrame(rows,columns='case unit n A B C D M0 M1 K0 K1 I lo hi'.split()),'四格',o)
    rows=[]
    flows=[]
    for g in 'CD':
        n=len(np.load(o/'四格_S0.npz')[g])
        x=batch3('S0',g,n)
        check(x,g)
        assert np.array_equal(yr(x[:,64:1393]),np.load(o/'四格_S0.npz')[g])
        flows.append([g,n,*x[:,52:55].mean(0),np.isin(x[:,2100:3429],[45,46]).sum(1).mean()])
    save(pd.DataFrame(flows,columns='group n E P Z P23'.split()),'四格门流',o)
    if grid_only:return
    sd=o/'敏感性';sd.mkdir(exist_ok=True)
    for label,cfg in (sens|shared|music).items():
        keys=small[2::2] if label.startswith(('relay','verify')) else small
        runs={}
        for n in [400,2000]:
            for k in keys:
                for g in 'AC':
                    key=k+g
                    if (g=='A' and label in sens) or (g=='C' and label in music):runs[key]=base[k][g][:n];continue
                    arr=runs.get(key,np.empty((0,2)))
                    runs[key]=np.vstack((arr,sim(k,g,n-len(arr),cfg,len(arr)+1)))
            delta=np.array([np.median(runs[k+'C']-runs[k+'A'],0) for k in keys])
            orig=np.array([np.median((base[k]['C']-base[k]['A'])[:n],0) for k in keys])
            if n==2000:break
            expand=label in ('legacy','fast','k50','k75','speed','no_bias','joint') or (delta*orig<=0).any()
            for g in 'AC':
                y=np.stack([runs[k+g] for k in keys])
                u=np.stack([base[k][g][:n] for k in keys])
                expand|=((y[:,:,0]<180)!=(u[:,:,0]<180)).any()
                for sub in ([slice(1,None,2),slice(2,None,2)] if len(keys)==7 else [slice(None)]):
                    expand|=(np.median(y[sub],1).argmax(0)!=np.median(u[sub],1).argmax(0)).any()
            if not expand:break
        np.savez(sd/(label+'.npz'),**runs)
        for k in keys:
            a,c=runs[k+'A'],runs[k+'C']
            rows.append([label,k,n,*np.median(a,0),*np.median(c,0),*np.median(c-a,0),int(sum(c[:,0]<180)),c[:,0].min()])
        print(label,n,flush=True)
        save(pd.DataFrame(rows,columns='param case n A RA C RC dT dR pass180 minT'.split()),'敏感性',o)
    (pr/'参数.json').write_text(json.dumps(dict(seed=20261217,params=default|extra,cases=cases,sensitivity=sens|shared|music),indent=2),encoding='utf8')
if __name__=='__main__':experiments('--grid-only' in sys.argv)
