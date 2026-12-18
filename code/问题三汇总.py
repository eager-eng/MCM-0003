from 问题三实验 import *
def report():
    ix=np.random.default_rng(20261218).integers(0,2000,(1000,2000))
    def ci(y):
        return np.percentile(np.median(y[ix],axis=1),[2.5,97.5])
    summary=[];hstats=[];means=[];paired=[];sets={};detail=[]
    arc=AR[0];ridx=[0,1,2,5,6,7,10,11,12]
    routes=[];tau=[]
    for j,r in enumerate(ridx):
        x=arc[r,0];a=arc[r,5]+.37*(j==4)
        lengths=[]
        for z in ([] if r==6 else ([1,3] if r<6 else [9,11])):
            d=a+abs(x-arc[z,0])+1.78
            routes.append([names[j+6],names[r+23],names[z+23],names[44+[1,3,9,11].index(z)],d]);lengths.append(d)
        for f in range(3):
            for b in range(5):
                d=a+abs(x-38-(f-1)*2.99)+(2 if f==1 else 2.34)+1.45+np.hypot(5.17,(40.5+40.5*f-40.25*b)*.0798168)
                routes.append([names[6+j],names[r+23],names[f+36],names[39+b],d]);lengths.append(d)
        tau.append(min(lengths)/1.19)
    save(pd.DataFrame(routes,columns='H RC via exit metres'.split()),'厅门路径',pr)
    rates=(widths[6:15]-.30)*.9*1.30
    for k,cfg in cases.items():
        a,ag=baseline(k)
        af=pd.read_csv(old.o/'明细'/(k+'.csv'))
        assert np.array_equal(af.id,np.arange(1,2001)) and np.allclose(af.Taud,a[:,:1329].max(1),atol=1e-5,rtol=0)
        assert np.array_equal(af.R_aud,(a[:,:1329]>=180).sum(1))
        with np.load(o/'明细'/(k+'.npz')) as z:
            assert valid_classroom_cache(str(z['hash']))
            e,g,h,m,ext=[z[i] for i in ['exits','gate','h','meta','ext']]
        assert (e.shape==(2000,1329)) and (e>0).all() and ((e>=180).sum(1)==m[:,10:16].sum(1)).all()
        assert not m[:,20:35].any() and not m[:,64:68].any()
        if cfg and not cfg.get('half'):assert not ((ext==cfg['fail'])&(e>=cfg.get('at',0))).any()
        A=yr(a);C=yr(e);sets[k]=(A,C)
        dt,dr=(C-A).T
        low,high=ci(dt)
        if high-low>4 or abs(np.median(dt[:1900])-np.median(dt))>1:print('extend',k,low,high,flush=True)
        agg=dict(case=k,A=np.median(A[:,0]),C=np.median(C[:,0]),RA=np.median(A[:,1]),RC=np.median(C[:,1]),dT=np.median(dt),lo=low,hi=high,dR=np.median(dr),Tmin=min(C[:,0]),pass180=sum(C[:,0]<180),P5=np.percentile(C[:,0],5),P95=np.percentile(C[:,0],95),fast=(dt<0).mean(),drift=np.median(dt[:1900])-np.median(dt))
        summary.append(agg)
        y=np.sort(e,1)
        ht=h[:,:9];hu=h[:,10:19];hn=g[:,6:15];last=h[:,20:29];before=h[:,30:39]
        limit=np.ceil(np.maximum(0,180-ht-tau)*rates)
        over=(hn>limit)&(hn>0)
        assert (hu.sum(1)==1016).all() and (hn.sum(1)==1013).all()
        assert not ((C[:,0]<180)&over.any(1)).any()
        assert (g[:,36:39].sum(1)==m[:,52]).all()
        pp=((e<180)&(ext>=44)&(ext<=47)).sum(1)
        upper=270
        if cfg.get('fail',0)>=65:
            at=cfg.get('at',0)
            upper=135+int(np.ceil(.7488*(at+(180-at)*.5*cfg.get('half',0))))
        deficit=pp<1329-788-upper
        assert not ((C[:,0]<180)&deficit).any()
        zone=[e[:,s].max(1) for s in (slice(0,527),slice(527,1010),slice(1010,1326))]
        assert (S[:527,0]==0).all() and (S[527:1010,0]==1).all()
        df=pd.DataFrame(dict(id=af.id,A=A[:,0],C=C[:,0],RA=A[:,1],RC=C[:,1],dT=dt,dR=dr,Twalk=e[:,:1326].max(1),WC=e[:,1326:].max(1),T95=y[:,1262],tail=y[:,-1]-y[:,1262],O=zone[0],M=np.maximum(zone[1],e[:,1326:].max(1)),B=zone[2],E=m[:,52],P=m[:,53],Z=m[:,54],P180=pp,Pmin=1329-788-upper,Pshort=deficit,Hshort=over.any(1),late=m[:,10],row=m[:,11],moving=m[:,12],queue=m[:,13],reversed=m[:,35],diverted=m[:,36],discovered=m[:,37],waiting=m[:,68],detour=m[:,46],peakMain=g[:,448],peakW=g[:,449],peakE=g[:,450]))
        save(df,k,o/'明细')
        np.savez(o/'明细'/('容量_'+k+'.npz'),arrival=ht,last=last,count=hn,units=hu,before=before,limit=limit,tau=tau,over=over)
        means.append(dict(case=k,**df.drop(columns='id').mean().to_dict()))
        # Q2 counts include G1/G2 at H4/H6, displaced to H3/H7 if their door is closed.
        ah=ag[:,6:15].astype(int)
        ah[:,2 if cfg.get('fail')==9 else 3]-=1
        ah[:,6 if cfg.get('fail')==11 else 5]-=1
        assert (ah.sum(1)==1013).all() and ah.min()>=0
        for j in range(9):hstats.append([k,j+1,ah[:,j].mean(),hn[:,j].mean(),g[:,106+j].mean(),ht[:,j].mean(),limit[:,j].mean(),over[:,j].mean(),before[:,j].mean()])
        for col in df.columns[1:]:
            u=df[col].values.astype(float)
            detail.append([k,col,*np.percentile(u,[5,50,95]),u.mean(),(u<0).mean(),(u==0).mean(),(u>0).mean(),*(ci(u) if col in ('dR','C') else [low,high] if col=='dT' else [np.nan]*2)])
    for k,(a,c) in sets.items():
        if 'S2_' not in k:continue
        a1,c1=sets[k.replace('S2','S1')];a0,c0=sets['S0']
        for label,x in dict(L=c1-c0,I=c-c1,total=c-c0,dL=c1-c0-a1+a0,dI=c-c1-a+a1).items():
            for j in range(2):
                u=x[:,j]
                paired.append([k,label,'TR'[j],*np.percentile(u,[5,50,95]),u.mean(),(u<0).mean(),(u==0).mean(),(u>0).mean(),*ci(u)])
    for data,cols,name in [(summary,None,'情景'),(means,None,'均值'),(hstats,'case H A C wait first limit over before','厅门'),(detail,'case metric p5 median p95 mean neg tie pos lo hi','分位'),(paired,'case effect metric p5 median p95 mean neg tie pos lo hi','配对')]:
        save(pd.DataFrame(data,columns=cols.split() if cols else None),name,o)
    rank=[]
    for mode in [1,2]:
        for j in [0,1]:
            for kind,ls in [('ext',doors),('int',names[6:15])]:
                for stat in ('absolute','loss'):
                    val=np.array([sets[f'S{mode}_{d}'][1][:,j] for d in ls])
                    if stat=='loss':val-=sets['S0'][1][:,j]
                    u=np.array([np.median(v[ix],axis=1) for v in val]);win=u==u.max(0)
                    for d,f in zip(ls,(win/win.sum(0)).mean(1)):rank.append([mode,'TR'[j],kind,stat,d,f])
    save(pd.DataFrame(rank,columns='mode metric type stat gate frequency'.split()),'排序',o)
if __name__=='__main__':report()
