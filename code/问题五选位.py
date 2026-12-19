from 问题五实验 import *
from numba import njit
@lru_cache(6)
def weights(n):
 return np.random.default_rng(20261219).multinomial(n,np.ones(n)/n,size=2000).T.copy().astype('int16')
@njit(cache=True,nogil=True)
def estimate(xs,order,w,p):
 n=len(order);r=(n-1)*(1-p);l=int(r);z=r-l
 v=np.zeros(w.shape[1]);a=np.zeros(w.shape[1],np.int32)
 for i in range(n):
    h=order[i];done=True
    for j in range(len(v)):
        y=a[j]
        if y>l+1:continue
        t=y+w[h,j];a[j]=t
        if y<=l and t>l:v[j]+=(1-z)*xs[h]
        if y<=l+1 and t>l+1:v[j]+=z*xs[h]
        if t<=l+1:done=False
    if done:break
 return v
def bt(x,p=.5):
 if x.min()==x.max():return np.full(2000,x[0],float)
 x=np.ascontiguousarray(x);return estimate(x,x.argsort()[::-1].copy(),weights(len(x)),p)
def bounds(delta,boot):
 err=boot-delta[:,:,None]
 return delta+np.percentile(err.min(0),5,1),delta+np.percentile(err.max(0),95,1)
def risk(x):
 return np.percentile(x[:,ri],95,axis=0),np.array([bt(x[:,i],.95) for i in ri])
def cube(data):
 ls=list(pool4.map(risk,data))
 return tuple(np.array(x) for x in zip(*ls))
def train():
 rows=[]
 for b in 'OM':
    orig=[run(k,b,(),400,300001) for k in keys]
    d,w=cube(orig)
    for pos in configs:
        x=[run(k,b,pos,400,300001) for k in keys]
        v,h=cube(x)
        lo,hi=bounds(v-d,h-w)
        y=np.median(np.array(x)-np.array(orig),1)
        rows.append(dict(bg=b,pos='+'.join(pos),nr=int((lo>0).any(1).sum()),worstT=y[:,0].max(),worstR=y[:,3].max(),S0R=y[0,3],commands=sum((t[:,35]+t[:,44+0]).mean() for t in x)/len(keys),contacts=x[0][:,[34,43]].sum(1).mean(),changes=x[0][:,[38,47]].sum(1).mean()))
 a=pd.DataFrame(rows);csv(a,'训练明细',pr5)
 rank=a.groupby('pos')[['nr','worstT','worstR','S0R','commands']].max().sort_values(['nr','worstT','worstR','S0R','commands'])
 print(rank.round(3),flush=True);csv(rank.reset_index(),'选位排序',pr5)
 one=next(k for k in rank.index if '+' not in k)
 two=next(k for k in rank.index if '+' in k and one in k.split('+'))
 both=next(k for k in rank.index if k in ['UW+UE','PW+PE'])
 res={'1':[one],'2':[one]+[k for k in two.split('+') if k!=one]}
 # Complement nested test with independent symmetric reconfiguration
 if set(res['2'])!=set(both.split('+')):res['S']=both.split('+')
 (pr5/'锁定站位.json').write_text(json.dumps(res,indent=2),'utf8')
 print(res,flush=True)
if __name__=='__main__':
 train();formal()
