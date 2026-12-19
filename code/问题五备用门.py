from 问题五选位 import *
import 问题五 as core
def main():
 s=src5.read_text('utf8')
 token='reach(i,dest,walk(i,L[dest-39]));'
 assert s.count(token)==1
 s=s.replace(token,'if(wc(i)&&dest==40&&(known(i,41)||(fail==41&&!half&&t>=disc+6.62/ex[26]))&&random(i,90000001)<.5)dest=42;\n            '+token)
 path=root/'tmp/q5check.cpp';path.write_bytes(s.encode())
 libname=root/'tmp'/('joint5'+sha(path)[:12]+'.dll')
 if not libname.exists():subprocess.run(['g++','-std=c++17','-O3','-static','-shared','-o',str(libname.relative_to(root)),'tmp/q5check.cpp'],check=True)
 fn=ctypes.CDLL(str(libname)).sim5;fn.argtypes=core.fn.argtypes
 original=core.fn
 rows=[]
 for name,(b,pos) in lock().items():
    for k in cases:
        if not k.endswith('_E3') or k.startswith('half'):continue
        x=run(k,b,pos,2000,1)
        core.fn=fn
        try:y=batch(k,b,pos,n=2000)
        finally:core.fn=original
        r=dict(arm=name,case=k,n=len(x))
        for j in range(4):
            r['d'+met[j]]=np.median(y[:,j]-x[:,j])
        for j in ri:r['p95_'+met[j]]=np.percentile(y[:,j],95)-np.percentile(x[:,j],95)
        rows.append(r)
    print(name,flush=True)
 csv(rows,'增员备用门复核')
if __name__=='__main__':main()