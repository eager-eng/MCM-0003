from 问题四筛选 import *
import 问题四敏感性 as sen
import 问题四 as model
def save_extra(name):
 df=pd.DataFrame(sen.outrows,columns=pd.read_csv(dest/'附加配对.csv',nrows=0).columns)
 save(df,name,dest)
 sen.outrows.clear()
for g in 'AC':
 for k in rep:
    sen.pair('L1',g,k,dict(l=4),dict(l=5),2000)
    for v in [15,20]:
        if k in small+['S2_H4','S2_H6','half_S2_P2']:sen.pair('flip'+str(v),g,k,{},dict(l=4,flip=v),2000)
    if g=='A':
        sen.pair('oldstaff',g,k,{},dict(l=4,m=0),2000)
        if k in small[:1]+small[5:]:sen.pair('L4N',g,k,dict(l=12,m=3),dict(l=28,m=3),2000)
    if k=='S0':
        for l in [1,2]:
            sen.pair('dim'+str(l),g,k,{},dict(l=4,dim=l),2000)
            sen.pair('loss'+str(l),g,k,{},dict(l=4,end=60*(l-1)),2000)
save_extra('重点复核')
import 问题四筛选 as fit
fit.dest=dest/'排距修正'
model.S=S.copy();model.S[:527,6]=S[:527,5]
patterns.update(enumerate(np.load(pre/'排距修正/图案.npy')))
for g in 'AC':
 for k in small+['S2_H3','S2_H7']:
    sen.pair('L1',g,k,dict(l=4),dict(l=5),2000)
    for p in [.1,.25]:
        sen.pair('fine'+str(p),g,k,dict(l=5,pat=3),dict(l=5,p=p),2000)
save_extra('修正重点')
