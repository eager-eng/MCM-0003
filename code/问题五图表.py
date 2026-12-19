from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import findfont
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
root=Path(__file__).resolve().parents[1]
o=root/'outputs/问题五计算结果';fig=root/'figures/问题五计算结果';fig.mkdir(exist_ok=True,parents=True)
font='Times New Roman'
print(findfont(font,fallback_to_default=False))
ink='#203E59';teal='#11796E';rust='#B95028';red='#A62C39';gray='#627887'
plt.rcParams.update({'font.family':font,'font.size':11,'pdf.fonttype':42,'axes.titleweight':'bold','axes.titlelocation':'left','axes.spines.top':False,'axes.spines.right':False,'text.color':ink,'axes.labelcolor':ink,'axes.edgecolor':'#9BAAB4','xtick.color':ink,'ytick.color':ink})
def export(f,n):
 for ext in ['png','pdf']:f.savefig(fig/(n+'.'+ext),dpi=215,bbox_inches='tight',pad_inches=.13)
 plt.close(f)

from 问题五成本 import a,bill
def table(s):return pd.read_csv(o/(s+'.csv'))
def cost():
 f,(l,r)=plt.subplots(1,2,figsize=(11.7,4.3));f.subplots_adjust(wspace=.29)
 n=np.arange(41)
 def line(k,i=1):return np.array([bill(k,i,t)['EAC'] for t in n])/1000
 l.fill_between(n,line('L',0),line('L',2),color=teal,alpha=.105,label='LED package, low to high')
 for k,c,style,t in [('B',rust,'-','B8'),('L',teal,'-','M + LED'),('M1',red,'--','M + 1'),('M2',red,'-','M + 2'),('M',ink,':','M')]:
    l.plot(n,line(k),style,color=c,lw=2,label=t)
 for j,pos in [(1,(16.7,3.19)),(2,(1.1,2.75))]:
    x=((6000-100*j)*a()+500-100*j)/(100*j-2);y=(bill('M')['EAC']+6000*a()+500+2*x)/1000
    l.scatter(x,y,s=40,edgecolors='white',color=ink,zorder=6)
    l.annotate(f'{x:.2f}',(x,y),pos,arrowprops=dict(arrowstyle='-',color=ink))
 l.set(xlim=(0,40),ylim=(0,9),ylabel='Annual cost (thousand USD)',xlabel='Concerts requiring coverage per year')
 l.legend(ncol=2,loc='upper left',frameon=False,fontsize=9.5,columnspacing=1)
 l.set_title('A    Annual budget by concert count',pad=12)
 x=np.linspace(0,3200,401)
 for j,ls in [(1,'--'),(2,'-')]:
    cap=(bill('O'+str(j))['EAC']-40-x)/a()/1000
    r.plot(x,cap,ls,lw=2.1,color=red,label=f'Cost equal to M + {j}')
    r.fill_between(x,0,np.maximum(cap,0),color=teal,alpha=.075)
 r.scatter(500,6,s=60,edgecolors='white',color=teal,zorder=5)
 r.annotate('Mid budget: USD 6,000',xy=(500,6),xytext=(805,8.0),arrowprops=dict(arrowstyle='-',color=ink))
 r.set(xlim=(0,3200),ylim=(0,21),xlabel='LED maintenance (USD per year)',ylabel='Upfront LED package (thousand USD)')
 r.legend(loc='upper right',frameon=False,fontsize=10);r.set_title('B    LED price ceilings at 20 concerts',pad=12)
 for ax in (l,r):ax.set_axisbelow(True);ax.grid(axis='y',alpha=.22)
 f.text(.5,-.07,'Cost only. Five years at 3% real discount, no classroom use. Below a line in B, the LED package costs less.',ha='center',color=gray)
 export(f,'01_Cost')
def effects():
 p=table('配对2000');q=table('配对4000')
 ids=['B','M','L','O1','O2','OS','M1','M2','MS']
 lab=['B8','M','M + LED','O + F','O + F / PW','O + UW / UE','M + F','M + F / PW','M + UW / UE']
 z=p.query("ref=='O' and case=='S0'").set_index('arm').loc[ids]
 cols=[rust,ink,teal]+[red]*6
 f,axs=plt.subplots(1,3,figsize=(12,4.7),gridspec_kw={'width_ratios':[1.1,1.17,1]})
 f.subplots_adjust(wspace=.16,left=.115,right=.98,top=.84,bottom=.16)
 y=np.arange(len(ids))
 for i,ax in enumerate(axs):
    ax.set_axisbelow(True);ax.grid(axis='x',alpha=.24);ax.set_ylim(8.65,-.65)
    ax.set_yticks(y,lab if not i else ['']*len(y));ax.tick_params(axis='y',length=0)
    for v in [2.5,5.5]:ax.axhline(v,color='#D6E0E6',lw=.8)
    if i<2:
        key=['T','Ra'][i];v=-z['d'+key];w=-z['lo'+key]
        ax.barh(y,v,height=.47,color=cols)
        ax.hlines(y,-z['hi'+key],w,lw=2,color=ink)
        for j,d in enumerate(v):ax.text(w.iloc[j]+[1.5,5][i],j,('0' if d==0 else f'{d:.1f}' if not i else f'{d:g}'),va='center',fontsize=10)
        ax.set_xlim(0,[84,290][i]);ax.set_xlabel(['Seconds saved','Fewer audience members inside'][i])
    else:
        counts=[d.query("ref=='O'").groupby('arm').harm.sum().loc[ids].values for d in [p,q]]
        ax.hlines(y,*counts,color=gray,lw=1.4)
        for c,fc,ec,m,s in zip(counts,['white',ink],[gray,ink],['o','D'],[65,17]):ax.scatter(c,y,facecolor=fc,edgecolor=ec,marker=m,s=s,zorder=3)
        ax.set(xlim=(-2,63),xticks=[0,15,30,45,59],xlabel='Conditions with adverse change')
    ax.set_title(['A    Clearance time','B    At 180 seconds','C    P95 risk flags'][i],pad=21)
    ax.text(0,1.015,['S0, paired median','S0, paired median','All 59 conditions'][i],color=gray,transform=ax.transAxes,fontsize=10)
 f.text(.115,-.01,'All changes relative to O. A and B use 2,000 pairs with 95% intervals. In C, open circles show 2,000 pairs and diamonds show 4,000.',color=gray,fontsize=10)
 export(f,'02_Effects')
if __name__=='__main__':cost();effects()
