"""全局 Python 启动，C++17 DLL 仅负责事件堆。python code/问题一.py [check|base|sweep|all]"""
import os,sys,time,ctypes,subprocess,json,platform,hashlib,shutil
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from importlib.metadata import version
from 问题一数据整理 import DATA,root,prep,out,seed,save,read,pd,np,Path
import math
ln2=math.log(2)
base=dict(bv=.90,vs=.95,bq=.90,rho=3,dist=1,slope=7/11,qs=1.01,pg=.5,ready=1,vr=.6,
          up=5,pp=.05,bt=ln2/10,bh=ln2,bs=ln2,window=5,wv=.8,m=2,wc=60,width=0,
          pad=0,rail=.15,cw=0,asc=1,boost=-1,platform=1,spill=0,late=-1,closed=0,
          fixed=0,hr=1,three=0,post=1,factor=1.10,sight=0,lanes=2)
gates='A1 A2 A3 A4 A5 A6 H1 H2 H3 H4 H5 H6 H7 H8 H9 D1 D2 R1a R2a R1b R2b J1 J2'.split()+[f'RC{i:02}' for i in range(1,14)]+' F1 F2 F3 E1 E2 E3 E4 E5 P1 P2 P3 P4 X1 Y1 Y2 OUT0 OUT1 OUT2 ADA R1a2 R2a2 R1b2 R2b2 R1end2 R2end2'.split()
fields='walk total peak wait busy block first last headway poolpeak cap'.split()
cols='Twalk last zone prep row move queue P considered paired split WC1 WC2 WC3 events inside exited clear Fbound'.split()
seat=pd.read_csv(prep/'步行席位.csv')
S=seat.assign(zone=seat.zone.map(dict(O=0,M=1,B=2)))['zone d wing gate alt l1 l2 visible prev next pair'.split()].to_numpy()
S=np.ascontiguousarray(S,dtype='d')
ring=pd.read_csv(prep/'环廊.csv')
AR={k:np.ascontiguousarray(x.iloc[:,3:],dtype='d') for k,x in ring.groupby('落点')}
W=pd.read_csv(prep/'逐门宽度.csv').set_index('ID').原宽.to_dict()
widths=np.array([W.get(g[:2] if g.startswith(('R1','R2')) else g,0) for g in gates],dtype='d')
widths[55:]=0  # second clocks copied after boosts, final two slots are storage only
def ptr(arr):return arr.ctypes.data if arr is not None else None
src=root/'code/q1_events.cpp'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
@lru_cache
def engine():
    dll=root/'tmp'/('q1_'+sha(src)[:12]+'.dll')
    dll.parent.mkdir(exist_ok=True)
    if not dll.exists():
        subprocess.run(['g++','-std=c++17','-O3','-shared','-static','-o',str(dll.relative_to(root)),'code/q1_events.cpp'],cwd=root,check=True)
    dll=ctypes.CDLL(str(dll))
    P=ctypes.c_void_p
    dll.simulate.argtypes=[P]*4+[ctypes.c_uint64,P,P]
    dll.trial.argtypes=[ctypes.c_int,P,ctypes.c_double,ctypes.c_double,ctypes.c_double,ctypes.c_int,P]
    return dll
def trial(a,r1,r2,lag=0,cap=100):
    a=np.ascontiguousarray(a,dtype='d')
    ans=np.zeros((2,len(a)))
    assert engine().trial(len(a),ptr(a),r1,r2,lag,cap,ptr(ans))==len(a)
    return ans
G=len(gates);N=1326;offset=32+G*11
def run(idx,config=None,detail=False):
    c=dict(config or {})
    if c.get("lanes",2) not in (1,2):raise ValueError("lanes")
    arc=AR[c.pop('landing',0)]
    w=widths
    if 'one' in c:
        name,delta=c.pop('one')
        w=widths.copy()
        w[gates.index(name)]+=delta
    if not set(c)<=set(base):raise KeyError(c)
    par=np.array(list((base|c).values()),dtype='d')
    y=np.zeros(offset+N);log=np.empty((80000,9)) if detail else None
    key=(seed+idx*0xd1342543de82ef95)%(1<<64)
    n=engine().simulate(ptr(S),ptr(par),ptr(arc),ptr(w),key,ptr(y),ptr(log))
    if n<0:raise RuntimeError((n,idx,c))
    return (y,log[:n]) if detail else y
def gate(x):
    return x[...,32:offset].reshape(*x.shape[:-1],G,11)
def table(x):
    df=pd.DataFrame(x[:,:len(cols)],columns=cols)
    ar=x[:,offset:]
    a=np.sort(ar,axis=1)
    for k,j in [('first',0),('T50',662),('T90',1193),('T95',1259)]:
        df[k]=a[:,j]
    df['tail']=df.Twalk-df.T95
    for zone in 'OMB':
        b=ar[:,seat.zone.eq(zone)]
        df[zone]=b.max(axis=1)
        df[zone+'50']=np.sort(b,axis=1)[:,(b.shape[1]-1)//2]
    df['lower']=df[['Twalk','WC1','WC2','WC3']].max(axis=1)
    for j in range(1,4):df['S'+str(j)]=df.Twalk-df['WC'+str(j)]
    df['Ppct']=df.P*100/N
    df['top']=np.array(gates)[gate(x)[:,:,3].argmax(1)]
    df['Taud']=np.nan;df['upper']=np.nan
    df['state']='3人末段未知'
    df['id']=np.arange(1,len(x)+1)
    return df
workers=min(12,max(1,(os.cpu_count() or 2)-1))
pool=ThreadPoolExecutor(workers)
def batch(start,n,config=None):
    engine()
    return np.array(list(pool.map(lambda i:run(i,config),range(start,start+n))))
if __name__=='__main__' and sys.argv[1:]==['check']:
    engine()
    print(trial(np.zeros(5),1.,2.))
    t=time.time()
    for cfg in [{'fixed':1},{}]:
        x=batch(1,30,cfg)
        print(table(x).select_dtypes('number').median())
        print(pd.DataFrame(gate(x).mean(0),columns=fields,index=gates).nlargest(8,'wait').round(2))
    print('60 runs',time.time()-t)

def bounds(w,b,lo=None,hi=None):
    """Conditional envelope only. Missing endpoint is kept missing."""
    values=np.array(b,dtype=float)
    if np.isnan(w):return (np.nan,np.nan)
    low=np.zeros(len(values)) if lo is None else np.array(lo,dtype=float)
    lower=max([w]+[a+(0 if np.isnan(l) else l) for a,l in zip(values,low) if np.isfinite(a)])
    if hi is None or not np.isfinite(values+np.array(hi,dtype=float)).all(): return lower,np.nan
    return lower,max(w,max(values+hi))
def ci(x,stream=0):
    a=np.asarray(x)
    rng=np.random.default_rng([seed,stream,len(a)])
    b=rng.integers(len(a),size=(1000,len(a)))
    left,right=np.quantile(np.median(a[b],axis=1),[.025,.975])
    return left,right,(right-left)/2
def reference():
    rng=np.random.default_rng([seed,888])
    rows=[];data=[]
    for room,n,nf,L,B,w,observed in [('E17',27,9,7.9,5.2,.60,[28,70]),('E15',16,1,7.,5.,.50,[21,34,44])]:
        for kind,obs in enumerate(observed):
            samples=[]
            for rep in range(1000):
                d=rng.random(n)*L+rng.random(n)*B
                speed=np.where(np.arange(n)<nf,1.32,1.62)
                sig=np.sqrt(np.log(1.25))
                delay=[np.zeros(n),rng.lognormal(np.log(20)-sig**2/2,sig,n),np.maximum(0,rng.normal(20,10,n))][kind]
                y=trial(delay+d/speed,1.33*w,1.33*.48)[1].max()
                samples.append(y);data.append([room,kind,rep+1,y])
            a,m,b=np.quantile(samples,[.05,.5,.95])
            rows.append([room,['无','对数正态','正态'][kind],obs,a,m,b,m-obs,100*abs(m-obs)/obs,a<=obs<=b])
    save(pd.DataFrame(rows,columns='房间 延迟 观测 P05 模拟中位 P95 偏差 相对误差百分数 落入'.split()),'外部回测',out)
    save(pd.DataFrame(data,columns='房间 延迟编号 场次 结果'.split()),'回测逐场',out)
def baseline():
    history=[];ok=0;arr=[];prev=None
    for n in range(200,2001,100):
        arr.append(batch(1 if n==200 else n-99,200 if n==200 else 100))
        x=np.vstack(arr);a,m,b=np.quantile(x[:,0],[.05,.5,.95]);l,r,h=ci(x[:,0])
        stable=prev is not None and h<=2 and max(abs(a-prev[0]),abs(b-prev[1]))<=5
        ok=ok+1 if stable else 0;prev=(a,b)
        history.append([n,a,m,b,l,r,h,ok])
        if ok>=2 and n>=500:break
    print('base',history,flush=True)
    save(pd.DataFrame(history,columns='场次 P05 中位 P95 左 右 半宽 连续满足'.split()),'基准收敛',out)
    save(table(x),'基准逐场',out)
    np.savez_compressed(out/'基准明细.npz',x=x,ids=seat.id.values,gates=gates,fields=fields)
    allg=pd.DataFrame(gate(x).reshape(-1,11),columns=fields)
    allg.insert(0,'gate',np.tile(gates,n));allg.insert(0,'id',np.repeat(np.arange(1,n+1),G))
    save(allg,'逐场截面',out)
    dt=allg.groupby('gate',sort=False)[fields].mean()
    dt['top']=table(x).top.value_counts().reindex(gates,fill_value=0)/n
    dt['peak95']=allg.groupby('gate').peak.quantile(.95)
    save(dt.reset_index(),'截面汇总',out)
    rep=int(np.argmin(abs(x[:,0]-m)))+1
    y,log=run(rep,detail=True)
    assert np.array_equal(y,x[rep-1])
    tr=log[log[:,2]==0]
    ev=pd.DataFrame(tr[:,[0,1,3,4,5,6,7,8]],columns='id t gate src dest enter arrive m'.split())
    for k in ['id','gate','src','dest']:ev[k]=ev[k].astype(int)
    ev['name']=ev.gate.map(lambda j:gates[j] if j<G else '入'+gates[j-G])
    ev['wait']=ev.t-ev.arrive
    ev['rep']=rep
    save(ev,'代表场事件',out)
    save(pd.DataFrame(log[log[:,2]==1][:,[0,1,3,4,5,6,7,8]],columns='id t stage node choice cost prob draw'.split()),'代表场候选',out)
    people=pd.DataFrame(log[log[:,2]==2][:,[0,3,4,5,6,7,8]],columns='id group ready solo release moving wait'.split())
    people['wc']= ['']*N+['WC1','WC2','WC3']
    people['access']=np.r_[np.full(N+2,np.nan),base['wc']]
    people.loc[people.id==1329,['ready','solo']]=np.nan
    people['route']=ev.groupby('id').name.agg('→'.join).values
    people['exit']=np.r_[y[offset:],np.full(3,np.nan)]
    people['status']=['已离楼']*N+['候梯点后未知']*3
    people['lastIndoor']=np.r_[np.full(N,np.nan),y[11:14]]
    people=people.merge(seat.iloc[:,:5],on='id',how='left')
    people.loc[people.id>N,'zone']='M'
    save(people,'代表场逐人',out)
    return x
def scenarios():
    factors={}
    for key,values in dict(ready=[.5,2],pg=[0,1],pp=[0,.15],bt=[ln2/5,ln2/20],bh=[0,2*ln2],bs=[0,2*ln2],window=[2,10],
                          bv=[.75,1],bq=[.75,1],vr=[.45,.75,1.19*.9],hr=[.75,1.5],rho=[2,4],pad=[-.05,.05],rail=[.10,.20],
                          width=[-.16,.16],dist=[.98,1.02],cw=[2.44,2.63],up=[2,10],asc=[.8],landing=[-1,1],closed=[1],
                          three=[1],platform=[.5],wc=[30,120],wv=[.6,1.],m=[1.5,2.5],spill=[1],late=[0,5]).items():
        for val in values:factors[f'{key}={val:.6g}']={key:val}
    factors.update(steep=dict(vs=.85,qs=.94,slope=.75),gentle=dict(vs=1,qs=1.09,slope=6.5/12),
                   joint1=dict(ready=2,bq=.75),joint2=dict(pp=.15,bh=0))
    for g in gates[:17]+gates[36:48]:
        for dw in [-.16,.16]:factors[g+f'{dw:+.2f}']=dict(one=[g,dw])
    for g in 'D1 D2 R1a R2a R1b R2b RC06 RC08 H4 H6 A3 A4 F1 F2 F3'.split():
        factors['boost_'+g]=dict(boost=gates.index(g))
    factors['boost_F']=dict(boost=-2)
    factors['A_sameWing']=dict(sight=1)
    factors['A_noView']=dict(sight=-1)
    return factors
def diff(y,x):
    d={}
    for k,j in [('dt',0),('side',7),('considered',8),('lastchange',1)]:
        d[k]=(y[:,j]!=x[:,j]).astype(float) if j==1 else (y[:,j]-x[:,j])*(100/N if j==7 else 1)
    d['tail']=d['dt']-np.partition(y[:,offset:],1259)[:,1259]+np.partition(x[:,offset:],1259)[:,1259]
    d['topchange']=(gate(y)[:,:,3].argmax(1)!=gate(x)[:,:,3].argmax(1)).astype(float)
    for j in range(3):d['dwc'+str(j+1)]=y[:,11+j]-x[:,11+j]
    d['lower']=np.max(y[:,[0,11,12,13]],1)-np.max(x[:,[0,11,12,13]],1)
    for group,idx in [('A',slice(0,6)),('H',slice(6,15)),('D',slice(15,17)),('F',slice(36,39)),('E',slice(39,44))]:
        d[group+'peak']=gate(y)[:,idx,2].max(1)-gate(x)[:,idx,2].max(1)
    return pd.DataFrame(d)
def sweep():
    from 问题一无障碍 import service,Lift
    def full_time(x,lift):
        return np.maximum(x[:,0],[service(a,lift)[:,-1].max() for a in x[:,11:14]])
    sets=scenarios()
    (prep/'情景参数.json').write_text(json.dumps(dict(base=base,scenarios=sets),ensure_ascii=False,indent=2),encoding='utf8')
    x=batch(100001,30);selected=[];rows=[];detail=[]
    for name,c in sets.items():
        y=batch(100001,30,c);d=diff(y,x);m=d.median();r=[]
        if set(c)&set('width pad bq boost one wc spill closed m wv sight'.split()) or name in ['joint1','joint2','ready=2','pp=0.15','bh=0','late=0','late=5']:r.append('直接保留')
        if abs(m['dt'])>=2 or abs(m['tail'])>=2:r.append('时间')
        if abs(m.side)>=2:r.append('分流')
        if d.topchange.sum()>=6:r.append('等待首位')
        if np.max(abs(d.dt))>=40:r.append('长延迟')
        if r:selected.append(name)
        rows.append([name,m['dt'],m['tail'],m.side,d.topchange.sum(),abs(d.dt).max(),'、'.join(r) or '筛查止'])
        detail.append(d.assign(case=name,id=np.arange(1,31)))
    save(pd.concat(detail),'筛查逐对',out)
    save(pd.DataFrame(rows,columns='情景 dt tail side 首位变动 最大绝对变化 入选原因'.split()),'筛查',out)
    print('screen',len(sets),'selected',len(selected),flush=True)
    refs=batch(1,500);ref_full=full_time(refs,Lift())
    result=[];logs=[];pairs=[];compare={};late=[]
    for num,name in enumerate(selected):
        c=sets[name];ok=0;parts=[]
        for n in range(200,2001,100):
            if len(refs)<n:
                refs=np.vstack([refs,batch(len(refs)+1,n-len(refs))])
                ref_full=full_time(refs,Lift())
            parts.append(batch(1 if n==200 else n-99,200 if n==200 else 100,c))
            y=np.vstack(parts);x=refs[:n];d=diff(y,x)
            l,r,h=ci(d.dt,1);sl,sr,sh=ci(d.side,2)
            opt=Lift(speed=c.get('wv',.8),length=5*c.get('dist',1.))
            ah=ci(full_time(y,opt)-ref_full[:n],1)[2]
            ok=ok+1 if max(h,ah)<=2 and sh<=1 else 0
            logs.append([name,n,l,r,h,sl,sr,sh,ah,ok])
            if ok>=2:break
        d['id']=np.arange(1,n+1);d['case']=name;d['Twalk']=y[:,0];d['Tbase']=x[:,0]
        d['P']=y[:,7];d['Fwait']=gate(y)[:,36:39,3].sum(1)
        d['top']=np.array(gates)[gate(y)[:,:,3].argmax(1)]
        d['coverage']=y[:,16];pairs.append(d)
        if name in ('ready=2','bq=0.75','joint1','pp=0.15','bh=0','joint2'):compare[name]=d.dt.to_numpy()
        if 'late' in c:
            j=c['late'];ix=np.where((seat.row=='AC')&(seat.end==0)&(seat.index!=j))[0]+offset
            for k in range(n):
                late.append([name,k+1,y[k,1]==j+1,y[k,offset+j],np.median(y[k,ix]-x[k,ix]),np.max(y[k,ix]-x[k,ix])])
        result.append([name,n,np.median(y[:,0]),d.dt.median(),l,r,h,d['tail'].median(),d.side.median(),sl,sr,d.lastchange.mean(),d.topchange.mean(),int(ok>=2)])
        if num%10==0: print(num,name,n,round(d.dt.median(),3),flush=True)
    inter=[]
    for a,b,c in [('joint1','ready=2','bq=0.75'),('joint2','pp=0.15','bh=0')]:
        n=min(len(compare[k]) for k in [a,b,c])
        z=compare[a][:n]-compare[b][:n]-compare[c][:n]
        inter.append([a,n,np.median(z),*ci(z,6)])
    save(pd.DataFrame(inter,columns='组合 n 交互中位 左 右 半宽'.split()),'交互检验',out)
    save(pd.DataFrame(late,columns='情景 场次 是否最后 本人离楼 同排其余中位差 同排最大差'.split()),'晚离场',out)
    save(pd.concat(pairs),'正式逐对',out)
    save(pd.DataFrame(logs,columns='情景 n 左 右 半宽 sideL sideR sideH 全体半宽 达标批次'.split()),'配对收敛',out)
    save(pd.DataFrame(result,columns='情景 n Twalk dt 左 右 半宽 dTail dSide sideL sideR 换人率 首位变化率 收敛'.split()),'正式配对',out)
def manifest():
    files=[*DATA.glob('*.csv'),*prep.glob('*.*'),src,*root.glob('code/问题一*.py'),*root.glob('test/test_问题一.py'),*root.glob('题目/*.pdf')]
    info=dict(python=sys.executable,version=sys.version,compiler=subprocess.check_output(['g++','-dumpversion']).decode().strip(),
              packages={k:version(k) for k in ('numpy','pandas','matplotlib')},workers=workers,seed=seed,baseline='1..n',screen='100001..100030',
              sha256={str(f.relative_to(root)):sha(f) for f in files})
    (out/'复现.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'all'
    if mode in ('base','all'):
        baseline()
        reference()
    if mode in ('sweep','all'):sweep()
    manifest()

