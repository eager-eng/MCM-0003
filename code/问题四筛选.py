from 问题四 import *
import itertools
def design():
    # Estimate capacity by first arrivals on independent training runs.
    limits=[]
    for g in 'AC':
        x=batch4(g,'S0',200001,100,True)
        limits.append((180-np.median(x[:,2050:2059],axis=0)-tau)*(widths[6:15]-.30)*.9*1.30)
    result={}
    for pat in range(4):
        plan=np.zeros(1010)
        for wing in [0,1]:
            oi=np.where((S[:,0]==0)&(S[:,2]==wing))[0]
            mi=np.where((S[:,0]==1)&(S[:,2]==wing))[0]
            plan[mi]=S[mi,3]+5
            alt=mi[S[mi,4]>0]
            plan[alt]=S[alt,4]+5
            levels,ix=np.unique(S[oi,5],return_inverse=True)
            best=None
            for a,b in itertools.combinations(range(1,len(levels)+1),2):
                if pat==3 and b!=len(levels):continue
                z=(ix>=a).astype(int)+(ix>=b)
                ns=np.bincount(z,minlength=3)
                fixed=np.bincount(plan[mi].astype(int),minlength=15)[6:15]
                # A1/6 may use either outer H. Estimate split by free travel.
                vals=[]
                for u in ([0,1] if pat in [0,3] else [pat-1]):
                    cap=limits[u][::-1] if wing else limits[u]
                    M=fixed[::-1].copy() if wing else fixed.copy()
                    share=1/(1+np.exp(-.0693*(5.7+(tau[-2]-tau[-1] if wing else tau[1]-tau[0])*1.19)))
                    M=M.astype(float);M[:4]+=[share*ns[0],(1-share)*ns[0],ns[1],ns[2]]
                    vals.append(max((M[:4]/cap[:4]).max(),(ns/[140,135,135]).max()))
                key=max(vals),np.abs(S[oi,5]-np.array([1.55,13.55,20.55])[z]).sum()
                if best is None or key<best[0]:best=key,z
            plan[oi]=5-best[1] if wing else best[1]
        result[pat]=plan
    np.save(pre/'图案.npy',np.stack(list(result.values())))
    save(seat.iloc[:1010][['id','row','wing']].assign(**{f'pat{k}':v for k,v in result.items()}),'排段指令',pre)
def init():
 if not (pre/'图案.npy').exists():design()
 patterns.update(enumerate(np.load(pre/'图案.npy')))
init()
B={f'B{i}':dict(b=i) for i in [1,2,3,4,5,6,7,8,16,24]}
L={f'L{i}_{j}':dict(l=i,pat=j) for i in range(1,16) for j in range(1+int(i%2 and not(np.array_equal(patterns[0],patterns[1]) and np.array_equal(patterns[0],patterns[2]))))}
allcfg={'base':{}}|B|L
def ks(doors):return ['S0']+[f'S{m}_{k}' for k in doors.split() for m in [1,2]]+['half_S2_P2']
screen=ks('E3 P1 P2 P3 P4 Z1 H3 H4 H6 H7')
rep=ks('E3 P2 Z1 H3 H4 H6 H7')
def stamp(g,k,opt):
 pm=setup(g,k,**opt)
 return hashlib.sha256((sha(src4)+sha(Path(__file__))+sha(Path(root/'code/问题四.py'))+g+k).encode()+b''.join(z.tobytes() for z in pm)).hexdigest()
def data(g,k,opt,n=2000,start=1):
 sig=stamp(g,k,opt)
 path=dest/'逐场'/(str(start)+'_'+sig+'.npy')
 a=np.load(path) if path.exists() else np.empty((0,len(metrics)))
 if len(a)<n:
    x=batch4(g,k,start+len(a),n-len(a),**opt)
    a=np.vstack([a,x])
    np.save(path,a)
 return a[:n]
def rank(keys,sc,start,n,num):
 scores=[];ref={(g,k):data(g,k,{},n,start) for g in 'AC' for k in sc}
 for name in keys:
    rows=[]
    for (g,k),a in ref.items():
        try:x=data(g,k,allcfg[name],n,start)
        except RuntimeError as e:
            print('reject',name,g,k,e,flush=True);rows=[];break
        dt,dr=np.median(x[:,:2]-a[:,:2],0)
        risk=(np.percentile(x[:,[0,1,*range(4,12)]],95,0)>np.percentile(a[:,[0,1,*range(4,12)]],95,0)).any()
        rows.append([risk,dt/np.median(a[:,0]),dr/(1335 if g=='A' else 1329),k=='S0'])
    if not rows:continue
    z=np.array(rows);v=z[z[:,3]>0]
    scores.append([name,z[:,0].sum(),max(0,z[:,1].max()),max(0,z[:,2].max()),v[:,1].max(),v[:,2].max(),int(allcfg[name].get('l',allcfg[name].get('b',0))).bit_count()])
    print(start,scores[-1],flush=True)
 d=pd.DataFrame(scores,columns='name risk worstT worstR S0T S0R count'.split())
 save(d,'筛选'+str(start)+keys[0][0],pre)
 out=[]
 for j in range(min(num,len(d))):
    q=d
    for col in d.columns[1:]:
        q=q[q[col]<=q[col].min()+.005]
    key=q.name.iloc[0];out.append(key);d=d[d.name!=key]
 return out
def train():
 top=[rank(list(c),screen,200001,100,2) for c in [B,L]]
 winners=[rank(t,list(cases),200101,300,1)[0] for t in top]
 (pre/'锁定.json').write_text(json.dumps({k:allcfg[k] for k in winners},indent=2))
 print(winners,flush=True)
def formal():
 w=json.loads((pre/'锁定.json').read_text())
 for key,opt in ({'base':{}}|w).items():
    for g in 'AC':
        for k in cases:
            data(g,k,opt)
        print(key,g,'done',flush=True)
 for opt in w.values():
    m=int(setup('A','S0',**opt)[2][2])
    if m:
        for k in cases:data('A',k,dict(m=m))
 print('main done',flush=True)
if __name__=='__main__':
 if 'train' in sys.argv:train()
 formal()
