from 问题五选位 import *
arms=lock()
base='OMBL'
pairs=[('M','O'),('B','O'),('L','O'),('L','M')]
for h in arms:
 for r in dict.fromkeys(['O','M','B','L',h[0]+'1',h[0]+'2' if h[1]=='S' else h[0]]):
    if h!=r and (len(r)==1 or h[1]!='1'):pairs.append((h,r))
for t in ['1','2','S']:pairs.append(('M'+t,'O'+t))
def dat(h,k,n):
 b,p=arms.get(h,(h,()))
 z=ref(k,h) if h in base else run(k,b,p,2000,1)
 if n<=2000:return z[:n,:33]
 return np.vstack([z[:,:33],*[run(k,b,p,1000,s)[:,:33] for s in range(2001,n,1000)]])
def calc(n):
 data={h:[dat(h,k,n) for k in cases] for h in [*base,*arms]}
 riskby={h:cube(ls) for h,ls in data.items()}
 rows=[];risks=[]
 def onepair(z):
    h,r=z
    d,w=riskby[h];e,v=riskby[r]
    low,high=bounds(d-e,w-v)
    rr=[];tt=[]
    for ix,k in enumerate(cases):
        x=data[h][ix];y=data[r][ix];diff=x-y
        pt=np.median(diff,0)
        rec=dict(arm=h,ref=r,case=k,n=n)
        for j in [0,1,2,3,4,5,10,11,14,15,16,20,21,30,31,32]:
            name=met[j];rec[name]=np.median(x[:,j]);rec['d'+name]=pt[j]
            if j<4:
                lo,hi=np.percentile(bt(diff[:,j]),[2.5,97.5])
                rec['lo'+name]=lo;rec['hi'+name]=hi
        rec.update(fast=(diff[:,0]<0).mean(),minT=x[:,0].min(),pass180=(x[:,0]<180).sum(),P95=np.percentile(x[:,0],95),meanT=diff[:,0].mean(),meanRa=diff[:,3].mean(),harm=int((low[ix]>0).any()),unc=int((high[ix]>0).any()))
        rr.append(rec)
        for j,m in enumerate(ri):tt.append([h,r,k,n,met[m],d[ix,j]-e[ix,j],low[ix,j],high[ix,j]])
    return rr,tt
 for rr,tt in pool4.map(onepair,pairs):rows.extend(rr);risks.extend(tt)
 a=pd.DataFrame(rows);csv(a,'配对'+str(n))
 csv(pd.DataFrame(risks,columns='arm ref case n metric d95 lower upper'.split()),'风险'+str(n))
 print('computed',n,flush=True)
def compare(n,m):
 a,b=[pd.read_csv(out5/f'配对{i}.csv') for i in (n,m)]
 drift=(a[['dT','dRa']]-b[['dT','dRa']]).abs()
 bad=(drift>2).any(axis=1)|(a.harm!=b.harm)
 print(n,m,drift.max().to_dict(),bad.sum(),flush=True)
 csv(pd.concat([b[['arm','ref','case']],drift,bad.rename('flag')],axis=1),'漂移'+str(m))
 return bad.any()
if __name__=='__main__':
 for n in [2000,1000,3000,4000]:
    if not (out5/f'配对{n}.csv').exists():calc(n)
    if n==1000 and not compare(1000,2000):break
    if n==3000 and not compare(2000,3000):break
    if n==4000:compare(3000,4000)
