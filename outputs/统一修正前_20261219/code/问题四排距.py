# Independent input audit. Do not overwrite Q1-Q3 or the frozen comparison.
from 问题四筛选 import *
import 问题四统计 as st,问题四 as m,问题四筛选 as t
def audit():
    m.S=S.copy()
    m.S[:527,6]=S[:527,5]
    for obj in (m,t,st):
        obj.dest=dest/'排距修正'
        obj.pre=pre/'排距修正'
    (t.dest/'逐场').mkdir(exist_ok=True,parents=True)
    t.pre.mkdir(exist_ok=True)
    t.init()
    t.train()
    t.formal()
    sel=json.loads((t.pre/'锁定.json').read_text())
    print(sel,flush=True)
    if set(sel)=={'B8','L4_0'}:st.main()
    else:
        rows=[]
        for h,c in sel.items():
            for g in 'AC':
                for k in cases:
                    x=data(g,k,c);a=data(g,k,{})
                    diff=x[:,:2]-a[:,:2]
                    rows.append([g,k,h,*np.median(a[:,:2],0),*np.median(x[:,:2],0),*np.median(diff,0),*np.percentile(st.boot(diff[:,0]),[2.5,97.5]),x[:,0].min(),(x[:,0]<180).sum()])
        save(pd.DataFrame(rows,columns='group case arm T0 R0 T R dT dR lo hi minT pass180'.split()),'正式配对',t.dest)
if __name__=='__main__':audit()
