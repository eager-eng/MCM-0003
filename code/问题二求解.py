from 问题二 import *
cases={'S0':{}}
for k in doors+names[6:15]:
    for m in [1,2]:cases[f'S{m}_{k}']=fault(k,m)
for k in reps:
    cases['SM_'+k]=fault(k,3)
    for m in [1,2]:
        for at in [30,60]:cases[f'T{at}_S{m}_{k}']=fault(k,m,at=at)
        cases[f'half_S{m}_{k}']=fault(k,m,half=1)
for k in ['S0']+['S2_'+k for k in reps]:cases['off_'+k]=cases[k]|{'guide':0}
assert len(cases)==66
def frame(x):
    e=x[:,64:1399];a=e[:,:1329];g=e[:,1329:]
    b=np.sort(a,axis=1)
    d=dict(id=np.arange(1,len(x)+1),Twalk=a[:,:1326].max(1),Taud=b[:,-1],T95=b[:,1262],tail=b[:,-1]-b[:,1262],
           Tall=e.max(1),Tstaff=g.max(1),Twm=np.maximum(a[:,:1326].max(1),g.max(1)),last=e.argmax(1)+1,
           R180=(e>=180).sum(1),R_aud=(a>=180).sum(1),R_staff=(g>=180).sum(1),R_wc=(a[:,1326:]>=180).sum(1),
           pass180=(e.max(1)<180).astype(int),staff_delay=e.max(1)-b[:,-1])
    assert np.all(d['R180']==x[:,10:16].sum(1))
    assert np.all(x[:,49:52].sum(1)==1326) and np.all(x[:,52:55].sum(1)==1329)
    for j,keys in [(10,'unready row moving queue duty unresolved'),(32,'heard correct error reversed diverted discovered unused switches'),(46,'detour ready_mean release_mean Ewalk Pwalk Zwalk Eaud Paud Zaud')]:
        for i,k in enumerate(keys.split()):d[k]=x[:,j+i]
    for i in range(6):
        for key,j in [('leave',20),('contact',26),('todo',40),('staffgate',55)]:d[key+str(i+1)]=x[:,j+i]
        d['G'+str(i+1)]=g[:,i]
    for i in range(3):
        d['WC'+str(i+1)]=a[:,1326+i];d['WCslack'+str(i+1)]=180-x[:,61+i]
    for i in range(3):d['EPZ'[i]]=x[:,1400+np.array([names.index(k) for k in doors if k[0]=='EPZ'[i]])].sum(1)
    assert (d['E']+d['P']+d['Z']==1335).all()
    for j,k in enumerate('contact heard correct wrong wait move pause'.split()):d['unique_'+k if j<4 else 'sum_'+k]=x[:,2030+j]
    d['stale']=x[:,2040]
    for i in range(6):
        for j,k in enumerate(['hear','accept','mistake']):d[k+str(i+1)]=x[:,2000+10*j+i]
    return pd.DataFrame(d)
def compute():
    (pr/'情景.json').write_text(json.dumps(dict(seed=20261217,base=default|extra,cases=cases,gates=names,hash=sha(cpp)),indent=2),encoding='utf8')
    (o/'明细').mkdir(exist_ok=True)
    for k,c in cases.items():
        path=o/'明细'/(k+'.npz')
        if path.exists() and str(np.load(path)['hash'])==sha(cpp)+sha(Path(__file__).with_name('问题二.py')):continue
        try:
            x=many(c,2000);df=frame(x)
            print(k,df.Tall.median(),df.R180.median(),flush=True)
            save(df,k,o/'明细')
            np.savez_compressed(path,hash=sha(cpp)+sha(Path(__file__).with_name('问题二.py')),exits=x[:,64:1399],gate=x[:,1400:2000].astype('f'))
        except Exception as e:print('FAIL',k,repr(e),flush=True)
if __name__=='__main__':compute()
