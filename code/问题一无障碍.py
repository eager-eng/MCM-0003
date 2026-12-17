"""v1.3 只用于正常散场。承接候梯事件，保留无实测末段时的未知栏。"""
from dataclasses import dataclass, replace, asdict
import json
import numpy as np
import pandas as pd
from 问题一数据整理 import save, out, prep

@dataclass(frozen=True)
class Lift:
    capacity:int=1       # 每批可服务的轮椅位，不作设备铭牌推断
    board:float=7.0      # 到上层开门后开始进梯
    alight:float=10.0    # 下层出梯并清出操作区
    close:float=2.7
    flight:float=7.5     # 关好至对层开门，已含开门
    length:float=5.0     # 离开操作区后至跨外门的附加距离
    speed:float=.8
    extra:float=0.0      # 每批调度前的额外占用
    initial:float=0.0    # 初次可响应时刻
    def __post_init__(self):
        if self.capacity not in (1,2,3) or min(self.speed,self.board,self.alight,self.flight)<=0 or min(self.close,self.length,self.extra,self.initial)<0:
            raise ValueError('Invalid service parameters')

def service(arrivals,c=Lift()):
    """初始轿厢停在下层，门已关。上层到站时冻结本批名单，同刻按WC序号。"""
    if len(arrivals)!=3 or not all(np.isfinite(arrivals)) or min(arrivals)<0:
        raise ValueError('需要三人的完整条件到达记录')
    order=sorted(range(3),key=lambda i:(arrivals[i],i))
    free=c.initial
    visits=[None]*3
    batch=0
    while order:
        batch+=1
        dispatch=max(free,arrivals[order[0]])+c.extra
        opened=dispatch+c.flight
        n=sum(arrivals[i]<=opened for i in order[:c.capacity])
        lower=opened+n*c.board+c.close+c.flight
        for rank,i in enumerate(order[:n]):
            start=opened+rank*c.board
            clear=lower+(rank+1)*c.alight
            exit_time=clear+c.length/c.speed
            visits[i]=(batch,arrivals[i],dispatch,opened,start,start-arrivals[i],lower,clear,exit_time)
        free=lower+n*c.alight+c.close
        order=order[n:]
    return np.asarray(visits,dtype=float)

def extend(x,c=Lift()):
    from 问题一 import offset,gate
    # 三人独立候梯，保留所有人在等候空间内也不会溢出。总停留人数与真实人数分开。
    if not np.isfinite(x[:,11:14]).all() or np.any(x[:,16]!=1326) or np.any(x[:,15]!=3):
        raise ValueError('上游覆盖不完整，不能计算1,329人条件值')
    if (gate(x)[:,54,10]<6).any():
        raise ValueError('候梯区不足，应重新计算门厅占用')
    detail=np.stack([service(row,c) for row in x[:,11:14]])
    e=detail[:,:,-1]
    all_times=np.sort(np.c_[x[:,offset:],e],axis=1)
    assert all_times.shape==(len(x),1329) and np.isfinite(all_times).all()
    a=all_times[:,-1]
    wcmax=e.max(1)
    m=pd.DataFrame(dict(id=np.arange(1,len(x)+1),Twalk=x[:,0],Taud_cond=a,
          Tfirst_cond=all_times[:,0],T50_cond=all_times[:,664],T90_cond=all_times[:,1196],
          T95_cond=all_times[:,1262],tail_cond=a-all_times[:,1262],lastWC=wcmax,
          added=a-x[:,0],margin=x[:,0]-wcmax,lastID=np.where(wcmax>x[:,0],1327+e.argmax(1),x[:,1]).astype(int),
          trips=detail[:,:,0].max(1).astype(int),exited_cond=1329,inside_cond=0))
    assert np.allclose(a,np.maximum(x[:,0],wcmax))
    for j in range(3):
        m['exitWC'+str(j+1)]=e[:,j]
    return m,detail

def tables(raw):
    from 问题一 import batch,gate,ci,scenarios
    n=len(raw)
    m,detail=extend(raw)
    save(m,'全体条件逐场',out)
    log=pd.DataFrame(detail.reshape(-1,9),columns='批次 到候梯点 调度 上层开门 开始登梯 等待 下层开门 离开操作区 跨外门'.split())
    log.insert(0,'人员',np.tile(['WC1','WC2','WC3'],n))
    log.insert(0,'场次',np.repeat(np.arange(1,n+1),3))
    save(log,'电梯逐人事件',out)
    rec=[]
    for k in ['Tfirst_cond','T50_cond','T90_cond','T95_cond','Taud_cond','tail_cond','lastWC','margin','added','exitWC1','exitWC2','exitWC3']:
        rec.append([k,*np.quantile(m[k],[.05,.5,.95]),*ci(m[k])])
    save(pd.DataFrame(rec,columns='指标 P05 中位 P95 左 右 半宽'.split()),'全体条件汇总',out)
    history=[];prev=None;ok=0
    for i in range(200,n+1,100):
        lo,mid,hi=np.quantile(m.Taud_cond[:i],[.05,.50,.95])
        l,r,h=ci(m.Taud_cond[:i])
        stable=prev is not None and h<=2 and max(abs(lo-prev[0]),abs(hi-prev[1]))<=5
        ok=ok+1 if stable else 0
        history.append([i,lo,mid,hi,l,r,h,ok]);prev=lo,hi
    assert ok>=2,'全体条件结果未收敛，需追加基准场次'
    save(pd.DataFrame(history,columns='场次 P05 中位 P95 左 右 半宽 连续满足'.split()),'全体条件收敛',out)
    # 在预留区被占用的极端情况下全程扣留三人份空间，重新仿真所有场次。
    blocked=batch(1,n,dict(spill=1))
    from 问题一 import offset
    assert np.array_equal(raw[:,offset:],blocked[:,offset:]) and np.array_equal(raw[:,11:14],blocked[:,11:14])
    occupancy=pd.DataFrame({'场次':m.id,'门厅容量':gate(raw)[:,39,10],'常规峰值':gate(raw)[:,39,9],
                            '持续占道峰值':gate(blocked)[:,39,9],'步行组差':blocked[:,0]-raw[:,0]})
    save(occupancy,'候梯空间复核',out)
    cases={'基准':({},{}),'每批两人':({},dict(capacity=2)),
           '下层2米':({},dict(length=2)),'下层12米':({},dict(length=12)),
           '较慢装卸':({},dict(board=11.6,alight=15.3)),
           '慢梯':({},dict(flight=11,close=3.3)),
           '每批额外30秒':({},dict(extra=30)),'每批额外60秒':({},dict(extra=60)),
           '每批额外90秒':({},dict(extra=90)),
           '第三人30秒接入':(dict(wc=30),{}),'第三人120秒接入':(dict(wc=120),{}),
           '第三人300秒接入':(dict(wc=300),{}),'第三人360秒接入':(dict(wc=360),{}),
           '慢行':(dict(wv=.6),dict(speed=.6)),'快行':(dict(wv=1),dict(speed=1)),
           '联合不利':(dict(wv=.6,wc=120),dict(speed=.6,length=12,board=11.6,alight=15.3,flight=11,close=3.3)),
           '联合不利且每批额外60秒':(dict(wv=.6,wc=120),dict(speed=.6,length=12,board=11.6,alight=15.3,flight=11,close=3.3,extra=60))}
    cache={():raw};summ=[];runs=[];history_lift=[]
    def get(key,size):
        current=len(cache[key]) if key in cache else 0
        if current<size:
            new=batch(current+1,size-current,dict(key))
            cache[key]=np.vstack([cache[key],new]) if current else new
        return cache[key][:size]
    for name,(config,params) in cases.items():
        key=tuple(config.items())
        for size in range(n,2001,100):
            result,journey=extend(get(key,size),Lift(**params))
            reference=m if size==n else extend(get((),size))[0]
            dt=result.Taud_cond-reference.Taud_cond
            l,r,h=ci(dt,1)
            prior=ci(dt.iloc[:-100],1)[2]
            history_lift.append([name,size,prior,l,r,h])
            if max(h,prior)<=2:break
        summ.append([name,size,*np.quantile(result.Taud_cond,[.05,.5,.95]),int((result.added>0).sum()),
                     result.added.max(),result.lastWC.median(),dt.median(),l,r,h,result.trips.mean(),int(max(h,prior)<=2)])
        runs.append(result.assign(case=name,delta=dt,base=reference.Taud_cond))
    save(pd.DataFrame(summ,columns='情景 场次 P05 中位 P95 末人乘梯场数 最大延长 三人完成中位 配对差 左 右 半宽 平均批次 收敛'.split()),'电梯敏感性',out)
    save(pd.DataFrame(history_lift,columns='情景 场次 上批半宽 左 右 半宽'.split()),'电梯配对收敛',out)
    save(pd.concat(runs),'电梯敏感性逐对',out)
    (prep/'电梯参数.json').write_text(json.dumps({'base':asdict(Lift()),'changes_upstream_then_lift':cases},ensure_ascii=False,indent=2),encoding='utf8')
    # 以同编号基准到梯时刻和保存的逐人到梯差重建原配对，沿用各次的步行组仿真。
    d=pd.read_csv(out/'正式逐对.csv')
    idx=d.id.to_numpy(int)-1
    paired=get((),max(n,int(idx.max())+1))
    assert np.allclose(d.Tbase,paired[idx,0])
    arrivals=paired[idx,11:14]+d[['dwc1','dwc2','dwc3']].to_numpy()
    cfg=scenarios()
    opt={k:Lift(speed=v.get('wv',.8),length=5*v.get('dist',1.)) for k,v in cfg.items()}
    end=np.array([service(a,opt[k])[:,-1].max() for a,k in zip(arrivals,d['case'])])
    q=d[['case','id','Twalk']].copy()
    q['lastWC']=end;q['Taud_cond']=np.maximum(end,d.Twalk)
    q['dTaud']=d.dt+np.maximum(end-d.Twalk,0)-extend(paired)[0].added.to_numpy()[idx]
    save(q,'全体条件逐对',out)
    rows=[]
    for k,z in q.groupby('case',sort=False):
        assert max(ci(z.dTaud.iloc[:-100],1)[2],ci(z.dTaud,1)[2])<=2
        rows.append([k,len(z),z.Taud_cond.median(),z.dTaud.median(),*ci(z.dTaud,1),sum(z.lastWC>z.Twalk)])
    save(pd.DataFrame(rows,columns='情景 n 全体中位 配对差 左 右 半宽 末人乘梯场数'.split()),'全体条件配对',out)
    return m

