from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'code'))
from 问题三实验 import *
def test_q3():
    checks=[]
    for k,c in cases.items():
        e=loadC(k)
        a,ag=baseline(k)
        x,l=run3(1,'A',c,True)
        assert np.array_equal(x[64:1399],a[0])
        staff=l[(l[:,0]>1329)&(l[:,2]==0)&(l[:,3]>=6)&(l[:,3]<15),3]
        assert sorted(staff)==[8 if c.get('fail')==9 else 9,12 if c.get('fail')==11 else 11]
        x,l=run3(1,'C',c,True)
        assert np.array_equal(x[64:1393],e[0]) and l[:,0].max()==1329 and not (l[:,2]==5).any()
        assert not (l[(l[:,2]==0),3]==c.get('fail',-1)).any() if c and not c.get('half') and not c.get('at') else True
        if k=='S0':orig=l
        if c.get('at'):
            t=c['at']
            assert np.array_equal(orig[orig[:,1]<t],l[l[:,1]<t]),k
        if c.get('mode')==2 and x[37]>=0:
            t=x[37]-extra['verify']
            assert np.array_equal(orig[orig[:,1]<t-1e-7],l[l[:,1]<t-1e-7]),k
        for g in 'BC':
            u=run3(2,g,c)
            w=run3(2,g,c|dict(hear=0,error=1,correct=0,fixedtime=2,msg=200,guide=0))
            assert np.array_equal(u,w)
        d=pd.read_csv(o/'明细'/(k+'.csv'))
        assert ((d.E+d.P+d.Z)==1329).all()
        assert (d.RC==(e>=180).sum(1)).all()
        assert (e[:,:1326].max(1)<=e.max(1)).all()
        assert (d.Hshort).all()
        checks.append([k,len(e),e.max(1).min(),int((e.max(1)<180).sum()),(e[:,:1326].max(1)>=180).sum()])
    assert (np.array([179.999,180.,180.001])>=180).sum()==2
    save(pd.DataFrame(checks,columns='case n minimum passed walk_late'.split()),'核验',o)
    print('59 scenarios passed')
    for m in [1,2]:
        for g in ['E3','P2','Z1']:
            k=f'S{m}_'+g
            a,_=baseline(k)
            x=batch3(k,'A')
            assert np.array_equal(a,x[:,64:1399])
    assert np.array_equal(baseline('S0')[0],batch3('S0','A')[:,64:1399])
    print('14000 A replays passed')
    scenarios={'S0':{},'legacy':dict(legacy=1),'fast':dict(fast=1),'k50':dict(response=.5)}
    rows=[]
    for k,params in scenarios.items():
        x=batch3('S0',**params)
        e=x[:,64:1393]
        ref=loadC('S0') if k=='S0' else np.load(o/'敏感性'/(k+'.npz'))['S0C']
        assert np.array_equal(yr(e),yr(ref) if k=='S0' else ref)
        a=baseline('S0')[0][:,:1329]
        delta=e.max(1)-a.max(1)
        ci=np.percentile(np.median(delta[np.random.default_rng(20261218).integers(0,2000,(1000,2000))],1),[2.5,97.5])
        rows.append([k,np.median(delta),*ci,*x[:,1406:1415].mean(0),*x[:,52:55].mean(0)])
    save(pd.DataFrame(rows,columns=['case','delta','lo','hi']+names[6:15]+list('EPZ')),'选路复核',o)
if __name__=='__main__':test_q3()
