from 问题四筛选 import *
import 问题四 as main4
import 问题四敏感性 as sen
def compile_extra():
 # Keep the primary engine byte-for-byte reproducible. Diagnostics only.
 s=src4.read_text('utf8').replace('double lastOcc','double readings[2][2]={};double sampleAt=0;double lastOcc')
 s=s.replace('if(e.type==-1){','''if((posts&8)&&t>=sampleAt){
                while(t>=sampleAt){
                    for(int b=0;b<2;b++){
                        readings[b][0]=readings[b][1];
                        readings[b][1]=visible(45+b)-min({visible(36),visible(37),visible(38)});
                    }
                    sampleAt+=5;
                }
            }
            if(e.type==-1){''')
 # sample at multiples of five before the next event, not using future queues
 s=s.replace('readings[b][1]=visible(45+b)-min({visible(36),visible(37),visible(38)});','''auto lag=[&](int j){return max(0.,g[j].clock-sampleAt)+g[j].size()*g[j].h;};
                        readings[b][1]=lag(45+b)-min({lag(36),lag(37),lag(38)});''')
 s=s.replace('if(bad&&t>=news(a))rec=0;', '''if((posts&8)&&a<4&&t>=5){
            double diff=ca-cb-readings[a%2][0];
            if(abs(diff)>5)rec=last[a]=diff<0?0:1;
        }
        if(bad&&t>=news(a))rec=0;''')
 s=s.replace('if(z==5&&u.sideP>=0)rec=u.sideP;', 'if(z==5&&u.sideP>=0&&!(posts&16))rec=u.sideP;')
 s=s.replace('if(full&&i<N&&!u.passedP)', '''if((led&32)&&r==4&&i<N&&!u.passedP){
            int wrong=arrow(i,24);
            if(wrong>=0){
                int towardP=(j==145)^wrong;
                if(known(i,45))towardP=0;
                u.aim=towardP?45:0;u.sideP=towardP;
            }
        }
        if(full&&i<N&&!u.passedP)''')
 s=s.replace('auto &u=p[i];u.path=', 'auto &u=p[i];u.path=')
 s=s.replace('auto &u=p[i];u.entered=t;u.path=j;', '''auto &u=p[i];
        if((posts&32)&&i<N&&(j==27||j==144)&&random(u.group,80000000)<cfg[3]){
            dt+=walk(i,3);u.extra+=3;res[3443]++;
        }
        u.entered=t;u.path=j;''')
 cpp=root/'tmp/q4extra.cpp';cpp.write_bytes(s.encode())
 dll=root/'tmp'/('q4extra'+sha(cpp)[:12]+'.dll')
 if not dll.exists():subprocess.run(['g++','-std=c++17','-O3','-shared','-static','-o',str(dll.relative_to(root)),'tmp/q4extra.cpp'],check=True)
 fn=ctypes.CDLL(str(dll)).sim4;fn.argtypes=f.argtypes
 main4.f=fn
def more():
 compile_extra()
 # B detour and adaptive pilot have their own computation directory.
 import 问题四筛选 as fit
 fit.dest=dest/'诊断'
 (fit.dest/'逐场').mkdir(exist_ok=True,parents=True)
 for g in 'AC':
    for k in rep:
        for p in [0,.05,.10,.15,.20,.25]:
            sen.pair('绕行'+str(p),g,k,{},dict(b=8,p=p,m=32))
        sen.pair('同位灯与栏',g,k,dict(b=8),dict(l=32))
        for cfg in [dict(closed=1,three=1),dict(three=1)]:
            if cfg.get('closed'):continue
            for h,v in [('栏',dict(b=8)),('灯',dict(l=4))]:
                if k not in ['S1_H3','S2_H3','S1_H7','S2_H7']:sen.pair('停用H19'+h,g,k,cfg,cfg|v)
        if g=='A':
            for key,opt in [('动态',{}),('动态灯',dict(l=4)),('动态栏',dict(b=8))]:
                u=int(setup('A',k,**opt)[2][2])
                sen.pair(key,g,k,opt,opt|dict(m=u+8))
            sen.pair('灯优先',g,k,dict(l=4),dict(l=4,m=19))
            sen.pair('冲突',g,k,dict(l=4),dict(l=4,m=0))
        if k in ['half_S2_P2','S2_H3','S2_H7']:
            sen.pair('局部错向',g,k,dict(l=4),dict(l=4,flip=15))
    df=pd.DataFrame(sen.outrows,columns=pd.read_csv(dest/'附加配对.csv',nrows=0).columns)
    save(df,'机制补验',dest);print(g,len(df),flush=True)
def refine():
 for g in 'AC':
    for k in rep:
        for p0 in [.05,.10]:
            def val(p,n):
                return sen.pair(f'{p0}_{p:.5f}',g,k,dict(l=5,pat=3,p=p0),dict(l=5,p=p),n)
            ps=[v for v in [.05,.1,.15,.2,.25] if v>=p0]
            values={p:val(p,2000 if k in ['S0','S2_P2'] else 400) for p in ps}
            for step in range(2):
                todo=set()
                for a,b in zip(ps,ps[1:]):
                    x,y=values[a],values[b]
                    if x==y==(0,0,0):continue
                    if x[0]*y[0]<=0 or x[1]<=0<=x[2] or y[1]<=0<=y[2]:todo.update([a,b,(a+b)/2])
                for p in sorted(todo):values[p]=val(p,2000)
                ps=sorted(values)
        for p in [0,.05,.1,.15,.20,.25]:
            if k in ['S0','S2_P2']:sen.pair('LED'+str(p),g,k,{},dict(l=4,p=p),2000)
    df=pd.DataFrame(sen.outrows,columns=pd.read_csv(dest/'附加配对.csv',nrows=0).columns)
    save(df.drop_duplicates(['group','case','test'],keep='last'),'交叉补样',dest);print(g,len(df),flush=True)
if __name__=='__main__':
 refine()
 sen.outrows.clear()
 more()
