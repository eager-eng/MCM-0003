from 问题二敏感性 import *
from 问题二核验 import interval
def check_more():
    rows=[]
    for c in [dict(hdet=.75),dict(hdet=1.25),dict(bt=ln2/20),dict(guide=0),dict(correct=1,error=0),dict(response=.75,bq=1,hear=1,correct=1,error=0)]:
        keys=['H3','H4','H5','H6','H7'] if 'hdet' in c else reps
        for k in ['S0']+[f'S{m}_{g}' for g in keys for m in [1,2]]:
            d=frame(many(c|cases[k],1000))
            if k=='S0':z=d
            if k.startswith('S1'):early=d
            u=d.Tall-z.Tall
            h=d.Tall-early.Tall if k.startswith('S2') else u*0
            rows.append([str(c),k,len(d),d.Tall.median(),d.R180.median(),d.pass180.sum(),*interval(u),*interval(h)])
    save(pd.DataFrame(rows,columns='参数 情景 n 全员 剩余 达标 基准差 左 右 半宽 晚知差 晚左 晚右 晚半宽'.split()),'追加配对',o)
if __name__=='__main__':check_more()
