// Native inner loop called by 问题一.py. Times in seconds; no fixed time step.
#include <algorithm>
#include <array>
#include <cmath>
#include <queue>
#include <vector>
#include <cstdint>
#include <memory>
using namespace std;
constexpr int N=1326, G=61, Z=96;
struct Person {
    int group=0,zone=0,slot=-1,target=-1,prev=-1,next=-1,path=-1,exitgate=-1;
    double ready=0,solo=0,released=0,move=0,wait=0,exit=-1,entered=0,arr=0,m=1;
    int choose[6]={-1,-1,-1,-1,-1,-1};
    bool consider=false,passedP=false;
};
struct Gate {
    vector<int> fifo;
    int head=0,peak=0,count=0,walk=0;
    double clock=0,h=0,wt=0,busy=0,block=0,mark=0,first=-1,last=-1;
    bool blocked=false,tick=false;
    int size() const{return int(fifo.size())-head;}
};
struct Pool{
    double occ=0,cap=0,peak=0;
    vector<int> blocked;
};
struct Ev{
    double t;int type,k,seq;
    bool operator<(const Ev &e)const{
        if(t!=e.t)return t>e.t;
        if(type!=e.type)return type>e.type;
        return seq>e.seq;
    }
};
struct Choice{double t;int id,gate;};
struct Model{
    int intent[N+4]={};
    int arrow(int i,int node,int desired,int old,int n,int *ids){
        if(i>=N||!intent[i])return old;
        int g=p[i].group,k=98000000+node*150000;
        if(random(g,k)>=.8||random(g,k+1)>=.85)return old;
        if(random(g,k+2)>=.1)return desired;
        for(int a=0;a<n;a++)if(ids[a]!=desired)return ids[a];
        return old;
    }
    Person p[N+3]; Gate g[Z]; Pool pool[Z];
    const double *S,*param,*arc,*width;
    double *res,*log;
    int lines=0,seq=0,err=0,done=0,unknown=0,exited=0,inside=N+3,split=0,paired=0,considered=0;
    double t=0,v,vs,sl,scale,bq,density,access[13],pos[13],lo[13],hi[13],areas[13],slope;
    bool dual=false;
    uint64_t seed;
    priority_queue<Ev> heap;
    vector<Choice> history[42];
    double random(int i,int key){
        uint64_t x=seed+0x9e3779b97f4a7c15ULL*(1+uint64_t(i)*64+key);
        x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
        x=(x^(x>>27))*0x94d049bb133111ebULL;
        return ((x^(x>>31))>>11)*0x1.0p-53;
    }
    void schedule(double at,int type,int id){heap.push({at,type,id,seq++});}
    double walk(int i,double length){return length*scale/(i<N?v:param[16]);}
    void trace(int i,int op,double a,double b,double c,double d,double e,double f){
        if(!log)return;
        if(lines>=80000){err=90;return;}
        double *q=log+9*lines++;
        q[0]=i+1;q[1]=t;q[2]=op;q[3]=a;q[4]=b;q[5]=c;q[6]=d;q[7]=e;q[8]=f;
    }
    void init(){
        dual=param[35]==2;
        v=1.19*param[0];vs=param[1]*param[0];bq=param[2];density=param[3];scale=param[4];
        slope=hypot(1.,param[5]);sl=3.36*slope*scale/vs;
        for(int j=0;j<13;j++){
            auto a=arc+6*j;
            pos[j]=a[0];lo[j]=a[1];hi[j]=a[2];access[j]=a[5];
            double w=param[22]>0?param[22]:a[3];
            areas[j]=(hi[j]-lo[j])*w;
            pool[23+j].cap=floor(areas[j]*density);
            if(j==5||j==7)g[23+j].h=1/((w-.4-2*param[20])*bq*1.3);
        }
        for(int j=0;j<G;j++){
            if(width[j]>0){
                double raw=width[j]+param[19];
                double b=(j<6||j>=48?.09:.15)+param[20];
                if(j>=17&&j<=20) raw=(raw-param[21])/2;
                double w=raw-2*b;
                if(w<=0){err=1;return;}
                double q=(j<6||(j>=17&&j<=20)||j>=48)?param[6]:1.3;
                g[j].h=1/(w*bq*q*(j<6?param[23]:1));
            }
            if(j==param[24]||(param[24]==-2&&j>=36&&j<=38))g[j].h/=param[33];
        }
        for(int j=0;j<6;j++)pool[j].cap=floor(1.2*(j==1||j==4?6:5)*density);
        for(int j=6;j<15;j++)pool[j].cap=floor(1.2*(j==6||j==14?2.4:j==10?4.:5.1)*density);
        for(int j=0;j<2;j++){
            double w=(width[17+j]+param[19]-param[21])/2;
            pool[15+j].cap=floor(39.455*1.1*density);
            pool[17+j].cap=floor(1.4*w*density);
            pool[19+j].cap=floor((3.36+1.4)*w*density);
            pool[21+j].cap=floor(3.36*w*density);
            if(dual){
                // 59/60 store second lower flights. Each wing shares one J.
                for(int shift:{0,38}){
                    int a=17+j+shift;
                    g[a].h=g[17+j].h; g[a+2].h=g[19+j].h;
                    pool[a].cap=pool[a+4].cap=floor(3.36*w*density);
                    pool[a+2].cap=floor(1.4*w*density);
                }
            }
            pool[49+j].cap=floor(15.48*1.76*density*param[25]);
            pool[52+j].cap=floor((2.9-.01*j)*(width[49+j]+param[19])*density);
        }
        pool[39].cap=floor((86.4-4)*density);
        pool[48].cap=floor((18.92*2-6*.64)*density*param[25]);
        pool[51].cap=floor(6.07*width[48]*density);
        pool[54].cap=param[26]?0:floor(4*density); // overflow scenario keeps WC in foyer
        for(int i=0;i<N+3;i++){
            auto &u=p[i];u.group=i;
            if(i<N){
                auto s=S+11*i;
                u.zone=s[0];u.prev=int(s[8])-1;u.next=int(s[9])-1;
                int leader=int(s[10])-1;
                if(leader>=0&&random(leader,1)<param[7]){u.group=leader;paired++;}
            }else {u.zone=3;u.m=param[17];}
            double z=random(u.group,2);
            u.ready=((z<.25?5+sqrt(z*1600):85-sqrt((1-z)*4800))+5*random(i,3))*param[8];
            if(i==int(param[27]))u.ready=300;
            u.solo=i<N?S[i*11+1]*scale/param[9]:0;
            u.consider=random(u.group,4)<param[11];
            if(i==N+2)u.ready=param[18]; // unknown indoor upstream until conditional access
            if(u.prev<0)schedule(u.ready+u.solo,3,i);
        }
    }
    double visible(int j){return g[j].size()*g[j].h;}
    int choose(int i,int stage,int node,int n,int *ids,double *cost){
        auto &u=p[i];int &remember=p[u.group].choose[stage];
        double s[6]={},total=0,high=-1e30,den=0;
        auto &past=history[node];
        for(auto k=past.rbegin();k!=past.rend()&&k->t>=t-param[15];++k){
            if(k->t>=t||k->id==u.group)continue;
            for(int j=0;j<n;j++)if(k->gate==ids[j]){s[j]++;total++;}
        }
        int idx=-1;
        for(int j=0;j<n;j++){
            if(ids[j]==remember)idx=j;
            s[j]=-param[12]*cost[j]+(stage==3&&j==0?param[13]:0)+param[14]*(total?s[j]/total:0);
            high=max(high,s[j]);
        }
        for(int j=0;j<n;j++)den+=s[j]=exp(s[j]-high);
        if(!(den>=1)){err=11;return ids[0];}
        double draw=random(i,8+stage),cum=0;
        if(idx<0&&remember>=0)split++;
        for(int j=0;j<n;j++){
            cum+=s[j]/den;
            if(idx<0&&(draw<cum||j==n-1))idx=j;
            trace(i,1,stage,node,ids[j],cost[j],s[j]/den,draw);
        }
        if(abs(cum-1)>1e-10)err=12;
        if(param[29])idx=0;
        int ans=ids[idx];
        if(remember<0)remember=ans;
        past.push_back({t,u.group,ans});return ans;
    }
    int hc(int h){static int map[]={0,1,2,5,6,7,10,11,12};return map[h-6];}
    double remain(int h){
        int k=hc(h);
        return access[k]+max(0.,abs(pos[k]-38)-2.99)+2.34+6.62;
    }
    double adist(int i,int a){
        double y=S[i*11+5] /* pool row coordinate l1 */;int k=min(a,5-a);
        return abs(y-(k==0?1.55:k==1?13.55:20.55))*hypot(1.,1./12)+(k==2?0:4.4);
    }
    int fromA(int i,int a,bool decide,double &len){
        int k=min(a,5-a),side=a>=3;
        int id[2]={k==0?6:k==1?8:9,7};
        if(side)for(int &x:id)x=20-x;
        double l[2]={k==0?5.8:k==1?5.45:5.3,11.5};
        int n=k==0?2:1;
        if(k==0&&param[28]){id[0]=id[1];l[0]=l[1];n=1;}
        double est[2];
        for(int j=0;j<n;j++)est[j]=walk(i,l[j]+remain(id[j]))+(decide&&j==0?visible(id[j]):0);
        if(!decide){len=*min_element(est,est+n);return -1;}
        int ans=choose(i,1,8+a,n,id,est);len=l[ans==id[0]?0:1];return ans;
    }
    void start(int i){
        auto &u=p[i];int target=10;
        if(i<N){
            auto s=S+11*i;int side=s[2];
            if(u.zone==0){
                int ids[3];double est[3];
                // All same-wing ramps known, only nearest queue visible.
                int near=0;
                for(int k=1;k<3;k++)if(adist(i,k)<adist(i,near))near=k;
                for(int j=0;j<3;j++){
                    int a=ids[j]=j+3*side;double post;
                    fromA(i,a,false,post);
                    est[j]=walk(i,adist(i,a))+param[10]/param[23]+post+((param[34]>0||(param[34]==0&&min(a,5-a)==near))?visible(a):0);
                }
                target=choose(i,0,side,3,ids,est);
            }else{
                int ids[2]={int(s[3])+(u.zone==1?5:14),int(s[4])+(u.zone==1?5:14)};
                int n=s[4]?2:1;
                if(u.zone==1&&param[28])n=1;
                double cost[2];
                for(int j=0;j<n;j++){
                    int id=ids[j],k=(id==15?4:8);
                    double left=u.zone==1?remain(id):access[k]+abs(pos[k]-38)-2.99+2.34+6.62+1.4;
                    cost[j]=walk(i,s[5+j]+left)+(u.zone==1?0:2*sl)+(!j||s[7]?visible(id):0);
                }
                target=choose(i,u.zone,14+ids[0],n,ids,cost);
            }
        }
        if(i>=N&&i<N+2){u.solo=walk(i,i==N?1.95:1.84);schedule(t+u.solo,2,i);return;}
        enqueue(i,G+target,target);
    }
    void enqueue(int i,int j,int dest){
        auto &u=p[i];u.arr=t;u.target=dest;u.path=j;
        auto &q=g[j];q.fifo.push_back(i);
        if(q.size()>1||t<q.clock)q.peak=max(q.peak,q.size());
        if(q.size()==1){q.mark=t;wake(j);}
    }
    void wake(int j){
        auto &q=g[j];
        if(!q.tick&&q.size()&&!q.blocked){
            schedule(max(t,q.clock),0,j);q.tick=true;
        }
    }
    void reach(int i,int j,double dt){
        auto &u=p[i];u.entered=t;u.path=j;
        if(u.exit<0)u.move+=dt;
        schedule(t+dt,1,i);
    }
    void nextLeg(int i,int j){
        auto &u=p[i];int k=u.slot;
        if(j>=G){
            u.released=t;
            if(u.next>=0){
                auto &x=p[u.next];schedule(max(t+param[30],x.ready+x.solo),3,u.next);
            }
            double dt=0;
            if(k<6)dt=walk(i,adist(i,k))+param[10]/param[23];
            else if(i<N){auto s=S+11*i;dt=walk(i,s[k==(u.zone==1?5:14)+s[3]?5:6]);}
            reach(i,k,dt);
        }else if(j<6)reach(i,k,walk(i,uLink[i]));
        else if(j<15||j==21||j==22|| (j>=23&&j<36)){
            int r=k-23;
            double x=(j<23?pos[r]:r<6?lo[r]:r>6?hi[r]:j==28?lo[r]:hi[r]);
            double offset=(j<23?access[r]:0);
            if(j==10)offset+=.37;
            if(param[36]==2&&(j==9||j==11)&&i<N){
                intent[i]=j==9?-1:1;
                int key=98000000+15*150000;
                if(random(u.group,key)<.8&&random(u.group,key+1)<.85&&random(u.group,key+2)<.1)intent[i]=0;
            }
            if(r==6){
                int ids[]={36,37,38};double cost[3],L[3];
                for(int b=0;b<3;b++){
                    L[b]=abs(x-38-(b-1)*2.99)+(b==1?2.:2.34)+offset;
                    cost[b]=walk(i,L[b]+6.62)+visible(ids[b]);
                }
                int dest=i<N?choose(i,4,36,3,ids,cost):37;
                dest=arrow(i,20,intent[i]<0?36:38,dest,3,ids);reach(i,dest,walk(i,L[dest-36]));
            }else{
                int gate=k;
                if((r==1||r==3||r==9||r==11)&&!u.passedP&&i<N){
                    u.passedP=true;
                    int side=r==1?44:r==3?45:r==9?46:47;
                    if(u.consider){
                        considered++;
                        int ids[]={k,side};
                        double cost[]={walk(i,abs(pos[r]-38)-2.99+2.34+6.62)+visible(k),
                          walk(i,r==1||r==11?1.68:1.78)+visible(side)};
                        gate=choose(i,3,30+side-44,2,ids,cost);
                    }else history[30+side-44].push_back({t,u.group,k});
                }
                double d=gate==k?abs((r<6?hi[r]:lo[r])-x):abs(x-pos[r])+(r==1||r==11?1.68:1.78);
                reach(i,gate,walk(i,offset+d));
            }
        }else if(dual&&j<17)reach(i,k,sl);
        else if(dual&&(j==17||j==18||j==55||j==56))reach(i,j+2,walk(i,1.4));
        else if(dual&&(j==19||j==20||j==57||j==58))reach(i,j>=57?j-36:j+2,sl);
        else if(j<17)reach(i,j+2,0);
        else if(j<19)reach(i,j+2,sl+walk(i,1.4));
        else if(j<21)reach(i,j+2,sl);
        else if(j<=38){
            double x=403.5+40.5*(j-36);
            if(i>=N){reach(i,54,walk(i,(x-334+63)*.0798168));return;}
            int ids[5],n=0;double cost[5],L[5];
            for(int b=0;b<5;b++){
                if(param[31]&&(b==0||b==4))continue;
                ids[n]=39+b;
                L[b]=1.45+hypot(5.17,(x-363-40.25*b)*.0798168);
                cost[n]=walk(i,L[b])+visible(39+b);n++;
            }
            int dest=choose(i,5,37,n,ids,cost);
            dest=arrow(i,21,intent[i]<0?39:43,dest,n,ids);reach(i,dest,walk(i,L[dest-39]));
        }else if(j<=47){
            if(u.exit>=0||i>=N){err=2;return;}
            u.exitgate=j;u.exit=t;exited++;inside--;
            if(exited+inside!=N+3||abs(u.released+u.wait+u.move-t)>1e-6)err=3;
            reach(i,k,walk(i,(j<=43?2.0:j==44||j==47?17:2.8)*param[32]));
        }else if(j<=50)reach(i,k,(j==48?6.07:j==49?2.9:2.89)*slope*scale/vs);
        else if(j<=53)done++;
        else if(j==54){unknown++;u.exit=-1;}
    }
    double uLink[N+3]={};
    void arrive(int i){
        int j=p[i].path,dest;
        if(dual&&j>=55&&j<=58)dest=j+2;
        else if(j<6)dest=fromA(i,j,true,uLink[i]);
        else if(j<15)dest=23+hc(j);
        else if(j<21)dest=j+2;
        else if(j<23)dest=j==21?27:31;
        else if(j<36)dest=j+(j<29?1:-1);
        else if(j<39)dest=39;
        else if(j<48)dest=j<44?48:j<46?49:50;
        else if(j<51)dest=j+3;
        else dest=-1;
        enqueue(i,j,dest);
    }

    double *bench=nullptr,delay=0;int bn=0;
    void serve(int j){
        auto &q=g[j];q.tick=false;
        int i=q.fifo[q.head];auto &u=p[i];int d=u.target,old=u.slot;
        if(dual&&(j==15||j==16)){
            // Local service backlog including people in transit on the upper flight.
            auto cost=[&](int a){
                if(pool[a].occ+u.m>pool[a].cap+1e-8)return 1e30;
                return max(0.,g[a].clock-t)+pool[a].occ*g[a].h+visible(a+2);
            };
            int a=j+2,b=a+38; double ca=cost(a),cb=cost(b);
            if(min(ca,cb)>=1e30){
                q.peak=max(q.peak,q.size());q.blocked=true;return;
            }
            d=ca==cb?(random(i,30)<.5?a:b):(ca<cb?a:b);
        }
        if(d>=0&&pool[d].occ+u.m>pool[d].cap+1e-8){
            q.peak=max(q.peak,q.size());pool[d].blocked.push_back(j);q.blocked=true;
            return;
        }
        q.block+=max(0.,t-max(q.clock,u.arr));
        if(q.count==0)q.first=t;
        if(q.last>t+1e-9||t<q.clock-1e-9){err=4;return;}
        q.last=t;q.clock=t+q.h*u.m;
        q.count++;q.walk+=i<N;q.wt+=t-u.arr;
        q.head++;
        if(!q.size())q.busy+=t-q.mark;
        trace(i,0,j,old,d,u.entered,u.arr,u.m);
        if(j<G&&u.exit<0)u.wait+=t-u.arr;
        if(old>=0&&!(j==54&&param[26])){
            auto &vac=pool[old];vac.occ-=u.m;
            if(vac.occ< -1e-8)err=5;
            if(dual&&((old>=17&&old<=18)||(old>=55&&old<=56))){
                int in=old>=55?old-40:old-2;
                if(g[in].blocked){g[in].blocked=false;wake(in);}
            }
            // Prioritise oldest waiting head at a merge. Reinsert ties at back.
            auto &b=vac.blocked;
            auto timeAt=[&](int x){return p[g[x].fifo[g[x].head]].arr;};
            if(b.size()>1)stable_sort(b.begin(),b.end(),[&](int x,int y){return timeAt(x)<timeAt(y);});
            for(int z:b){g[z].blocked=false;wake(z);}
            b.clear();
        }
        if(d>=0){
            auto &x=pool[d];x.occ+=u.m;x.peak=max(x.peak,x.occ);
            if(x.peak>x.cap+1e-7)err=6;
        }
        u.slot=d;wake(j);
        if(bench){
            bench[i+(j==1?bn:0)]=t;
            if(j!=1)schedule(t+delay,2,i);
        }else nextLeg(i,j);
    }
    int run(){
        init();
        if(param[36]==1){
            g[27].h=1/(1.3*bq*((arc[6*4+3]-.2)/2-.35));
            pool[27].cap=floor((areas[4]-.3)*density);
        }
        while(!heap.empty()&&!err){
            auto e=heap.top();heap.pop();t=e.t;
            if(e.type==0)serve(e.k);
            if(e.type==1)arrive(e.k);
            if(e.type==2)enqueue(e.k,G+10,10);
            if(e.type==3)start(e.k);
        }
        if(err)return -err;
        if(done!=N||unknown!=3||inside!=3||exited!=N)return -7;
        int a=0,h=0,dd=0,f=0,e=0,ps=0;
        for(int j=0;j<G;j++){
            auto &q=g[j];int n=q.walk;
            auto z=res+32+11*j;
            z[0]=n;z[1]=q.count;z[2]=q.peak;z[3]=q.wt;z[4]=q.busy;z[5]=q.block;
            z[6]=q.first;z[7]=q.last;z[8]=q.h;z[9]=pool[j].peak;z[10]=pool[j].cap;
            if(q.count>0&&q.last-q.first+1e-6<(q.count-1)*q.h)return -8;
            if(j<6)a+=n;else if(j<15)h+=n;else if(j<17)dd+=n;
            if(j>=36&&j<39)f+=n;
            if(j>=39&&j<44)e+=n;
            if(j>=44&&j<48)ps+=n;
        }
        if(a!=527||h!=1010||dd!=316||g[21].walk+g[22].walk!=316||f!=e||e+ps!=N)return -9;
        if(dual)for(int s=0;s<2;s++){
            int a=17+s;
            if(g[a].walk+g[a+38].walk!=g[15+s].walk||g[21+s].walk!=g[15+s].walk)return -14;
            for(int k:{a,a+38})
                if(g[k].walk!=g[k+2].walk||pool[k].occ||pool[k+2].occ||pool[k+4].occ)return -15;
        }
        double *ts=res+32+G*11;
        int last=0;
        for(int i=0;i<N+3;i++){
            auto &u=p[i];
            if(i<N){
                ts[i]=u.exit;
                if(u.exit>p[last].exit)last=i;
                if(u.exit<0||u.released+1e-7<u.ready+u.solo)return -10;
            }
            trace(i,2,u.group+1,u.ready,u.solo,u.released,u.move,u.wait);
        }
        auto &l=p[last];
        res[0]=l.exit;res[1]=last+1;res[2]=l.zone;res[3]=l.ready;
        res[4]=l.released-l.ready;res[5]=l.move;res[6]=l.wait;
        res[7]=ps;res[8]=considered;res[9]=paired;res[10]=split;
        for(int i=0;i<3;i++)res[11+i]=p[N+i].arr;
        res[14]=seq;res[15]=inside;res[16]=exited;res[17]=t;
        res[18]=(f-3)/(1/g[36].h+1/g[37].h+1/g[38].h);
        if(res[18]>res[0]+1e-7)return -13;
        return lines;
    }
};
extern "C" __declspec(dllexport) int simulate(const double *s,const double *param,const double *arc,const double *width,
    uint64_t seed,double *result,double *log){
    auto m=make_unique<Model>();
    m->S=s;m->param=param;m->arc=arc;m->width=width;m->res=result;m->seed=seed;m->log=log;
    return m->run();
}
// Small external validation networks use the same FIFO, headway and blocking implementation.
extern "C" __declspec(dllexport) int trial(int n,const double *a,double rate1,double rate2,double lag,int buffer,double *out){
    auto m=make_unique<Model>();auto &x=*m;
    x.g[0].h=x.g[2].h=1/abs(rate1);x.g[1].h=1/rate2;x.pool[0].cap=buffer;
    x.bench=out;x.bn=n;x.delay=lag;
    for(int i=0;i<n;i++)x.schedule(a[i],1,i);
    while(!x.heap.empty()){
        auto e=x.heap.top();x.heap.pop();x.t=e.t;
        if(e.type==1)x.enqueue(e.k,rate1<0&&e.k%2?2:0,0);
        else if(e.type==2)x.enqueue(e.k,1,-1);
        else x.serve(e.k);
    }
    return x.err?-1:x.g[1].head;
}
