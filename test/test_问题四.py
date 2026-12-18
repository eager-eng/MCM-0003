from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'code'))
from 问题四筛选 import *
from 问题四统计 import get
def test_main():
 verify()
 for g in 'AC':
    for key in ['O','B','L']+(['M'] if g=='A' else []):
        for k in cases:
            z=get(g,k,key)
            assert np.isfinite(z).all() and (z[:,17:20].sum(1)==1329).all()
            assert (z[:,30:39].sum(1)==1013).all()
            assert (z[:,48:57]<=z[:,30:39]).all()
            assert np.all((z[:,0]<180)==(z[:,1]==0))
            opt={'O':{},'B':dict(b=8),'L':dict(l=4),'M':dict(m=3)}[key]
            for i in [1,1000,2000]:
                assert np.array_equal(batch4(g,k,i,1,False,**opt)[0],z[i-1])
        print(g,key,'checked',flush=True)
 for k in cases:
    a,b,c=[get('A',k,h) for h in 'OML']
    assert np.allclose((b-a)+(c-b),c-a)
 for g in 'AC':
    for k in small:
        x=batch4(g,k,1,10,l=4,end=0,m=0)
        assert np.array_equal(x,get(g,k,'O')[:10])
 print('passed')
if __name__=='__main__':test_main()
