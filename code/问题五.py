from 问题四 import *
from pathlib import Path
import json,sys,itertools,hashlib
out5=root/'outputs/问题五计算结果'
pr5=root/'outputs/问题五准备'
for d in [out5,pr5,out5/'逐场']:d.mkdir(exist_ok=True)
src5=root/'code/q5_events.cpp'
dll=root/'tmp'/('q5_'+sha(src5)[:12]+'.dll')
if not dll.exists():subprocess.run(['g++','-std=c++17','-O3','-static','-shared','-o',str(dll.relative_to(root)),'code/q5_events.cpp'],check=True)
fn=ctypes.CDLL(str(dll)).sim5;fn.argtypes=f.argtypes
sites=['UW','UE','PW','PE','F']
keys=['S0','S1_E3','S2_E3','S1_P2','S2_P2','S1_Z1','S2_Z1','S2_H4','S2_H6','half_S2_P2']
ri=[0,1,*range(4,12)]
met=metrics[:30]+['H4','H6','tail','maxcontact']+['G'+str(i)+s for i in [7,8] for s in ['contact','heard','yes','err','change','repeat','leave','exit','tasks']]
def csv(d,name,folder=out5):
 pd.DataFrame(d).to_csv(folder/(name+'.csv'),index=False,encoding='utf-8-sig')
def opt(k,b,pos=(),mode='',which=0):
 pm=setup('A',k,**dict(O={},M=dict(m=3),B=dict(b=8),L=dict(l=4))[b])
 par,ex,c=pm
 ids=[sites.index(h)+1 for h in pos];c[13]=len(pos);c[14:14+len(pos)]=ids
 c[16:19]=ex[6:9];c[23]=5
 if mode=='noise':c[16]=.6
 if mode=='error':c[17:19]=.6,.15
 if mode=='nosplit':c[19]=1
 if mode in ('mute','late','handover'):c[dict(mute=20,late=21,handover=22)[mode]]=ids[which]
 if mode=='short':c[23]=3
 return pm
def one(i,pm,log=None):
 par,ex,c=pm;x=np.zeros(5100);r=prep4(i)
 if ex[20]!=1 or par[18]!=60:
    r=r.copy();r[:1328]*=ex[20];r[1328]=par[18]
 n=fn(ptr(S),ptr(par),ptr(AR[0]),ptr(widths),(20261217+i*0xd1342543de82ef95)%(1<<64),ptr(x),None if log is None else ptr(log),ptr(ex),ptr(geo),ptr(r),ptr(c))
 if n<0:raise RuntimeError((n,i,ex[:5],c[:24]))
 if log is not None:return log[:n]
 return x
def batch(k,b,pos=(),n=400,start=1,mode='',which=0,raw=False):
 pm=opt(k,b,pos,mode,which)
 x=np.array(list(pool4.map(partial(one,pm=pm),range(start,start+n))))
 e=x[:,3600:4935+len(pos)];a=e[:,:1329];oc=x[:,3520:3571]
 assert (e>0).all() and (x[:,10:16].sum(1)==(e>=180).sum(1)).all() and (x[:,52:55].sum(1)==1329).all() and (x[:,3500:3509].sum(1)==1013).all()
 if raw:return x
 duties=np.c_[x[:,20:26],x[:,5006],x[:,5022]]
 ct=np.c_[x[:,26:32],x[:,5000],x[:,5016]]
 return np.c_[e.max(1),(e>=180).sum(1),a.max(1),(a>=180).sum(1),a[:,1326:].max(1),oc[:,:48].max(1),oc[:,48:51],x[:,1739:1748].sum(1),x[:,1649:1651],x[:,1549:1551],duties.sum(1),duties.max(1),ct.sum(1),x[:,52:55],x[:,1445:1447].sum(1),x[:,3445],x[:,3443],x[:,3441],x[:,3444],x[:,36],x[:,1415:1417].sum(1),a[:,1010:1326].max(1),((x[:,3110:3426]>=65)&(a[:,1010:1326]<180)).sum(1),x[:,2034],x[:,3503],x[:,3505],e.max(1)-a.max(1),ct.max(1),x[:,5000:5007],x[:,4935],x[:,5050],x[:,5016:5023],x[:,4936],x[:,5051]]
idx=pd.read_csv(dest/'逐场索引.csv').query("group=='A'").set_index(['case','arm'])
@lru_cache(16)
def ref(k,b):
 item=idx.loc[(k,b)];file=dest/'逐场'/item.file
 assert sha(file)==item.sha256
 x=np.load(file)
 return np.c_[x[:,:30],x[:,33],x[:,35],x[:,0]-x[:,2]]
def run(k,b,pos,n,start,mode='',which=0):
 d=out5/'逐场'/f"{b}_{'-'.join(pos)}_{k}_{mode}{which}_{start}_{n}_{sha(src5)[:10]}.npy"
 if not d.exists():np.save(d,batch(k,b,pos,n,start,mode,which))
 return np.load(d)
if __name__=='__main__' and 'smoke' in sys.argv:
 print(len(cases),keys,flush=True)
 for b in 'OMBL':
    z=batch('S0',b,n=8);print(b,z.shape,abs(z[:,:33]-ref('S0',b)[:8]).max(),flush=True)
 for site in sites:
    x=batch('S0','O',[site],n=40);print(site,x.mean(0)[34:43],flush=True)
