from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import findfont
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
root=Path(__file__).resolve().parents[1]
o=root/'outputs/问题四计算结果';fig=root/'figures/问题四计算结果';fig.mkdir(exist_ok=True,parents=True)
font='Times New Roman'
print(findfont(font,fallback_to_default=False))
ink='#203E59';teal='#11796E';rust='#B95028';red='#A62C39';gray='#627887'
plt.rcParams.update({'font.family':font,'font.size':11,'pdf.fonttype':42,'axes.titleweight':'bold','axes.titlelocation':'left','axes.spines.top':False,'axes.spines.right':False,'text.color':ink,'axes.labelcolor':ink,'axes.edgecolor':'#9BAAB4','xtick.color':ink,'ytick.color':ink})
def export(f,n):
 for ext in ['png','pdf']:f.savefig(fig/(n+'.'+ext),dpi=215,bbox_inches='tight',pad_inches=.13)
 plt.close(f)
def grid(a):
 a.set_axisbelow(True);a.grid(axis='y',color='#e0e7eb',lw=.65)
t=pd.read_csv(o/'正式配对.csv');h=pd.read_csv(o/'厅门.csv')
s=pd.read_csv(o/'交叉补样.csv')
def layout():
 f,ax=plt.subplots(2,2,figsize=(10,6.2),height_ratios=[1,1.25],layout='constrained')
 for n,a in enumerate(ax[0]):
    a.set_title(['A   West divider  /  1.5 m','B   LED routes  /  both events'][n])
    a.axis('off');a.set(xlim=(12,64),ylim=(-12,6))
    a.plot([13,63],[0,0],lw=23,color='#e4ebee',solid_capstyle='butt')
    for x,k in [(14.97,'H3'),(19.85,'P2'),(28.77,'J1'),(30.3,'H4'),(38,'H5'),(45.63,'H6'),(47.23,'J2'),(56.15,'P3'),(61,'H7')]:
        a.scatter(x,0,s=16,color=ink,zorder=4)
        a.text(x,(-2.65 if k[0]=='J' else 2.35),k,ha='center',fontsize=10)
    if not n:
        a.plot([24.31,25.81],[0,0],color=rust,lw=4)
        a.annotate('24.31 m from west end',xy=(25.06,-.45),xytext=(24,-7),ha='center',color=rust,arrowprops={'arrowstyle':'->','color':rust})
        for y,x1,x2 in [(0.72,29,20),(-.72,20,29)]:
            a.annotate('',(x2,y),(x1,y),arrowprops={'arrowstyle':'->','color':rust})
        a.text(15,-10.7,'Unfolded ring corridor   /   schematic',color=gray)
    else:
        for x,y,z,k,b in [(30.3,35.01,31,1,1),(45.63,40.99,45,3,5)]:
            for u,v in [((x,0),(y,-4)),((y,-5.5),(z,-9.1))]:
                a.annotate('',v,u,arrowprops={'arrowstyle':'->','color':teal,'lw':2})
            a.text(y,-5.1,'F'+str(k),ha='center');a.text(z,-10.5,'E'+str(b),ha='center')
        a.text(15,-10.5,'Foyer',color=gray)
 for j,(a,g) in enumerate(zip(ax[1],'AC')):
    a.set_title(['C   Concert  /  S0','D   Lecture  /  S0'][j]);grid(a)
    for i,(key,c) in [(1,('O',ink))]:
        z=h[(h.group==g)&(h.arm==key)]
        x=z.gate+(i-1)*.265
        a.bar(x,z['count'],.6,color=c)
        a.scatter(x,z.cap,marker='_',s=145,color=red,linewidth=1.6,zorder=4)
    a.set(xticks=range(1,10),xticklabels=['H'+str(i) for i in range(1,10)],ylim=(0,275),ylabel='Participants per run')
    a.set_xlabel('Hall door')
 ax[1,0].legend(handles=[Patch(color=c,label=n) for c,n in [(ink,'Baseline mean')]]+[Line2D([],[],marker='_',ls='',color=red,label='180 s optimistic limit')],loc='upper left',bbox_to_anchor=(-.05,-.22),ncol=4,frameon=False)
 ax[1,1].text(.55,-.34,'Mean shifts below 0.04 per door.',transform=ax[1,1].transAxes,ha='center',fontsize=10)
 export(f,'01_Layout_and_load')
def effects():
 f,ax=plt.subplots(2,2,figsize=(10,6.2),layout='constrained')
 keys=['S0','S2_P2','half_S2_P2','T30_S2_P2','S2_Z1','S2_H4','S2_H6']
 labels=['All open','P2 closed','P2 half flow','P2 closed at 30 s','Z1 closed','H4 closed','H6 closed']
 for i,g in enumerate('AC'):
    for j,col in enumerate(['dT','dR']):
        a=ax[i,j];a.axvline(0,lw=.9,color=gray);a.grid(axis='x',color='#e0e7eb')
        a.set_title(('Concert' if not i else 'Lecture')+'   /   '+['Completion time','Inside at 180 s'][j])
        for z,(arm,ref,c,m) in enumerate([('B','O',rust,'s'),('L','O',teal,'o'),('L','M',ink,'D')][:3-i]):
            d=t[(t.group==g)&(t.arm==arm)&(t.ref==ref)].set_index('case').loc[keys]
            y=np.arange(len(keys))+.22*(z-1)
            a.hlines(y,d[['lo','loR'][j]],d[['hi','hiR'][j]],lw=2,color=c)
            a.scatter(d[col],y,s=19,marker=m,color=c,zorder=4)
        a.set(yticks=range(7),yticklabels=labels,xlabel=['Paired change (s)','Paired change (people)'][j]);a.invert_yaxis()
 ax[1,0].legend(handles=[Line2D([],[],color=c,marker=m,linestyle='',label=n) for c,m,n in [(rust,'s','Divider'),(teal,'o','LED package'),(ink,'D','LED vs. posts only (concert)')]],loc='upper left',bbox_to_anchor=(-.3,-.25),frameon=False,ncol=3)
 export(f,'02_Paired_effects')
def errors():
 f,ax=plt.subplots(2,2,figsize=(9.6,5.9),layout='constrained')
 for j,k in enumerate(['S0','S2_P2']):
    for i,pat in enumerate(['LED','0.1_']):
        a=ax[i,j];grid(a);a.axhline(0,lw=1,color=gray)
        a.set_title(['All open','P2 closed, late discovery'][j]+'   /   '+['LED package','Fine vs. simple'][i])
        for g,c,m in [('A',ink,'o'),('C',teal,'s')]:
            z=s[(s.group==g)&(s.case==k)&s.test.str.startswith(pat)].copy()
            z['p']=z.test.str[len(pat):].astype(float)*100;z=z.sort_values('p')
            col,lo,hi=['dR','lo','hi'] if i==0 else ['dT','lo','hi']
            a.plot(z.p,z[col],color=c,marker=m,label='Concert' if g=='A' else 'Lecture')
            if i:a.fill_between(z.p.to_numpy(),z.lo.to_numpy(),z.hi.to_numpy(),color=c,alpha=.14)
        a.set_xticks([10,15,20,25] if i else range(0,26,5))
        a.set(ylabel=['Change at 180 s (people)','Time difference (s)'][i],xlabel=['Conditional misreading (%)','Fine pattern error (%)  /  simple fixed at 10%'][i])
        if i==j==0:a.legend(loc='center left',frameon=False)
 export(f,'03_Reading_errors')
if __name__=='__main__':layout();effects();errors()
