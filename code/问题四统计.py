from 问题四筛选 import *
@lru_cache(5)
def draws(n):return np.random.default_rng(20261219).integers(n,size=(1000,n),dtype=np.int32)
def boot(x,p=.5):
 n=len(x)
 if x.min()==x.max():return np.full(1000,x[0])
 ix=draws(n)
 # When the paired median is a broad tied plateau, verify the rank first.
 if p==.5 and (x==0).mean()>.7 and (x[ix]==0).sum(1).min()>n//2+1:return np.zeros(1000)
 y=x[ix];r=p*(n-1);k=int(r)
 y.partition([k,k+1],axis=1)
 return y[:,k]+(r-k)*(y[:,k+1]-y[:,k])
def get(g,k,h,n=2000):
 return data(g,k,{'M':dict(m=3),'B':dict(b=8),'L':dict(l=4),'O':{}}[h],n)
def worker(u):
 g,k,h,c=u
 n=2000
 while True:
    x=get(g,k,h,n);a=get(g,k,c,n)
    dt=x[:,0]-a[:,0];dr=x[:,1]-a[:,1];bt=boot(dt)
    lo,hi=np.percentile(bt,[2.5,97.5])
    drift=abs(np.median(dt)-np.median(dt[:-100]))
    if n==5000 or hi-lo<=4 and drift<=1:break
    n+=500
 br=boot(dr)
 rec=dict(group=g,case=k,arm=h,ref=c,n=n,T0=np.median(a[:,0]),T=np.median(x[:,0]),P5=np.percentile(x[:,0],5),P95=np.percentile(x[:,0],95),minT=x[:,0].min(),pass180=sum(x[:,0]<180),dT=np.median(dt),lo=lo,hi=hi,meanT=dt.mean(),drift=drift,better=(dt<0).mean(),equal=(dt==0).mean(),worse=(dt>0).mean(),R0=np.median(a[:,1]),R=np.median(x[:,1]),dR=np.median(dr),loR=np.percentile(br,2.5),hiR=np.percentile(br,97.5),meanR=dr.mean())
 if k.startswith('S2_'):
    key=k.replace('S2_','S1_')
    rec['late']=np.median(dt-(get(g,key,h)[:,0]-get(g,key,c)[:,0])) if n==2000 else np.nan
 for j in range(2,30):
    rec[metrics[j]]=np.median(x[:,j]);rec['delta_'+metrics[j]]=np.median(x[:,j]-a[:,j])
 ri=[0,1,*range(4,12)]
 # fixed first 2000 for a joint family
 x=x[:2000];a=a[:2000]
 delta=np.percentile(x[:,ri],95,0)-np.percentile(a[:,ri],95,0)
 dist=np.array([boot(x[:,j],.95)-boot(a[:,j],.95) for j in ri])
 return rec,delta,dist,boot(x[:,0]-a[:,0])
def main():
 rows=[];risk=[];hh=[]
 for g in 'AC':
    for h in 'OBL':
        x=get(g,'S0',h)
        for j in range(9):
            y=x[:,30+j];z=x[:,39+j]
            hh.append([g,h,j+1,y.mean(),z.mean(),(y>z).mean(),x[:,48+j].mean()])
    for h,c in [('B','O'),('L','O')]+([('M','O'),('L','M')] if g=='A' else []):
        keys=list(cases)
        with ThreadPoolExecutor(6) as pp:res=list(pp.map(worker,[(g,k,h,c) for k in keys]))
        pts=np.array([r[1] for r in res]);sample=np.stack([r[2] for r in res])
        err=sample-pts[:,:,None]
        top=np.percentile(err.max(0),95,1);bot=np.percentile(err.min(0),5,1)
        wt=np.stack([r[3] for r in res[:23]])
        win=wt==wt.max(0)
        for i,(rec,d,_,_) in enumerate(res):
            rec['worstProb']=np.mean(win[i]/win.sum(0)) if i<23 else np.nan
            rows.append(rec)
            for j,m in enumerate([0,1,*range(4,12)]):
                risk.append([g,keys[i],h,c,metrics[m],d[j],d[j]+bot[j],d[j]+top[j]])
        save(pd.DataFrame(rows),'正式配对',dest)
        save(pd.DataFrame(risk,columns='group case arm ref metric d95 lower upper'.split()),'同时界',dest)
        print(g,h,c,flush=True)
 save(pd.DataFrame(hh,columns='group arm gate count cap exceed before'.split()),'厅门',dest)
if __name__=='__main__':main()
