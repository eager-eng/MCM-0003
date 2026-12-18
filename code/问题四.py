from 问题三实验 import *
src4=Path(__file__).with_name('q4_events.cpp')
dest=root/'outputs/问题四计算结果'; pre=root/'outputs/问题四准备'
for d in [dest,pre,dest/'逐场']:d.mkdir(exist_ok=True)
dll4=root/'tmp'/('q4_'+sha(src4)[:12]+'.dll')
if not dll4.exists():subprocess.run(['g++','-std=c++17','-O3','-static','-shared','-o',str(dll4.relative_to(root)),'code/q4_events.cpp'],check=True)
f=ctypes.CDLL(str(dll4)).sim4;f.argtypes=lib.sim2.argtypes+[ctypes.c_void_p]
pool4=ThreadPoolExecutor(26)
@lru_cache(None)
def prep4(i):
 z,ix=reaction(i)
 return np.r_[np.maximum(0,np.exp(3.93+.44*z)-2),60.,ix.astype(float)]
def setup(g,k,b=0,l=0,m=None,pat=0,p=.1,vis=.8,follow=.85,foot=.2,split=.5,end=1e8,dim=0,flip=0,edge=.15,common=0,**kw):
 c=cases[k]|kw
 a=default|c;d=extra|dict(know=1 if g=='C' else .2)|c
 par=np.array([a[k] for k in default],float)
 ex=np.array([d[k] for k in extra]+[g=='A',g=='C',c.get('legacy',0)],float)
 if m==None:m=(3 if b&4 or l&4 else 0)|(4 if l&8 and not l&16 else 0)
 cfg=np.zeros(32+1326)
 cfg[:13]=b,l,m,p,vis,follow,foot,split,end,dim,flip,edge,common
 if l&1:cfg[32:1042]=patterns[pat if pat!=1 else 1+(g=='C')]
 cfg[1042:]=bal
 return par,ex,cfg
bal=(seat.row.iloc[1010:].str[0]!='3').to_numpy(float)
patterns={}
def sim4(i,pm):
 par,ex,cfg=pm
 x=np.zeros(3600);r=prep4(i)
 if ex[20]!=1 or par[18]!=60:
    r=r.copy();r[:1328]*=ex[20];r[1328]=par[18]
 n=f(ptr(S),ptr(par),ptr(AR[0]),ptr(widths),(20261217+i*0xd1342543de82ef95)%(1<<64),ptr(x),None,ptr(ex),ptr(geo),ptr(r),ptr(cfg))
 if n<0:raise RuntimeError((n,i,ex[:5],cfg[:13]))
 return x
tau=pd.read_csv(root/'outputs/问题三准备/厅门路径.csv').groupby('H').metres.min().to_numpy()/1.19
metrics='T R aud Ra wc indoor main west east back Y1 Y2 yw1 yw2 duty maxpost contacts E P Z P23 ring err seen changed moved D Btime Z180 wait'.split()+[j+str(h) for j in ['H','cap','pre'] for h in range(1,10)]
def batch4(g,k,start,n,raw=False,**opts):
 pm=setup(g,k,**opts)
 x=np.array(list(pool4.map(partial(sim4,pm=pm),range(start,start+n))))
 check(x,g)
 if raw:return x
 e=x[:,64:1399 if g=='A' else 1393];a=e[:,:1329];h=x[:,3500:3509]
 assert (h.sum(1)==1013).all()
 oc=x[:,3520:3571]
 cap=np.ceil(np.maximum(0,180-x[:,2050:2059]-tau)*(widths[6:15]-.30)*.9*1.30)
 cap-=x[:,2060:2069]-h
 return np.c_[e.max(1),(e>=180).sum(1),a.max(1),(a>=180).sum(1),a[:,1326:].max(1),oc[:,:48].max(1),oc[:,48:51],x[:,1739:1748].sum(1),x[:,1649:1651],x[:,1549:1551],x[:,20:26].sum(1),x[:,20:26].max(1),x[:,26:32].sum(1),x[:,52:55],x[:,1445:1447].sum(1),x[:,3445],x[:,3443],x[:,3441],x[:,3444],x[:,36],x[:,1415:1417].sum(1),a[:,1010:1326].max(1),((x[:,3110:3426]>=65)&(a[:,1010:1326]<180)).sum(1),x[:,2034],h,cap,x[:,3510:3519]]
def verify():
 for k in cases:
    n=2000 if k in small else 1
    for g in 'AC':
        e=baseline(k)[0] if g=='A' else loadC(k)
        x=batch4(g,k,1,n,True)
        assert np.array_equal(x[:,64:64+e.shape[1]],e[:n]),(k,g)
    if n>1:print('verified',k,flush=True)
