"""第6/7页逐排转录。执行本脚本重建仿真输入，不更改五问共用表。"""
from pathlib import Path
import numpy as np, pandas as pd, hashlib,json
from 共用空间读取 import DATA,load_space
root=DATA.parents[1]
prep=DATA.parent/'问题一准备'
out=DATA.parent/'问题一计算结果'
fig=root/'figures/问题一计算结果'
seed=20261216
def read(n):
    return pd.read_csv(next(DATA.glob(f'{n:02d}_*.csv')))
def save(df,name,folder=prep):
    df.to_csv(folder/(name+'.csv'),index=False,encoding='utf-8-sig',float_format='%.9g')
def seats():
    rng=np.random.default_rng(seed)
    chunks=[];people=[]; fit=read(4).to_numpy()
    def row(zone,label,n,a,b,ctrl,left,right,source):
        # 三点二次插值，按曲线弧长分席。a,b为连续椅段的两个外端，ctrl为中点
        k=int(zone=='B');t=np.linspace(0,1,81)[:,None]
        xy=(1-t)*(1-2*t)*a+4*t*(1-t)*ctrl+t*(2*t-1)*b
        xy=xy*fit[k,3]+fit[k,4:6]
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1)*fit[k,6])]
        length=d[-1]
        split=n if not right else (0 if not left else n//2+(n%2)*int(rng.integers(2)))
        chunks.append([zone,label,n,*xy[0],*xy[-1],length,left,right,split,source])
        for end,m,entry in [(0,split,left),(1,n-split,right)]:
            if not m:continue
            side,gate,alt,l1,l2,vis=entry
            for j in range(m):
                walk=(j+.5)*length/n
                pt=[np.interp(length-walk if end else walk,d,col) for col in xy.T]
                i=len(people)
                people.append([i+1,zone,label,end,j+1,*pt,walk,side,gate,alt,l1,l2,vis,
                               i if j else 0, i+2 if j+1<m else 0, i+1-j%2 if j%2 or j+1<m else 0])
    for r,(name,w,c,e,_) in enumerate(read(6).values):
        y=[1208,1159,1112,1067,1023,978,933,889,845,801,757,713,669,625,581,537,493,448,400][r]
        half=c*13.2
        def O(side):return(side,0,0,(1384-y)*.01957431,0,0)
        row('O',name+'C',c,(927+half,y+13),(927-half,y+13),(927,y),O(0),O(1),'表06，曲线近似')
        for side,n in enumerate([w,e]):
            if not n:continue
            x=1194 if not side else 660
            z=1-2*side
            row('O',name+'WE'[side],n,(x,y+25),(x+z*n*26,y+25+n*6),(x+z*n*13,y+25+n*2),O(side),None,'图示外端隔墙，内端接纵过道')
    # M：100段朝舞台端封闭。200西侧BB图上号重复，按连续图符计12。300为弧段。
    for side in (0,1):
        def flip(x):return 1854-x if side else x
        def M(h,dist,alt=0,extra=0,vis=1):
            return side,(10-h if side else h),((10-alt if side else alt) if alt else 0),dist,extra,vis
        for r,key in enumerate(['AA','BB','CC','DD','EE']):
            x=flip([1480,1529,1577,1624,1672][r]);s='WE'[side]+key
            l=1.1+(4-r)*.93
            row('M','1'+s,8,(x,1384),(x,1166),(x,1275),None,M(2,l,1,l+5.99,0),'图6 100段，H1/9仅作候选支路')
            n=([11,12,12,12,12],[11,12,12,12,13])[side][r]
            y=[798,787,774,765,753][r]
            row('M','2'+s,n,(x,1095),(x,y),(x+(1-2*side)*3,(1095+y)/2),M(2,l),M(3,l),'图6 200段，按图符逐排计')
            n=[16,18,20,21,23][r]
            a=(flip(1470+46*r),722-12*r);b=(flip(1200+22*r),392-42*r)
            mid=(flip(1370+r*39),532-27*r)
            row('M','3'+s,n,a,b,mid,M(3,l),M(4,l),'图6 300弧段，椅宽标注合计')
            if r>=3:
                y0=183 if r==3 else 136
                row('M','4'+s,[8,9][r-3],(flip(992-(r-3)*12),y0),(flip(1202+(r-3)*20),y0+49),
                    (flip(1095),y0+17),M(5,2.1-(r-3)*.8),M(4,l),'DD/EE平台两侧分别计')
    for r,n in enumerate([16,18,20]):
        x=1142+r*23;y=320-r*47
        row('M','4'+['AA','BB','CC'][r],n,(x,y+42),(1854-x,y+42),(927,y),(0,4,0,4.9-r,0,1),(1,6,0,4.9-r,0,1),'图6，不穿中央平台')
    for side in (0,1):
        def B(l,center=False):return(side,side+1,2-side if center else 0,l,l+.35 if center else 0,0)
        def xy(x,y):return (1592-x if side else x,y)
        for r,key in enumerate(['AAA','BBB']):
            s='WE'[side]+key;x=1406+r*37
            row('B','1'+s,21,xy(x,1275),xy(x,820),xy(x,1048),None,B(17.9-r*.8),'图7 100段')
            row('B','2'+s,19+2*r,xy(x,776),xy(1220+r*26,416-r*29),xy(1350+34*r,580-r*15),B(17.9-r*.8),B(1.95-r*.8),'图7 200段')
            row('B','3'+s,19+2*r,xy(1205+r*21,381-r*30),xy(820,225-r*36),xy(1026,270-r*35),B(1.95-r*.8),B(11.9-r*.8,True),'图7 300段')
        # 最外圈每两柱间三席，独立接外围
        sets=[[(1482,y) for y in (893,996,1100,1204)],[(1457,693),(1415,575),(1361,482),(1301,401)],[(1181,281),(1089,224),(996,191),(899,167)]]
        for b,pts in enumerate(sets):
            for j,(x,y) in enumerate(pts):
                length=[[19.5,22,24.5,27],[14,11,8,5],[1.6,4.1,6.6,9.1]][b][j]
                dx,dy=[(0,32),(16,28),(28,14)][b]
                row('B',f'{b+1}{"WE"[side]}CCC{j}',3,xy(x-dx,y-dy),xy(x+dx,y+dy),xy(x,y),B(length),B(length),'图7 柱间三席，向后接外廊')
    df=pd.DataFrame(people,columns='id zone row end rank x y d wing gate alt l1 l2 visible prev next pair'.split())
    assert df.groupby('zone').size().to_dict()==dict(O=527,M=483,B=316)
    save(pd.DataFrame(chunks,columns='区 排段 人数 起x 起y 终x 终y 弧长m 起端 终端 起端人数 依据'.split()),'排段')
    save(df,'步行席位')
    save(read(8),'无障碍位置')
    return df

def geometry():
    a,b=load_space()
    assert all(k in a and k in b for k in ['J1','J2'])
    widths=read(11).set_index('ID');stations=read(18).set_index('ID')
    obj=[]
    for name,r in widths.iterrows():
        c=name[0]
        if c not in 'AHDFEPXYR':continue
        w=r['投影宽估计m']; net=(w-.15)/2 if c=='R' else w
        boundary=.09 if c in 'AXY' else .15
        eff=net-2*boundary
        obj.append([name,w,net,boundary,eff,eff*(1.01 if c in 'ARXY' else 1.30)*.9,r['证据']])
    df=pd.DataFrame(obj,columns='ID 原宽 净宽 单边扣减 有效宽 流率 依据'.split())
    assert (df.有效宽>0).all()
    save(df,'逐门宽度')
    arc=read(14);arc=arc[arc.iloc[:,0]=='环廊西至东']
    def proj(pt):
        t=0;res=[]
        for r in arc.values:
            a=np.array(r[3:5],float);v=np.array(r[5:7],float)-a
            f=np.clip((pt-a)@v/(v@v),0,1)
            res.append((np.linalg.norm(pt-a-v*f)*.0798168,t+f*r[7]))
            t+=r[7]
        return min(res)
    anchors=[proj(widths.loc['C'+str(i),['中点x','中点y']].values.astype(float))[1] for i in range(1,6)]
    loc=stations['自西北端累计投影m'].to_dict()
    jl=[(299,503),(324,515),(333,519),(555,519),(564,515),(589,503)]
    j=[proj(np.array(x)) for x in jl]
    save(pd.DataFrame([(*xy,*v) for xy,v in zip(jl,j)],columns=['x','y','接入m','里程m']),'楼梯落点')
    seq='H1 H2 H3 P2 J1 H4 F2 H6 J2 P3 H7 H8 H9'.split()
    rc=[]
    for k in [-1,0,1]:
        loc.update(J1=j[1+k][1],J2=j[4-k][1])
        pos=np.array([loc[n] for n in seq]);edges=np.r_[0,(pos[1:]+pos[:-1])/2,76]
        w=np.interp(pos,anchors,[2.63,2.44,2.55,2.44,2.63])
        for i,name in enumerate(seq):
            rc.append([k,i,name,pos[i],edges[i],edges[i+1],w[i],w[i]*(edges[i+1]-edges[i]),j[1+k if i==4 else 4-k][0] if i in (4,8) else stations.loc[name,'垂直或端点偏距m']])
    save(pd.DataFrame(rc,columns='落点 i 站点 里程 起 止 宽 面积 接入'.split()),'环廊')
    save(pd.DataFrame([
        ('O-A','按纵过道就近分段', '每翼1.2×(5+6+5)；横通路只计行程','图4,6，端部及中段横向约4.4m'),
        ('A-H','夹层径向过道','各翼2.4/5.1/5.1/5.1 m×1.2，中央4×1.2','图4，H1/9为候选；可见范围限同一段'),
        ('B-D','外围过道','每翼39.455×1.1','表15，柱间局部按窄带近似'),
        ('D-R-J','楼梯','双道，每道每跑3.36×单道净宽，平台每道1.4×单道净宽，D/J各共享一次','图4,5，平台行程1.4m，第二跑等长假设'),
        ('F-E','门厅','16.0×5.4扣候梯区4㎡','图4 x345–545 y559–627，未计边角'),
        ('ADA','西侧候梯点','约(334,607)，按横纵折线；基准预留4㎡','图4，假设H5、F2连续可通，电梯末段未知'),
        ('E-X','主平台','18.92×2.0扣6根约0.8m见方柱','图4，台阶水平投影6.07m'),
        ('P-Y','两翼柱廊','每翼15.48×1.76','表11、15，窄梯投影2.90/2.89'),
        ],columns='路径 区域 面积或路径 证据及近似'.split()),'空间依据')
if __name__=='__main__':
    for d in (prep,out,fig): d.mkdir(parents=True,exist_ok=True)
    assert hashlib.sha256(next((root/'题目').glob('*.pdf')).read_bytes()).hexdigest()==json.loads((DATA/'核验摘要.json').read_text('utf-8-sig'))['sha256']
    print(seats().groupby('zone').size())
    geometry()

