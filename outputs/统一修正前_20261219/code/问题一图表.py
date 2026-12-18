"""Plot from saved outputs only. Subsecond event integrals, not frame counts."""
from 问题一数据整理 import prep,fig,out,read,save,np,pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import StrMethodFormatter,PercentFormatter
plt.rcParams.update({'font.family':'Times New Roman','font.size':10,'axes.labelsize':11,
    'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'axes.edgecolor':'#a1afba',
    'text.color':'#183348','axes.labelcolor':'#183348','xtick.color':'#4b6475','ytick.color':'#4b6475',
    'xtick.major.size':3,'ytick.major.size':3,'axes.axisbelow':True,'axes.titleweight':'bold'})
palette=dict(total='#183B56',O='#27669B',M='#147A75',B='#B87324',A='#27669B',H='#147A75',F='#71569B',D='#315A87',E='#C04F25',P='#C04F25',RC='#637784')
def emit(f,name):
    for fmt in ('pdf','png'):f.savefig(fig/(name+'.'+fmt),dpi=185,bbox_inches='tight',pad_inches=.13)
    plt.close(f)
def load(f):return pd.read_csv(out/(f+'.csv'))
def plot1():
    x=np.load(out/'基准明细.npz')['x'][:,-1326:]
    z=pd.read_csv(prep/'步行席位.csv').zone.to_numpy()
    m=load('全体条件逐场')
    assert np.array_equal(m.id,np.arange(1,len(x)+1))
    people=np.c_[x,m[['exitWC1','exitWC2','exitWC3']].to_numpy()]
    assert np.allclose(people.max(axis=1),m.Taud_cond)
    right=int(np.ceil(people.max()/60)*60);t=np.arange(right+1)
    data={'t':t}
    for key in ('total','aud','O','M','B'):
        v=people if key=='aud' else x if key=='total' else x[:,z==key]
        arr=np.array([np.searchsorted(np.sort(a),t,'right') for a in v])
        if key not in ('total','aud'):arr=arr/len(v[0])*100
        for q,r in zip(('p05','median','p95'),np.quantile(arr,[.05,.50,.95],axis=0)):data[key+'_'+q]=r
    save(pd.DataFrame(data),'图1进度',out)
    f,(a,b)=plt.subplots(1,2,figsize=(10.2,3.7))
    f.subplots_adjust(wspace=.26)
    for ax,label in zip((a,b),('a    All 1,329 patrons  ·  assumed lift service','b    Walking audience by seating area')):
        ax.set_title(label,loc='left',pad=12,fontsize=12)
        ax.set(xlim=(0,right),xticks=np.arange(0,right+1,60),xlabel='Seconds after concert ends')
        ax.grid(axis='y',color='#e2e8ec')
    a.fill_between(t,data['aud_p05'],data['aud_p95'],color='#a8c9de',label='5th–95th percentiles',step='post')
    a.step(t,data['aud_median'],where='post',lw=2,color=palette['total'],label='Pointwise median')
    a.set(ylim=(0,1390),yticks=[0,300,600,900,1200,1329],ylabel='People outside')
    a.yaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))
    for pos,variable,label in [(.61,'T95_cond','95% out'),(.42,'Taud_cond','Last patron')]:
        xx=m[variable].median()
        a.axvline(xx,lw=.9,color='#678398',ls='--')
        a.annotate(f'{label}\n{xx:.0f} s',(xx,1390*pos),xytext=(-8,-7),textcoords='offset points',
                   fontsize=9.5,ha='right',va='center',color=palette['total'],bbox=dict(fc='white',ec='none',pad=1))
    a.legend(frameon=False,loc='upper left',fontsize=9.5)
    for key,label,ls in [('M','Mezzanine  ·  483','-'),('B','Balcony  ·  316','--'),('O','Orchestra  ·  527','-.')]:
        b.plot(t,data[key+'_median'],lw=2,color=palette[key],label=label,ls=ls)
    b.set(ylim=(0,104),ylabel='Share outside')
    b.yaxis.set_major_formatter(PercentFormatter(100))
    b.legend(loc='lower right',frameon=False,fontsize=9.5)
    emit(f,'图1_正常散场进度')
def integral(start,end,T):
    # exact area in each second via piecewise-linear antiderivative
    def ramp(a):
        p=np.asarray(a);q=p.astype(int)
        return np.cumsum(np.bincount(q,minlength=T))[:T]-np.bincount(q,weights=p-q,minlength=T)[:T]
    return ramp(start)-ramp(end)
def plot2():
    ev=load('代表场事件')
    rep=ev.rep[0];T=int(np.ceil(ev.t.max()/30)*30)
    rc=pd.read_csv(prep/'环廊.csv').query('落点==0')
    t=np.arange(T);data={'t':t};density=[]
    for r in rc.itertuples():
        k=23+r.i
        area=integral(ev.loc[ev.dest==k,'t'],ev.loc[ev.src==k,'t'],T)/r.面积
        assert area.min()>=-1.e-6 and area.max()<=3.0001
        density.append(area);data[f'RC{r.i+1:02}_density']=area
    for name,r in ev.groupby('name'):
        q=integral(r.arrive,r.t,T)
        assert abs(sum(q)-sum(r.wait))<.002
        data[name]=q
    save(pd.DataFrame(data),'图2逐秒积分',out)
    f,(a,b)=plt.subplots(2,1,figsize=(10,6),sharex=True,gridspec_kw=dict(height_ratios=[1.6,1]))
    f.subplots_adjust(hspace=.34,right=.84,left=.09,bottom=.10,top=.93)
    a.set_title(f'a    Corridor density  ·  run {rep}',loc='left',fontsize=12,pad=9)
    cmap=LinearSegmentedColormap.from_list('depth',['#f4f8fa','#c9e6eb','#81c4ca','#388694','#1c506d','#102743'])
    z=a.pcolormesh(np.arange(T+1),np.r_[rc.起,76],np.array(density),cmap=cmap,vmin=0,vmax=3,rasterized=False)
    a.set(ylim=(0,76),yticks=[0,10,20,30,38,46,56,66,76],ylabel='Distance from west end (m)')
    a.tick_params(axis='x',labelbottom=False)
    cb=f.colorbar(z,cax=f.add_axes([.931,.58,.013,.28]),ticks=[0,1,2,3])
    cb.set_label('People / m²')
    labels=[(0,'H1'),(5.95,'H2 / P1'),(14.97,'H3'),(19.85,'P2'),(29.5,'J1 / H4'),(38,'F1–3 / H5'),(46.4,'J2 / H6'),(56.15,'P3'),(61.03,'H7'),(70.06,'H8 / P4'),(76,'H9')]
    for pos,label in labels:a.text(T+3,pos,label,va='center',fontsize=9)
    b.set_title('b    People waiting at selected locations',loc='left',fontsize=12,pad=9)
    for key,names,ls in [('D',['D1','D2'],'-'),('RC',['RC05','RC09'],'--'),('F',['F1','F2','F3'],'-'),('H',['H4','H6'],':')]:
        b.plot(t+.5,sum(data[n] for n in names),lw=1.7,color=palette[key],label=' + '.join(names),ls=ls)
    b.set(xlim=(0,T),xticks=np.arange(0,T+1,30),ylim=(0,None),ylabel='People in queue',xlabel='Seconds after concert ends')
    b.grid(axis='y',color='#e2e8ec')
    b.legend(loc='center left',bbox_to_anchor=(1,.5),frameon=False,fontsize=9.5)
    emit(f,'图2_环廊密度与队列')
if __name__=='__main__':plot1();plot2()
