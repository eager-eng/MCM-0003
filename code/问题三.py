from 问题二求解 import *
import 问题二 as old
import time
cases={k:c for k,c in cases.items() if not k.startswith(('off','SM'))}
small=['S0']+[f'S{m}_{d}' for d in reps for m in (1,2)]
o=root/'outputs/问题三计算结果';pr=root/'outputs/问题三准备';fg=root/'figures/问题三计算结果'
for p in (o,pr,fg,o/'明细'):p.mkdir(exist_ok=True,parents=True)
cpp=Path(__file__).with_name('q3_events.cpp')
dll=root/'tmp'/('q3_'+sha(cpp)[:12]+'.dll')
if not dll.exists():subprocess.run(['g++','-std=c++17','-O3','-shared','-static','-o',str(dll.relative_to(root)),'code/q3_events.cpp'],cwd=root,check=True)
lib3=ctypes.CDLL(str(dll));lib3.sim3.argtypes=lib.sim2.argtypes
def run3(i,group='C',c=None,detail=False):
    c=c or {}
    staff=group in 'AD';full=group in 'CD'
    params=default|c
    d=extra|dict(know=1 if full else .2)|c
    pars=np.array([params[k] for k in default],float)
    ex=np.array([d[k] for k in extra]+[staff,full,c.get('legacy',0)],float)
    z,ix=reaction(i)
    mu,sig=(3.35,.38) if c.get('fast') else (3.93,.44)
    ready=np.r_[np.maximum(0,np.exp(mu+sig*z)-2)*d['response'],params['wc'],ix.astype(float)]
    x=np.zeros(3440);log=np.empty((80000,9)) if detail else None
    key=(20261217+i*0xd1342543de82ef95)%(1<<64)
    n=lib3.sim3(ptr(S),ptr(pars),ptr(AR[0]),ptr(widths),key,ptr(x),ptr(log),ptr(ex),ptr(geo),ptr(ready))
    if n<0:raise RuntimeError((i,group,c,n))
    return (x,log[:n]) if detail else x
def batch3(k,g='C',n=2000,start=1,**cfg):
    return np.array(list(pool.map(partial(run3,group=g,c=cases[k]|cfg),range(start,start+n))))
def baseline(k):
    p=old.o/'明细'/(k+'.npz')
    with np.load(p) as z:
        assert str(z['hash'])==sha(old.cpp)+sha(Path(old.__file__))
        return z['exits'],z['gate']
def check(x,g):
    e=x[:,64:1399 if g in 'AD' else 1393]
    assert ((e>=180).sum(1)==x[:,10:16].sum(1)).all()
    assert (x[:,52:55].sum(1)==1329).all()
    if g in 'BC':assert not x[:,20:35].any() and not x[:,2030:2034].any()
def valid_classroom_cache(h):
    # Reviewed D-only revision. Keep the actual producer hash in old C archives.
    current=sha(cpp)
    return h==current or (h,current)==(
        '414d2e37e7ab543ddaa01fcf5e8c611c4c6b884fdbfb339da06d7a9cccf18651',
        '0c507baa05ca37cdfbd66374fae6716695c214f9bb78ba1f50dc32b8fd468649')
def main():
    for k in small:
        a,b=baseline(k)
        x=batch3(k,'A',20)
        assert np.array_equal(x[:,64:1399],a[:20]) and np.array_equal(x[:,1400:2000].astype('f'),b[:20])
        for g in 'BCD':check(batch3(k,g,10),g)
    print('regression ok',flush=True)
    for k in cases:
        path=o/'明细'/(k+'.npz')
        if path.exists() and valid_classroom_cache(str(np.load(path)['hash'])):continue
        t=time.time()
        try:
            x=batch3(k);check(x,'C')
            np.savez(path,hash=sha(cpp),exits=x[:,64:1393],gate=x[:,1400:2000].astype('f'),ext=x[:,2100:3429].astype('u1'),h=x[:,2050:2090],meta=np.c_[x[:,:64],x[:,2030:2037]])
            print(k,round(time.time()-t,2),np.median(x[:,64:1393].max(1)),flush=True)
        except Exception as e:print('FAILED',k,e,flush=True)
if __name__=='__main__':main()
