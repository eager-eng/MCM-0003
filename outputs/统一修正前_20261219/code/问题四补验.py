from 问题四筛选 import *
from 问题一无障碍 import extend
import 问题一 as q
def normal():
 cpp4=root/'code/q4_normal.cpp'
 lib4=root/'tmp'/('n4_'+sha(cpp4)[:12]+'.dll')
 if not lib4.exists():subprocess.run(['g++','-std=c++17','-O3','-shared','-static','-o',str(lib4.relative_to(root)),'code/q4_normal.cpp'],check=True)
 fn=ctypes.CDLL(str(lib4)).simulate
 fn.argtypes=q.engine().simulate.argtypes
 def one(i):
    y=np.zeros(q.offset+1326)
    n=fn(ptr(layout),ptr(params),ptr(AR[0]),ptr(widths),(20261216+i*0xd1342543de82ef95)%(1<<64),ptr(y),None)
    assert n>=0
    return y
 out={}
 for j,key in enumerate(['base','B8','L4_0','base_fix','B8_fix','L4_0_fix']):
    layout=S.copy()
    if j>=3:layout[:527,6]=layout[:527,5]
    params=np.array(list(q.base.values())+[j%3],float)
    y=np.array(list(pool4.map(one,range(1,501))))
    if not j:assert np.array_equal(y,q.batch(1,500))
    out[key]=extend(y)[0].Taud_cond
    print(key,out[key].median(),flush=True)
 save(pd.DataFrame(out),'日常',dest)
def corrected():
 import 问题四 as main
 original=main.S
 main.S=S.copy();main.S[:527,6]=S[:527,5]
 rows=[]
 for g in 'AC':
    for k in small:
        a=batch4(g,k,1,2000)
        for name in ['B8','L4_0']:
            x=batch4(g,k,1,2000,**allcfg[name])
            rows.append([g,k,name,*np.median(a[:,:2],0),*np.median(x[:,:2],0),*np.median(x[:,:2]-a[:,:2],0)])
        save(pd.DataFrame(rows,columns='group case arm T R Tx Rx dt dr'.split()),'排距复核',dest)
 main.S=original
if __name__=='__main__':normal();corrected()
