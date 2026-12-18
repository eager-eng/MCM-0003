from 问题二求解 import *
changes=dict(response=[.75,1.25],trim=[1],ranked=[1],wcready=[2],bv=[.9],vr=[.45,.75],hr=[.75,1.5],up=[2,10],
 bq=[.75,1],rho=[2,4],width=[-.16,.16],platform=[.5],landing=[-1,1],closed=[1],low=[.5,1.5],zw=[.78,1.10],
 zrate=[.5],upward=[.6,1],hear=[0,.6,1],correct=[.5],error=[0,.1,.15],know=[.05,.5],update=[2,10],
 confirm=[0,10],fixedtime=[90,120,150],handover=[0,10],miss=list(range(6)),sight2=[0,2],verify=[0,5],relay=[2,10,1e-6],msg=[0,30,1e6],
 bt=[ln2/20,ln2/5],bs=[0],sight=[1],wc=[30,120],wv=[.6,1],counter=[0,.4],reserve=[0,1])
variants={f'{k}={v:.6g}':{k:v} for k,vs in changes.items() for v in vs}
variants.update(perfect=dict(correct=1,error=0),joint=dict(response=.75,bq=1,hear=1,correct=1,error=0))
def test():
    rows=[];fail=[]
    (pr/'敏感性参数.json').write_text(json.dumps(variants,indent=2),encoding='utf8')
    for num,(label,c) in enumerate(variants.items()):
        try:
            for k in ['S0']+[f'S{m}_{g}' for g in reps for m in [1,2]]:
                x=many(c|cases[k],400)
                a=frame(x)
                if k=='S0':ref=a
                if k.startswith('S1'):early=a
                dt=a.Tall-ref.Tall
                delay=a.Tall-early.Tall if k.startswith('S2') else dt*0
                rows.append([label,k,len(a),a.Taud.median(),a.Tall.median(),a.R180.median(),a.pass180.sum(),a.Twm.min(),a.Pwalk.mean(),a.Zwalk.mean(),dt.median(),*ci(dt,1),delay.median(),*ci(delay,2)])
            if num%5==0:print(num,label,flush=True)
        except Exception as err:fail.append([label,k,str(err)]);print('FAIL',fail[-1],flush=True)
        if num%10==0 or num==len(variants)-1:
            save(pd.DataFrame(rows,columns='参数 情景 n 观众 全员 剩余 达标 最小WM P Z 相对本组基准 左 右 半宽 晚知差 晚左 晚右 晚半宽'.split()),'敏感性',o)
            save(pd.DataFrame(fail,columns=['参数','情景','异常']),'敏感性异常',o)
if __name__=='__main__':test()
