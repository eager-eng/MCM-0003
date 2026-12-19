import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'code'))
from 问题五选位 import *
def main():
 checks=[]
 def check(tag,value):
    assert value,tag
    checks.append(tag)
 old=pd.read_csv(dest/'正式配对.csv')
 check('Q4 413 series and 354 contrasts',len(idx)==236 and len(old)==354 and not old.duplicated(['group','case','arm','ref']).any())
 ii=pd.read_csv(dest/'逐场索引.csv')
 check('input sha',len(ii)==413 and not ii.duplicated(['group','case','arm']).any() and all(sha(dest/'逐场'/r.file)==r.sha256 for r in ii.itertuples()))
 prs=pd.read_csv(out5/'配对2000.csv')
 ss=prs.merge(old.query("group=='A'"),on=['arm','ref','case'])
 check('Q4 absolute and paired', len(ss)==236 and all(np.allclose(ss[j+'_x'],ss[j+'_y'],atol=1e-6) for j in ['T','R','Ra','dR','dT']))
 check('identical', (bt(np.zeros(400))==0).all())
 for q in [.5,.95]:
    v=np.random.default_rng(342).normal(size=400)
    s=bt(v,q)
    check('order '+str(q),all(abs(s[i]-np.quantile(np.repeat(v,weights(400)[:,i]),q))<1e-10 for i in range(0,2000,50)))
 rows=[]
 for b in 'OMBL':
    for k in ('S0','S2_H4','S2_P2','S2_Z1'):
        d=abs(batch(k,b,n=2000)[:,:33]-ref(k,b)).max()
        pm=opt(k,b)
        err=max(abs(one(i,pm)[3600:4935]-sim4(i,pm)[64:1399]).max() for i in [1,70,701,1999])
        rows.append([b,k,d,err])
        check(k+b,max(err,d)<1e-8)
 csv(pd.DataFrame(rows,columns=['arm','case','max33','maxperson']),'回放')
 rows=[];events=[]
 for arm,(b,pos) in lock().items():
    for k in cases:
        y=run(k,b,pos,2000,1)
        check(arm+k,len(y)==2000 and (y[:,0]>=y[:,2]).all() and (y[:,0]>=180).all() and (y[:,1]>=y[:,3]).all())
        for j,site in enumerate(pos):
            m=y[:,34+9*j:43+9*j]
            assert (m[:,7]>=m[:,6]).all() and (m[:,6]>0).all() and (m[:,0]>=m[:,1]).all()
            rows.append([arm,k,site,*m.mean(0),y[:,33].mean(),*y[:,[14,32,30,31,20,21]].mean(0)])
    for k in ['S0','S2_H6','S2_P2']:
        tr=one(1,opt(k,b,pos),np.zeros((80000,9)))
        check(arm+k+' persons',len(set(tr[tr[:,2]==2,0]))==1335+len(pos))
        for line in tr[(tr[:,2]==11)|(tr[:,0]>=1336)]:events.append([arm,k,*line])
    for j,site in enumerate(pos):
        u=batch('S0',b,pos,n=12,mode='mute',which=j)
        check(arm+site+' mute',(u[:,34+9*j]==0).all() and (u[:,41+9*j]>0).all())
 check('mirrored reach',np.array_equal(batch('S0','O',('UW',),n=30)[:,34],batch('S0','O',('UE',),n=30)[:,34]))
 csv(pd.DataFrame(rows,columns='arm case site contact heard yes err change repeat leave exit tasks busiest duty tail H4 H6 P23 ring'.split()),'岗位指标')
 csv(pd.DataFrame(events,columns='arm case pid time op a b c d e f'.split()),'代表场事件')
 for n in (1000,2000,3000,4000):
    f=pd.read_csv(out5/f'配对{n}.csv')
    g=pd.read_csv(out5/f'风险{n}.csv')
    check('pairs'+str(n),len(g)==10*len(f) and (f.n==n).all() and (f.pass180==0).all() and not g.duplicated(['case','arm','ref','metric']).any())
 print(len(checks),'passed')
 (out5/'核验.json').write_text(json.dumps(dict(count=len(checks),passed=checks),ensure_ascii=False,indent=2),'utf8')
if __name__=='__main__':main()
