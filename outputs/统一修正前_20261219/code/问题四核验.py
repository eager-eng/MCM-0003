from 问题四筛选 import *
from 问题四统计 import get,boot
from 问题一数据整理 import read
def geo4():
 line=read(14).query("名称=='环廊西至东'")
 d=np.r_[0,line['水平投影m'].cumsum()]
 xx,yy=[np.r_[line[col+'1'].iloc[0],line[col+'2']] for col in 'xy']
 arc=AR[0];rows=[]
 for z in [1,2,4,5]:
    for j in [z,12-z]:
        mid=arc[j,0]
        if z==4:mid=arc[j,1]+.75 if j==4 else arc[j,2]-.75
        start=mid-.75;end=mid+.75
        width=arc[j,3]
        assert start>=arc[j,1]-1e-6 and end<=arc[j,2]+1e-6
        rows.append([names[23+j],start,end,*np.interp([start,end],d,xx),*np.interp([start,end],d,yy),width,(width-.2)/2,(width-.2)/2-.35,1.17*((width-.2)/2-.35)])
 save(pd.DataFrame(rows,columns='RC start end x1 x2 y1 y2 width physical effective rate'.split()),'候选定位',pre)
 paths=pd.read_csv(root/'outputs/问题三准备/厅门路径.csv')
 rows=[]
 for h,via,e in [('H4','F1','E1'),('H6','F3','E5')]:
    length=paths[(paths.H==h)&(paths.via==via)&(paths.exit==e)].metres.item()
    rows.append(['L3',h+'-'+via+'-'+e,3,length,'路径参考，导线与灯带工程量待测','未获部署支持'])
 rows.extend([['B8','RC05',1,1.5,'1 段，底座数量及布撤工时待核','未获部署支持'],['M','G1-G4',0,0,'六岗保留，增员 0，培训时间待核','仅作演练比较'],['L4N','N-K-Z',None,None,'附加诊断，安装位置待核','不计入主配置']])
 save(pd.DataFrame(rows,columns=['配置','位置','提示点或栏段','参考长度m','计量限制','决策']),'问题五用量',dest)
 rows=[]
 for group in 'AC':
    for key in (['O','B','M','L'] if group=='A' else ['O','B','L']):
        x=get(group,'S0',key)
        rows.append([group,key,*x.mean(0)])
 save(pd.DataFrame(rows,columns=['group','arm']+metrics),'基准场均',dest)
 df=pd.read_csv(dest/'日常.csv');rows=[]
 for suffix in ['','_fix']:
    for arm in ['B8','L4_0']:
        x=df[arm+suffix];v=x-df['base'+suffix]
        rows.append([suffix or 'original',arm,x.median(),v.median(),*np.percentile(boot(v.to_numpy()),[2.5,97.5]),(v<0).mean()])
 save(pd.DataFrame(rows,columns='input arm T median lo hi better'.split()),'日常区间',dest)
def ledger():
 cfg=json.loads((pre/'锁定.json').read_text())
 for sub in ['','排距修正']:
    target=dest/sub
    patterns.update(enumerate(np.load(pre/sub/'图案.npy')))
    rows=[]
    for group in 'AC':
        for case in cases:
            for key,options in ({'O':{},'B':cfg['B8'],'L':cfg['L4_0']}|({'M':dict(m=3)} if group=='A' else {})).items():
                path=target/'逐场'/('1_'+stamp(group,case,options)+'.npy')
                x=np.load(path)
                assert x.shape==(2000,len(metrics))
                assert (x[:,17:20].sum(1)==1329).all() and (x[:,30:39].sum(1)==1013).all()
                assert not (x[:,0]<180).any()
                rows.append([group,case,key,len(x),path.name,sha(path)])
    save(pd.DataFrame(rows,columns='group case arm n file sha256'.split()),'逐场索引',target)
    (target/'字段.json').write_text(json.dumps(metrics),encoding='utf8')
if __name__=='__main__':geo4();ledger()
