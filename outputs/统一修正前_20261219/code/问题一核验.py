"""从基准逐场复跑核验尾段路径、分区延误与最后计时点。"""
from 问题一 import *
from 问题一无障碍 import tables
def audit():
    raw=np.load(out/'基准明细.npz')['x']
    stats=table(raw)
    def detail(idx):
        y,r=run(idx+1,detail=True)
        assert np.array_equal(y,raw[idx])
        v=r[r[:,2]==2][:N]
        assert np.allclose(v[:,6]+v[:,7]+v[:,8],y[offset:])
        lost=v[:,6]-v[:,4]-v[:,5]
        assert lost.min()>-1e-6
        last=int(y[1]-1)
        journey=r[(r[:,0]==last+1)&(r[:,2]==0)&(r[:,3]<G)]
        path='→'.join(gates[int(j)] for j in journey[:,3] if j<48 or 55<=j<59)
        data=np.c_[v[:,4],v[:,5],lost,v[:,7],v[:,8],y[offset:]]
        return [idx+1,last+1,seat.row[last],path,*data[last]],[[idx+1,z,*data[S[:,0]==j].mean(0)] for j,z in enumerate('OMB')]
    result=list(pool.map(detail,range(len(raw))))
    labels='准备 排内自由 排内受阻 离排后走行 离排后等待 离楼'.split()
    save(pd.DataFrame([v for v,_ in result],columns=['场次','末人编号','排段','路径']+labels),'末人分解',out)
    save(pd.DataFrame([v for _,rows in result for v in rows],columns=['场次','区']+labels),'分区延误',out)
    full=tables(raw)
    rows=[['全体现实用时',1329,'未知','未知','未知','无现场测量，设备与路径待核']]
    for k,n,name in [('Taud_cond',1329,'全体条件完成'),('Tfirst_cond',1,'全体首人'),('T50_cond',665,'全体50%'),('T90_cond',1197,'全体90%'),('T95_cond',1263,'全体95%'),('tail_cond',66,'全体末段'),('lastWC',3,'轮椅位三人完成')]:
        rows.append([name,n,*np.quantile(full[k],[.05,.5,.95]).round(3),'普通散场条件估计，电梯每批一人'])
    for k,n,name,how in [('Twalk',1326,'步行组完成','同场全体下界'),('first',1,'首人离楼','步行组'),('T50',663,'50%离楼','步行组'),('T90',1194,'90%离楼','步行组'),('T95',1260,'95%离楼','步行组'),('tail',66,'末段','逐场作差'),('O',527,'池座','最后一人'),('M',483,'夹层','仅实体席'),('B',316,'楼座','最后一人')]+[(f'{k}{i}',1,f'WC{i}'+('候梯点' if k=='WC' else '余量'),'乘梯条件情景') for i in [1,2,3] for k in ['WC','S']]:
        rows.append([name,n,*np.quantile(stats[k],[.05,.5,.95]).round(3),how])
    save(pd.DataFrame(rows,columns='指标 对应人数 P05秒 中位秒 P95秒 说明'.split()),'表1_用时与可靠性',out)
    manifest()
if __name__=='__main__':audit()
