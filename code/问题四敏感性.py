from 问题四筛选 import *
import time
outrows=[]
def pair(tag,g,k,base,opt,n=400,expand=False):
 a=data(g,k,base,n);x=data(g,k,opt,n)
 dt=x[:,0]-a[:,0];dr=x[:,1]-a[:,1]
 if expand and n<2000 and ((np.median(dt[:200])*np.median(dt[200:])<0) or ((a[:,0]<180)!=(x[:,0]<180)).any()):
    return pair(tag,g,k,base,opt,2000)
 ix=np.random.default_rng(20261219).integers(n,size=(1000,n))
 lo,hi=np.percentile(np.median(dt[ix],axis=1),[2.5,97.5])
 outrows.append([tag,g,k,n,np.median(dt),lo,hi,np.mean(dt),np.median(dr),np.mean(dr),*(np.percentile(x[:,:12],95,0)-np.percentile(a[:,:12],95,0)),*(x[:,17:30]-a[:,17:30]).mean(0)])
 return np.median(dt),lo,hi
def flush():
 save(pd.DataFrame(outrows,columns=['test','group','case','n','dT','lo','hi','meanT','dR','meanR']+['q'+v for v in metrics[:12]]+metrics[17:30]),'附加配对',dest)
 print(len(outrows),outrows[-1][:5],flush=True)
def run():
 for g in 'AC':
    for k in rep:
        for p in [0,.05,.1,.15,.2,.25]:
            pair('LED'+str(p),g,k,{},dict(l=4,p=p),expand=True)
            pair('fine'+str(p),g,k,{},dict(l=5,p=p))
            for p0 in [.05,.1]:
                if p>=p0:pair('cross'+str(p0)+'_'+str(p),g,k,dict(l=5,pat=3,p=p0),dict(l=5,p=p),expand=True)
        pair('addL1',g,k,dict(l=4),dict(l=5),expand=True)
        pair('preset',g,k,dict(l=5),dict(l=5,pat=1))
    flush()
 for kw in [{},dict(zw=.78),dict(zw=1.1),dict(low=.5),dict(low=1.5)]:
    for k in small[:1]+['S1_Z1','S2_Z1','S1_Z2','S2_Z2']:
        pair('L4N'+str(kw),'A',k,dict(l=12,m=3,**kw),dict(l=28,m=3,**kw),expand=True)
 flush()
 for g in 'AC':
    for k in rep:
        for key,vs in dict(foot=[.1,.3],split=[.4,.6],edge=[.1,.2],vis=[.5,.95],follow=[.6,1],dim=[1,2],end=[0,60],flip=[15,20],common=[1],m=[0]).items():
            for v in vs:
                pair(key+str(v),g,k,{},(dict(b=8) if key in ['foot','split','edge'] else dict(l=4))|{key:v},expand=True)
    flush()
 for g in 'AC':
    for k in rep:
        for key,vs in dict(zw=[.78,1.1],wc=[30,120],platform=[.5],response=[.75,1.25],counter=[0,.4],verify=[0,5],relay=[1e-10],width=[-.16,.16],bq=[.75,1.],**(dict(know=[.1,.5]) if g=='A' else dict(legacy=[1]))).items():
            for v in vs:
                for opt in ['b','l']:
                    pair(opt+key+str(v),g,k,{key:v},{key:v,opt:8 if opt=='b' else 4},expand=True)
        flush()
if __name__=='__main__':run()
