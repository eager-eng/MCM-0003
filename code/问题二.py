from 问题一 import *
from scipy.special import ndtri,ndtr
import zipfile
from functools import partial
o=root/'outputs/问题二计算结果'; pr=root/'outputs/问题二准备'; fg=root/'figures/问题二计算结果'
for f in (o,pr,fg):f.mkdir(exist_ok=True,parents=True)
names=gates+' N1 N2 K1 K2 Z1 Z2 back1 back2'.split()
doors=names[39:48]+['Z1','Z2']
reps=['E3','P2','Z1']
def geometry():
    seg=read(14).tail(16)
    a=seg[['x1','y1']].values;b=seg[['x2','y2']].values
    def project(pt):
        u=np.clip(((pt-a)*(b-a)).sum(1)/((b-a)**2).sum(1),0,1)
        d=np.linalg.norm(a+u[:,None]*(b-a)-pt,axis=1)
        j=d.argmin()
        return seg.水平投影m.iloc[:j].sum()+u[j]*seg.水平投影m.iloc[j],d[j]*.07822
    w=read(11).set_index('ID')
    g=np.zeros(2656);rows=[]
    block=pd.read_csv(prep/'排段.csv').query('区=="B"').set_index('排段')
    for s in range(2):
        D,U=[project(w.loc[k+str(s+1),['中点x','中点y']].to_numpy(float)) for k in 'DN']
        g[2654+s]=abs(D[0]-U[0])+D[1]+U[1]
        for (r,e),z in seat[(seat.zone=='B')&(seat.wing==s)].groupby(['row','end']):
            key='起终'[e];p=project(block.loc[r,[key+'x',key+'y']].to_numpy(float))
            dist=[abs(p[0]-t[0])+p[1]+t[1] for t in (D,U)]
            for i in z.index:g[2*i:2*i+2]=dist
            rows.append([r,e,s,*p,*D,*U,*dist,z.l1.iloc[0]])
    assert (g[2020:2652]>0).all()
    save(pd.DataFrame(rows,columns='排 端 翼 里程 接入 D里程 D偏距 N里程 N偏距 至D 至N 原D'.split()),'二楼投影',pr)
    return g
geo=geometry()
cpp=root/'code/q2_events.cpp'
dll=root/'tmp'/('q2_'+sha(cpp)[:12]+'.dll')
if not dll.exists():subprocess.run(['g++','-std=c++17','-O3','-shared','-static','-o',str(dll.relative_to(root)),'code/q2_events.cpp'],cwd=root,check=True)
lib=ctypes.CDLL(str(dll));P=ctypes.c_void_p
lib.sim2.argtypes=[P]*4+[ctypes.c_uint64]+[P]*5
extra=dict(fail=-1,mode=0,at=0,half=0,guide=1,know=.2,hear=.85,correct=.8,error=.05,confirm=3,fixedtime=0,low=1,zw=.94,msg=10,handover=5,update=5,sight2=1,verify=2.5,upward=.8,turn=3,response=1,trim=0,wcready=1,zrate=1,reserve=2,counter=.2,relay=4,hdet=1,ranked=0,miss=-1)
default=base|dict(bv=1)
leaders=S[:,10].astype(int)-1
@lru_cache(None)
def reaction(i):
    rng=np.random.default_rng([20261217,i])
    z=rng.normal(size=1328);shared=rng.normal(size=N)
    ix=(leaders>=0)&(rng.random(N)[leaders]<.5)
    z[:N][ix]=(z[:N][ix]+shared[leaders[ix]])/np.sqrt(2)
    return z,ix
def one(i,case={},detail=False):
    assert not set(case)-set(default)-set(extra)-{'landing'}
    c=default|case;d=extra|case
    pars=np.array([c[k] for k in default],float);ex=np.array([d[k] for k in extra],float)
    z,ix=reaction(i)
    if d['trim']:z=ndtri(ndtr(z)*ndtr((np.log(183.4)-3.93)/.44))
    ready=np.r_[np.maximum(0,np.exp(3.93+.44*z)-2)*d['response'],c['wc']]
    ready[N:N+2]*=d['wcready']
    if d['ranked']:
        for j in range(3):
            ii=np.where(S[:,0]==j)[0]
            ranks=np.argsort(np.argsort(S[ii,1]))
            ready[ii[np.argsort(z[ii]+.25*(ranks-ranks.mean())/ranks.std())]]=np.sort(ready[ii])
    ready=np.r_[ready,ix.astype(float)]
    out2=np.zeros(2050);log=np.empty((80000,9)) if detail else None
    key=(20261217+i*0xd1342543de82ef95)%(1<<64)
    n=lib.sim2(ptr(S),ptr(pars),ptr(AR[c.get('landing',0)]),ptr(widths),key,ptr(out2),ptr(log),ptr(ex),ptr(geo),ptr(ready))
    if n<0:raise RuntimeError((i,case,n))
    return (out2,log[:n]) if detail else out2
def fault(k,m,**opts):return dict(fail=names.index(k),mode=m,**opts)
def many(c,n,start=1):return np.array(list(pool.map(partial(one,case=c),range(start,start+n))))
if __name__=='__main__':
    for k in [{}]+[fault(k,m) for k in reps for m in (1,2)]:
        x=many(k,20);print(k,x[:,64:1399].max(1).mean(),x[:,10:16].mean(0),x[:,35:38].mean(0))
