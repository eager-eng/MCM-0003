from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'code'))
from 问题二求解 import *

def test_all_masks_and_replay():
    for k,c in cases.items():
        y,l=one(1,c,True)
        np.testing.assert_array_equal(y,one(1,c))
        t=frame(y[None,:])
        assert (l[:,2]==2).sum()==1335
        if 'fail' in c and not c.get('half'):
            assert not np.any((l[:,2]==0)&(l[:,3]==c['fail'])&(l[:,1]>=c.get('at',0)))
        assert t.Tall[0]>=t.Taud[0]>=t.Twalk[0]
        assert t.R180[0]==t.R_aud[0]+t.R_staff[0]
        assert not y[40:46].any()
        assert (y[20:26]<=y[1393:1399]).all()
        assert y[1448]==y[52]-3+(y[1439:1444].sum()-y[52])
def test_late_stair():
    y,l=one(1,cases['S2_Z1'],True)
    turn=l[l[:,2]==4]
    assert len(turn)>0 and (turn[:,4]>0).all()
    assert y[1465]==0 and y[1461]==y[1467]==len(turn)
    assert not one(1,cases['S1_Z1'])[1461]
def test_partial():
    y,l=one(10,cases['half_S2_P2'],True)
    x=l[(l[:,2]==0)&(l[:,3]==45),1]
    assert len(x)>1 and np.diff(x).min()>=2/(1.07*1.3*.9)-1e-8
def test_guide():
    for p in [dict(hear=0),dict(guide=0)]:
        x=one(2,p);assert x[33]==x[34]==0
    assert one(2,dict(guide=0))[32]>0
def test_recovery():
    for k,i in [('S1_P1',47),('S1_P4',6)]:
        y=one(i,cases[k]);assert (y[64:1399]>0).all()
        assert (y[1800:1873]<=y[1900:1973]).all()
def test_measurement():
    x=many({},50)
    assert 53<x[:,47].mean()<55 and (x[:,10]>0).any()
    row=x[0].copy()
    row[64:1399]=179;row[64]=180;row[10:16]=0;row[13]=1
    t=frame(row[None,:]);assert t.pass180[0]==0 and t.R180[0]==1
def test_closure_prefix():
    for k in reps:
        _,a=one(12,{},True);_,b=one(12,cases['T60_S2_'+k],True)
        for tr in (a,b):assert (tr[:,1]<60).any()
        np.testing.assert_array_equal(a[(a[:,1]<60)&(a[:,2]==0)],b[(b[:,1]<60)&(b[:,2]==0)])
