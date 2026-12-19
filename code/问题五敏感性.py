from 问题五选位 import *
def main():
 rows=[]
 for name,(b,pos) in lock().items():
    for k in ['S0','half_S2_P2','S2_H6','S2_Z1','S2_H4','S2_P2']:
        x=run(k,b,pos,2000,1);o=ref(k,b)
        tests=[(m,0) for m in ['short','noise','error','nosplit']]+[(m,j) for m in ['absent','mute','late','handover'] for j in range(len(pos))]
        for mode,j in tests:
            def sim(n):
                if mode=='absent':
                    rem=pos[:j]+pos[j+1:]
                    return run(k,b,rem,n,1) if rem else o[:n]
                return run(k,b,pos,n,1,mode,j)
            y=sim(400)
            delta=np.median(y[:,:4]-x[:400,:4],axis=0)
            if k=='S0' or abs(delta[0])>2 or abs(delta[3])>2 or np.any(np.sign(np.median(x[:400,:4]-o[:400,:4],0))!=np.sign(np.median(y[:,:4]-o[:400,:4],0))):y=sim(2000)
            n=len(y);dy=y[:,:33]-x[:n,:33];do=y[:,:33]-o[:n,:33]
            rec=dict(arm=name,case=k,mode=mode,site=pos[j] if mode not in ['short','noise','error','nosplit'] else '-',n=n)
            for z in [0,1,2,3,4,10,11,14]:
                rec['vsPlan_'+met[z]]=np.median(dy[:,z])
                rec['vsBase_'+met[z]]=np.median(do[:,z])
                if z in (0,3):
                    rec['lo'+met[z]],rec['hi'+met[z]]=np.percentile(bt(do[:,z]),[2.5,97.5])
            rec['minT']=y[:,0].min()
            rows.append(rec)
        csv(rows,'执行偏差')
        print(name,k,len(rows),flush=True)
if __name__=='__main__':main()
