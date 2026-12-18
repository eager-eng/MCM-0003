from 问题二 import *
from 问题一图表 import plt
from matplotlib.ticker import StrMethodFormatter
colors=['#183B56','#147A75','#C04F25']
def emit(f,name):
    for fmt in ('pdf','png'):f.savefig(fg/(name+'.'+fmt),dpi=165,bbox_inches='tight',pad_inches=.14)
    plt.close(f)
def plot():
    summary=pd.read_csv(o/'情景汇总.csv').set_index('case')
    d=pd.read_csv(o/'配对效应.csv').set_index(['case','effect'])
    f,(a,b)=plt.subplots(1,2,figsize=(10.6,3.85),gridspec_kw={'width_ratios':[1.65,1]},layout='constrained')
    a.set_title('a    People still inside',loc='left');b.set_title('b    Walking audience by exit',loc='left')
    t=np.arange(421);data={'seconds':t}
    for i,k in enumerate(['S0','S1_P2','S2_P2']):
        label=['S0   Open','S1   P2 known','S2   P2 discovered'][i]
        x=np.load(o/'明细'/(k+'.npz'))['exits']
        y=np.median([1335-np.searchsorted(np.sort(z),t,'left') for z in x],axis=0)
        data[k]=y
        a.plot(t,y,ls=['-','--',':'][i],color=colors[i],lw=2.0,label=label)
        v=summary.loc[k,['Ewalk','Pwalk','Zwalk']].to_numpy(float)
        bar=b.bar(np.arange(3)+.26*(i-1),v,width=.24,color=colors[i])
        b.bar_label(bar,fmt='%.0f',fontsize=8,padding=2)
    a.axvline(180,ls='--',color='#75889a',lw=1);a.text(187,1030,'180 s',color='#50677b')
    a.set(xlim=(0,420),xticks=np.arange(0,421,60),ylim=(0,1370),yticks=[0,300,600,900,1200,1335],xlabel='Seconds after announcement',ylabel='People (all 1,335)')
    a.legend(frameon=False,fontsize=9,loc='upper right')
    b.set(xticks=range(3),xticklabels=['Foyer (E)','Side (P)','Stage (Z)'],ylim=(0,930),ylabel='Mean count per run')
    for ax in (a,b):ax.grid(axis='y',color='#e1e8ee')
    save(pd.DataFrame(data),'图1数据',o)
    emit(f,'图1_疏散进度与分流')
    f,axs=plt.subplots(1,2,figsize=(9.7,4.6),sharey=True,layout='constrained')
    for a,m,eff,title in zip(axs,[1,2],['vsBase','late'],['a    Known closure  (S1 − S0)','b    Delayed information  (S2 − S1)']):
        a.set_title(title,loc='left',pad=10)
        a.axvline(0,color='#6e8294',lw=1)
        for y,k in enumerate(doors):
            z=d.loc[(f'S{m}_{k}',eff)]
            a.errorbar(z.Tall,y,xerr=[[z.Tall-z.TallLo],[z.TallHi-z.Tall]],fmt='o',color=colors[m],mfc='white' if y>8 else colors[m],ms=5,capsize=3)
        a.set(yticks=range(11),yticklabels=doors,ylim=(10.6,-.6),xlabel='Paired median change in all-person time (s)')
        a.grid(axis='x',color='#e1e8ee')
        for h in [4.5,8.5]:a.axhline(h,color='#c4d0d9',lw=.9)
    axs[0].set_xlim(-.8,12);axs[1].set_xlim(-.1,.92)
    emit(f,'图2_逐门配对效应')
if __name__=='__main__':plot()
