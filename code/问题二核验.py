from 问题二求解 import *
from functools import lru_cache
@lru_cache(None)
def ranks(n):
    rng=np.random.default_rng([20261217,n])
    return np.partition(rng.integers(n,size=(1000,n)),(n//2-1,n//2),axis=1)[:,n//2-1:n//2+1]
def interval(v):
    z=np.sort(v);p=np.quantile(z[ranks(len(z))].mean(axis=1),[.025,.975])
    return [np.median(z),*p,(p[1]-p[0])/2]
def readcase(k):return pd.read_csv(o/'明细'/(k+'.csv'))
def audit():
    stats=[];pairs=[];diffs=[];gatesum=[];logrows=[];convergence=[]
    allcases={k:readcase(k) for k in cases}
    for k,c in cases.items():
        t=allcases[k]
        z=np.load(o/'明细'/(k+'.npz'))
        assert str(z['hash'])==sha(cpp)+sha(Path(__file__).with_name('问题二.py'))
        e=z['exits'];g=z['gate']
        np.testing.assert_allclose(e.max(1),t.Tall)
        assert np.all((e>=180).sum(1)==t.R180)
        assert np.all(g[:,400:473]<=g[:,500:573]+1e-6)
        assert np.all(g[:,36:39].sum(1)==t.E)
        assert np.all(e[:,1329:]>=t[[f'leave{j}' for j in range(1,7)]].values-1e-5)
        if 'fail' in c and not c.get('at') and not c.get('half'):assert not g[:,c['fail']].any()
        for j,name in enumerate(names):
            gatesum.append([k,name,*[g[:,i*100+j].astype(float).mean() for i in range(6)],g[:,400+j].max()])
        rep=int(np.argmin(abs(t.Tall-t.Tall.median())))+1
        y,trace=one(rep,c,True)
        np.testing.assert_array_equal(y[64:1399],e[rep-1])
        if 'fail' in c and not c.get('half'):
            assert not ((trace[:,2]==0)&(trace[:,3]==c['fail'])&(trace[:,1]>=c.get('at',0))).any()
        if k in ['S0','S2_E3','S2_P2','S2_Z1','S2_H4']:
            save(pd.DataFrame(trace,columns='id time op a b c d e f'.split()),'事件_'+k,o)
            tr=trace[trace[:,2]==2];v=tr[:,3:]
            np.testing.assert_allclose(v[:,1:5].sum(1),v[:,5])
            save(pd.DataFrame(v,columns='准备 释放或离岗 走行 等待 停等 离楼'.split()).assign(id=tr[:,0].astype(int)),'人员_'+k,o)
        r=dict(case=k,n=len(t),rep=rep,pass_count=int(t.pass180.sum()),minimum=t.Tall.min(),minWM=t.Twm.min())
        for col in 'Twalk Taud T95 tail Tall Tstaff Twm R180 R_aud R_staff R_wc staff_delay discovered reversed diverted detour WC1 WC2 WC3'.split():
            r[col+'05'],r[col],r[col+'95']=np.quantile(t[col],[.05,.5,.95])
        for col in 'Ewalk Pwalk Zwalk Eaud Paud Zaud E P Z unready row moving queue duty unresolved ready_mean release_mean unique_contact unique_heard unique_correct unique_wrong stale'.split():r[col]=t[col].mean()
        r['load']=t[[f'leave{i}' for i in range(1,7)]].sum(axis=1).mean()-30
        r['last_staff']=(t['last']>1329).sum()
        stats.append(r)
        vs={'Taud':t.Taud,'Tall':t.Tall}
        refs={}
        if k!='S0':
            refs['vsBase']='S0'
            if 'S2_' in k and not k.startswith('off'):refs['late']=k.replace('S2_','S1_')
            if k.startswith('off'):refs={'off_on':k[4:]}
            if k.startswith('SM'):refs['vsS1']='S1_'+k[-2:];refs['vsS2']='S2_'+k[-2:]
        for effect,ref in refs.items():
            z0=allcases[ref]
            d=t[['Taud','Tall','R180','pass180']]-z0[['Taud','Tall','R180','pass180']]
            row=dict(case=k,effect=effect,reference=ref)
            for col in d:
                for suffix,value in zip(['','Lo','Hi','Half'],interval(d[col])):row[col+suffix]=value
                if col in ('Taud','Tall'):vs[effect+col]=d[col]
            pairs.append(row)
            diffs.append(d.assign(case=k,effect=effect,id=t.id))
            if effect=='late':
                for col in d:np.testing.assert_allclose(t[col]-allcases['S0'][col],d[col]+(z0[col]-allcases['S0'][col]),atol=1e-6)
        for col,v in vs.items():
            for n in [1900,2000]:
                u=v[:n];m,l,h,w=interval(u)
                drift=max(abs(np.quantile(u,[.05,.95])-np.quantile(v[:n-100],[.05,.95]))) if col in ('Taud','Tall') else 0
                convergence.append([k,col,n,m,l,h,w,drift,int(w<=2 and drift<=5)])
        for j in range(1,7):
            logrows.append([k,j,*[t[p+str(j)].mean() for p in ['contact','hear','accept','mistake','leave','G','todo']]])
    save(pd.DataFrame(stats),'情景汇总',o)
    save(pd.DataFrame(pairs),'配对效应',o)
    save(pd.concat(diffs),'逐场配对',o)
    save(pd.DataFrame(convergence,columns='情景 指标 n 中位 下 上 半宽 分位漂移 通过'.split()),'收敛核查',o)
    save(pd.DataFrame(gatesum,columns='情景 截面 场均人数 等待人秒 队峰均值 阻塞秒 占用峰值均值 容量 占用峰值最大'.split()),'截面核验',o)
    save(pd.DataFrame(logrows,columns='情景 岗位 接触 听清 正确抽签 错误抽签 离岗 离楼 未交接'.split()),'六岗统计',o)
if __name__=='__main__':audit()
