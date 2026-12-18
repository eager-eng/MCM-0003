from 问题三实验 import *
from 问题一图表 import plt
from matplotlib.font_manager import findfont
import matplotlib.ticker as mt
def draw():
    print(findfont('Times New Roman',fallback_to_default=False))
    navy,green,orange='#203E59','#11796E','#B95028'
    def export(f,name):
        for typ in ('pdf','png'):
            f.savefig(fg/(name+'.'+typ),dpi=195,bbox_inches='tight',pad_inches=.14)
        plt.close(f)
    f,(a,b)=plt.subplots(2,1,figsize=(8.1,6.5),height_ratios=[1.35,1],layout='constrained')
    h=pd.read_csv(o/'厅门.csv').iloc[:9];r=np.arange(9)
    time=np.arange(451);table={'seconds':time}
    for j,(label,ex,col,group) in enumerate([('Concert',baseline('S0')[0][:,:1329],navy,'A'),('Lecture',loadC('S0'),green,'C')]):
        data=np.array([np.searchsorted(v,time,side='left') for v in np.sort(ex,axis=1)])
        y1,y,y2=np.percentile(data,[5,50,95],axis=0)
        for tag,arr in zip(['P05','median','P95'],[y1,y,y2]):table[label+tag]=arr
        a.fill_between(time,y1,y2,color=col,alpha=.13,lw=0)
        a.plot(time,y,lw=2,color=col,label=label)
        a.scatter(180,y[180],s=26,color=col,zorder=4)
        a.annotate(f'{y[180]:,.0f}',(180,y[180]),xytext=(-10,9) if j else (10,-14),textcoords='offset points',color=col,ha='right' if j else 'left')
        b.bar(r+(j-.5)*.36,h[group],.35,color=col)
    save(pd.DataFrame(table),'累计曲线',o)
    a.set(xlim=(0,420),ylim=(0,1410),xticks=range(0,421,60),yticks=[0,300,600,900,1200,1329],xlabel='Time since announcement (s)',ylabel='Participants outside')
    a.axvline(180,color=orange,lw=1,ls='--')
    a.legend(loc='lower right',frameon=False)
    a.set_title('a    Cumulative departures   |   Median and 5th–95th percentiles',loc='left')
    b.set(xticks=r,xticklabels=names[6:15],ylabel='Mean participants',ylim=(0,280))
    b.set_title('b    Auditorium door use   |   Ground-floor participants only',loc='left')
    for ax in [a,b]:ax.grid(axis='y',color='#E0E8EB',lw=.65)
    export(f,'图1_离楼进度与厅门分流')
    q=pd.read_csv(o/'情景.csv').set_index('case')
    d=pd.read_csv(o/'分位.csv').query("metric=='dR'").set_index('case')
    f,axes=plt.subplots(1,2,figsize=(9,5.1),layout='constrained')
    r=np.arange(11)
    for j,ax in enumerate(axes):
        for m,col,mark,label in [(1,navy,'o','Known'),(2,orange,'s','Discovered')]:
            w=(d if j else q).loc[[f'S{m}_{door}' for door in doors]]
            x=w['median' if j else 'dT']
            ax.errorbar(x,r+(m-1.5)*.32,xerr=[x-w.lo,w.hi-x],fmt=mark,color=col,ms=4.7,elinewidth=1.3,capsize=2.4,label=label)
        ax.set(yticks=r,yticklabels=doors,ylim=(10.65,-.65),xlabel=['Paired difference (s)','Paired difference (people)'][j])
        for y in [4.5,8.5]:ax.axhline(y,color='#CAD7DF',lw=.8)
        ax.grid(axis='x',color='#E0E8EB',lw=.65)
        ax.set_title(['a    Last participant out','b    Still inside at 180 s'][j],loc='left')
        ax.legend(loc='upper right' if j else 'upper left',frameon=False,fontsize=9)
    f.suptitle('Lecture minus concert   |   Paired medians and 95% bootstrap intervals',fontsize=13,color=navy)
    export(f,'图2_单门受阻配对差')
if __name__=='__main__':draw()
