from 问题四统计 import *
import 问题四 as engine
def build():
 s=src4.read_text('utf8')
 def change(old,new):
    nonlocal s
    assert s.count(old)==1,old
    s=s.replace(old,new)
 change('void finish(int i,int j){','int source[N+9]={}, assigned[N+9]={};\n    void finish(int i,int j){')
 change('if(rec==1&&known(i,target))rec=-1;',"""if(rec==1&&known(i,target))rec=-1;
            if(j==7||j==13){source[i]=target;assigned[i]=rec==1;}""")
 change('res[2100+i]=u.exitgate;',"""res[2100+i]=u.exitgate;
            if(source[i]){
              int b=3450+(source[i]==47?5:0);
              res[b]++;res[b+1]+=assigned[i];res[b+2]+=u.exitgate==source[i];
              res[b+3]+=assigned[i]&&u.exitgate==source[i];res[b+4]+=u.ret;
            }""")
 change('reach(i,dest,walk(i,L[dest-39]));',"""if(cfg[25] && wc(i)&&dest==40&&known(i,41)&&random(i,90000001)<.5)dest=42;
            reach(i,dest,walk(i,L[dest-39]));""".replace('known(i,41)','(known(i,41)||(fail==41&&!half&&t>=disc+6.62/ex[26]))'))
 path=root/'tmp/q4check.cpp';path.write_bytes(s.encode())
 libname=root/'tmp'/('joint'+sha(path)[:12]+'.dll')
 if not libname.exists():subprocess.run(['g++','-std=c++17','-O3','-shared','-static','-o',str(libname.relative_to(root)),'tmp/q4check.cpp'],check=True)
 fn=ctypes.CDLL(str(libname)).sim4;fn.argtypes=engine.f.argtypes;engine.f=fn
def raw(g,k,opt,n,rand=0):
 pm=setup(g,k,**opt);pm[2][25]=rand
 x=np.array(list(pool4.map(partial(sim4,pm=pm),range(1,n+1))))
 check(x,g)
 return x
def measure(x,g):
 e=x[:,64:1399 if g=='A' else 1393];u=e[:,:1329];oc=x[:,3520:3571]
 return np.c_[e.max(1),(e>=180).sum(1),u.max(1),(u>=180).sum(1),u[:,1326:].max(1),oc[:,:48].max(1),oc[:,48:51],x[:,1739:1748].sum(1),x[:,1649:1651]]
def delta(x,y):
 d=x-y
 rec={}
 for i in range(4):
    key=metrics[i];rec[key]=np.median(x[:,i]);rec['d'+key]=np.median(d[:,i])
    rec['lo'+key],rec['hi'+key]=np.percentile(boot(d[:,i]),[2.5,97.5])
 rec.update(pass180=(x[:,0]<180).sum(),wc95=np.percentile(x[:,4],95)-np.percentile(y[:,4],95),changed=(d[:,0]!=0).sum())
 return rec
def wc():
 rows=[]
 for g in 'AC':
    for arm,opts in [('O',{}),('B',dict(b=8)),('L',dict(l=4))]+([('M',dict(m=3))] if g=='A' else []):
        for k in cases:
            if not k.endswith('_E3') or k.startswith('half'):continue
            x=raw(g,k,opts,2000,1);a=get(g,k,arm)[:,:12]
            u=x[:,3426:3429]
            assert set(np.unique(u))<={40,41,42}
            if k=='S1_E3':assert 2700<(u==40).sum()<3300 and not (u==41).any()
            rows.append(dict(group=g,arm=arm,case=k,E2=(u==40).sum(),E3=(u==41).sum(),E4=(u==42).sum(),**delta(measure(x,g),a)))
        print(g,arm,flush=True)
 save(pd.DataFrame(rows),'备用门复核',dest)
def b1():
 rows=[];risk=[]
 for g in 'AC':
    dd=[];samples=[]
    for k in cases:
        n=2000
        x=raw(g,k,dict(b=1),n);a=get(g,k,'O')[:,:12];u=measure(x,g)
        assert np.all(x[:,3450]==x[:,3501]) and np.all(x[:,3455]==x[:,3507])
        rec=dict(group=g,case=k,n=n,**delta(u,a))
        for j,tag in enumerate(['W','E']):
            for m,field in enumerate(['source','assigned','target','match','returned']):
                rec[tag+field]=x[:,3450+5*j+m].mean()
        rows.append(rec)
        ix=[0,1,*range(4,12)]
        dd.append(np.percentile(u[:,ix],95,0)-np.percentile(a[:,ix],95,0))
        samples.append([boot(u[:,j],.95)-boot(a[:,j],.95) for j in ix])
    dd=np.array(dd);dif=np.array(samples)-dd[:,:,None]
    lo=np.percentile(dif.min(0),5,1);hi=np.percentile(dif.max(0),95,1)
    for k,v in zip(cases,dd):
        for j,m in enumerate(ix):risk.append([g,k,metrics[m],v[j],v[j]+lo[j],v[j]+hi[j]])
    save(pd.DataFrame(rows),'定向短栏',dest)
    save(pd.DataFrame(risk,columns='group case metric d95 lower upper'.split()),'定向短栏风险',dest)
    print(g,'done',flush=True)
if __name__=='__main__':
 build();wc();b1()
