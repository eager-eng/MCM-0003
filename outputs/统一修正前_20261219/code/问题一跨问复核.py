"""同一批500场验证历史重放、楼梯改动及可跨问使用的几何输入。"""
from 问题一 import *
from 问题一无障碍 import extend
import io,zipfile

dest=root/'outputs/问题二准备/跨问复核'
archive=dest/'问题一_v1.3_原始快照.zip'

def geometry(b):
    q=gate(b)
    rows=[]
    for s in range(2):
        w=(W[f'R{s+1}']-base['rail'])/2
        j=17+s
        for lane,a in enumerate((j,j+38),1):
            r=q[0,a]
            assert np.isclose(1/r[8],(w-.3)*base['bq']*base['qs'])
            rows.append([gates[j-2],lane,gates[a],gates[a+2],gates[j+4],w,w-.3,3.36,1.4,
                         *q[0,[a,a+2,a+4],10],1/r[8],1/q[0,j-2,8],q[:,a,0].mean()])
    save(pd.DataFrame(rows,columns='共用入口 道 上跑 下跑 共用落点 单道净宽m 单道有效宽m 每跑投影m 平台长m 上跑容量 平台容量 下跑容量 单道每跑流率 共用D流率 场均人数'.split()),'楼梯通行带',dest)
    rows=[]
    # 图4和图6仅支持下列连接。新增走行带的几何量未知，不能按零距离通过。
    m=seat[seat.zone=='M']
    for src,n in zip(['4AA','4BB','4CC'],[16,18,20]):
        z=m[m.row==src]
        assert len(z)==n and (z.alt==0).all()
        for h in [4,6]:
            assert (z.gate==h).sum()==n//2
            rows.append([src+('西端' if h==4 else '东端'),n//2,f'H{h}','不新增','第6页中央座椅连续，排端沿侧过道可接相邻厅门。转向中央平台的横向连续净宽、台阶和隔栏未核实'])
    for a,h in [('A3','H4'),('A4','H6')]:
        rows.append([a,None,h,'不新增','第4、6页开口后沿同侧径向通道，直指H5将穿越中央座排，未证实另有独立横通道'])
    z=m[(m.gate==5)|(m.alt==5)]
    assert len(z)==17 and (q[:,10,0]==17).all() and (q[:,10,1]==20).all()
    for src,n in z.row.value_counts().sort_index().items():
        rows.append([src,n,'H5','保留','第6页DD或EE靠中央平台一端，沿本排至平台，按原席位表计'])
    rows.extend([['WC1/WC2',2,'H5','条件保留','图示平台至门约1.95/1.84米，门槛和回转待核，共用中央区'],
                 ['WC3',1,'H5','条件保留','无坐标，仅设接入时刻，接入前计入室内']])
    save(pd.DataFrame(rows,columns='来源 固定人数 既有去向 H5处理 依据与限制'.split()),'H5可达性复核',dest)
    files=[prep/f for f in ['步行席位.csv','环廊.csv','楼梯落点.csv','逐门宽度.csv','空间依据.csv','无障碍位置.csv']]
    files+=[dest/'楼梯通行带.csv',dest/'H5可达性复核.csv',src_path,*sorted(DATA.glob('*.csv'))]
    config=dict(version='Q1-v1.4_Q2-shared-1',seed=seed,runs=[1,500],archive_sha256=sha(archive),
                shared=dict(lanes=2,each_flight_m=3.36,landing_m=1.4,rail_m=.15,landing_variant=0,
                            H5_new_edges=[],H5_source_rows=sorted(z.row.unique()),H5_shared_with='F2'),
                scope='仅共用几何。电梯、行为、岗位、N/K/Z、回流和门状态另按各问定义。流率与存量随情景重算。',
                sha256={str(f.relative_to(root)):sha(f) for f in files})
    (dest/'共用几何版本.json').write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf8')

src_path=src
def check():
    assert sha(archive)=='8567f230ddc44daf373d8fbf9b22e26567ab51524d6ca1fdc25a31e11888792b'
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        raw=np.load(io.BytesIO(z.read('outputs/问题一计算结果/基准明细.npz')))['x']
        events=pd.read_csv(io.BytesIO(z.read('outputs/问题一计算结果/代表场事件.csv')))
        _,log=run(int(events.rep.iloc[0]),dict(lanes=1),True)
        trace=log[log[:,2]==0][:,[0,1,3,4,5,6,7,8]]
        trace[trace[:,2]>=G,2]-=G-55  # legacy entry IDs before the new lane slots
        np.testing.assert_allclose(events.iloc[:,:8].values,trace,rtol=1e-8,atol=1e-8)
        for f in ('步行席位','环廊','楼梯落点','逐门宽度','无障碍位置'):
            assert z.read(f'outputs/问题一准备/{f}.csv')==(prep/(f+'.csv')).read_bytes()
    a=batch(1,500,dict(lanes=1));b=batch(1,500)
    np.testing.assert_array_equal(raw,np.c_[a[:,:32+55*11],a[:,offset:]])
    np.testing.assert_array_equal(b,np.load(out/'基准明细.npz')['x'][:500])
    np.testing.assert_array_equal(a[:,9],b[:,9])
    geometry(b)
    def frame(x):
        m=table(x);v,_=extend(x)
        d=m[['Twalk','O','M','B','T95','tail','P']].copy()
        d['Taud_cond']=v.Taud_cond
        d['T95_cond']=v.T95_cond
        d['lastWC']=v.lastWC
        q=gate(x)
        for name,ids in dict(D=[15,16],Ra=[17,18,55,56],Rb=[19,20,57,58],
                             R=[17,18,19,20,55,56,57,58],J=[21,22],F=[36,37,38],RC=[27,31]).items():
            d[name+'_wait']=q[:,ids,3].sum(1)
            if name!='R':d[name+'_walk']=q[:,ids,0].sum(1)
        d['DRJ_wait']=d.D_wait+d.R_wait+d.J_wait
        return d,pd.DataFrame(dict(last_walk=m['last'],last_aud=v.lastID,top=m.top))
    x,px=frame(a);y,py=frame(b)
    pair=pd.concat([x.add_prefix('old_'),y.add_prefix('new_'),(y-x).add_prefix('delta_'),
                    px.add_prefix('old_'),py.add_prefix('new_')],axis=1)
    pair.insert(0,'id',np.arange(1,501))
    save(pair,'逐场配对',dest)
    rows=[]
    for k in x:
        d=y[k]-x[k]
        rows.append([k,x[k].mean(),y[k].mean(),x[k].median(),y[k].median(),y[k].median()-x[k].median(),
                     *np.quantile(d,[.05,.5,.95]),*ci(d,17),sum(d<0),sum(d==0),sum(d>0)])
    tab=pd.DataFrame(rows,columns='指标 旧均值 新均值 旧中位 新中位 两中位之差 差P05 配对中位差 差P95 左 右 半宽 减少 相同 增加'.split())
    save(tab,'双道配对汇总',dest)
    print(tab.round(3).to_string(index=False))
    print('last ID changes', (px!=py).sum(),px.top.value_counts(),py.top.value_counts())
    manifest()
if __name__=='__main__':check()
