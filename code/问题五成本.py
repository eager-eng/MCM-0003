"""2026 constant USD. Scenario budgets, not bids."""
from pathlib import Path
import math,itertools
import pandas as pd
import numpy as np
root=Path(__file__).resolve().parents[1]
out=root/'outputs/问题五计算结果'; prep=root/'outputs/问题五准备'
tiers=['低','中','高']
def save(rows,n,d=out):
 pd.DataFrame(rows).to_csv(d/(n+'.csv'),index=False,encoding='utf-8-sig')
# equipment/training, delivery or installation, annual, A variable, C variable
def parts(i=1):
 def p(*a):return a[i]
 return dict(B=(p(300,500,800),p(50,100,200),p(30,60,120),p(5,10,26.25),0),
             D=(p(1500,3000,6000),p(1000,3000,6000),p(200,500,1000),p(1,2,5),p(1,2,5)),
             M=(p(100,300,600),0,p(50,150,300),0,0),
             P=(p(50,100,200),0,p(40,100,200),p(48,100,25.75*6*1.4),0))
def a(H=5,r=.03):return 1/H if not r else r/(1-(1+r)**-H)
def bill(key,i=1,N=20,C=0,H=5,r=.03,g=0,wage=None,repl=0,res=0):
 j={'O':'','M':'M','L':'MD','B':'B','fixed':'B','O1':'P','O2':'PP','OS':'PP','M1':'MP','M2':'MPP','MS':'MPP','D':'D'}[key]
 e,inst,F,v,z=np.sum([parts(i)[k] for k in j]+[(0,)*5],axis=0)
 if key=='fixed':v=0
 if wage is not None and 'P' in j:v=wage*j.count('P')
 I=e+inst
 cash=[I]
 eq=sum(sum(parts(i)[k][:2]) for k in j if k in 'BD')
 for t in range(1,H+1):
    cash.append(F+N*v*(1+g)**(t-1)+C*z+(eq if t==repl and t<H else 0)-(res*eq if t==H else 0))
 PV=sum(x/(1+r)**t for t,x in enumerate(cash));EAC=PV*a(H,r)
 assert abs(sum(EAC/(1+r)**t for t in range(1,H+1))-PV)<1e-7
 return dict(arm=key,tier=tiers[i],N=N,C=C,H=H,r=r,g=g,repl=repl,res=res,I=I,inst=inst,F=F,v=v,z=z,PV=PV,EAC=EAC,per=EAC/N if N and not C else np.nan)
def cross(x,slope):
 if not slope:return np.nan
 return x/slope
def main():
 save([dict(tier=tiers[i],part=k,purchase=t[0],install=t[1],annual=t[2],perA=t[3],perC=t[4],source='方案4.4 条件预算 USD2026') for i in range(3) for k,t in parts(i).items()],'分项预算',prep)
 tab=[bill(key,i,n) for i,n,key in itertools.product(range(3),[0,5,10,20,40,80],['O','B','fixed','M','D','L','O1','O2','OS','M1','M2','MS'])]
 save(tab,'成本账')
 double=[]
 for row in tab:
    if row['arm']=='B':
        item=row.copy();item['arm']='B1'
        for col in ['I','inst','F','v','PV','EAC','per']:item[col]*=2
        double.append(item)
 save(double,'定向短栏预算')
 rows=[]
 for i,pid,C,D,k in itertools.product(range(3),range(3),[0,60,120],['B','D'],[1,2]):
    for n in [0,5,10,20,40,80]:
        d=bill(D,i,n,C);p=bill('O'+str(k),pid,n)
        x=bill(D,i,0,C)['EAC']-bill('O'+str(k),pid,0)['EAC'];slope=p['v']-d['v']
        star=cross(x,slope);first=max(0,math.floor(star)+1)
        gap=d['EAC']-p['EAC']
        assert abs(gap-(x-n*slope))<1e-8 and x-first*slope<0 and (not first or x-(first-1)*slope>=0)
        rows.append(dict(facility=D,equip=tiers[i],labor=tiers[pid],k=k,N=n,C=C,gap=gap,star=star,first=first,before=x-(first-1)*slope if first else np.nan,after=x-first*slope,totalCap=d['I']-gap/a(),installCap=d['inst']-gap/a(),annualCap=d['F']-gap))
 save(rows,'临界场次及限价')
 rows=[]
 for H,r,g,w,h,b in itertools.product([3,5,10],[0,.03,.05],[0,.015,.03],[16,20,25.75,35],[3,4,6],[0,.25,.4]):
    for k in [1,2]:
        p=bill('O'+str(k),H=H,r=r,g=g,wage=w*h*(1+b))
        d=bill('D',H=H,r=r)
        rows.append(dict(H=H,r=r,g=g,w=w,h=h,b=b,k=k,person=p['EAC'],led=d['EAC'],gap=d['EAC']-p['EAC']))
 save(rows,'工资与折现')
 save([bill(k,H=H,r=r,repl=t,res=z) for k,H,r,t,z in itertools.product(['B','D'],[3,5,10],[0,.03,.05],[0,3,5],[0,.1])],'更新与残值')
 rows=[]
 for C in [0,60,120]:
    d=bill('D',C=C);m=bill('M')['EAC']; unit=d['EAC']/(20+C)
    assert abs(m+unit*(20+C)-bill('L',C=C)['EAC'])<1e-7
    rows.append(dict(N=20,C=C,total=m+d['EAC'],concert=unit+m/20,course=unit if C else np.nan))
 save(rows,'共用分摊')
 rows=[]
 for install,f,enable,setup in itertools.product([1000,3000,6000],[200,500,1000],[0,10,20],[5,10,26.25]):
    rows.append(dict(install=install,annual=f,enabled=enable,Bsetup=setup,D=(3000+install)*a()+f+enable*2,B=600*a()+60+setup*enable))
 save(rows,'布撤检修与停用')
 assert a(5,0)==.2 and np.isclose(bill('D',N=0)['EAC'],6000*a()+500)
 assert abs(bill('L')['EAC']-bill('M')['EAC']-bill('D')['EAC'])<1e-7
 assert math.isnan(cross(0,0)) and cross(-1,1)<0 and bill('OS')["EAC"]==bill('O2')['EAC']
 assert round(2000/a(),2)==9159.41 and round(1500/a(),2)==6869.56
 assert np.isclose(a()*sum(100/1.03**t for t in range(1,6)),100)
if __name__=='__main__':main()
