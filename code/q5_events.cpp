// Q5: stand-alone extension of q4_events. Times in seconds; no fixed time step.
#include <algorithm>
#include <array>
#include <cmath>
#include <queue>
#include <vector>
#include <cstdint>
#include <memory>
using namespace std;
constexpr int N=1326, G=73, Z=160;
struct Person {
    int group=0,zone=0,slot=-1,target=-1,prev=-1,next=-1,path=-1,exitgate=-1;
    double ready=0,solo=0,released=0,move=0,wait=0,exit=-1,entered=0,arr=0,m=1;
    int choose[6]={-1,-1,-1,-1,-1,-1};
    int owner=0,sideP=-1; double leg=0,extra=0,delay=0;bool contact=false,listened=false,good=false,wrong=false,queued=false,ret=false,heard=false;
    int foyer=0,aim=-1;bool consider=false,passedP=false;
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
    const double *cfg; int bar,led,posts;
    double lastOcc[160]={},highOcc[160]={};
    void mark(int j){
        if(j<0)return;
        if(pool[j].cap>0&&pool[j].occ>=.85*pool[j].cap) highOcc[j]+=t-lastOcc[j];
        lastOcc[j]=t;
    }
    int lane(int r){
        int z=min(r,12-r);
        return (z==1&&bar&1)||(z==2&&bar&2)||(z==5&&bar&4)||(z==4&&bar&(r<6?8:16));
    }
    int arrow(int i,int node){
        if(i>=N||t>=cfg[8]||(cfg[9]&&S[11*i+2]+1==cfg[9]))return -1;
        int k=100000000+node*200000;
        auto draw=[&](int h){return random(h==2&&cfg[12]?0:p[i].group,k+h);};
        res[3440]++;
        if(draw(0)>=cfg[4])return -1;
        res[3441]++;
        bool wrong=(draw(2)<cfg[3])^(cfg[10]==node);
        if(!wrong&&node>=10&&node<20)p[i].consider=true;
        if(draw(1)>=cfg[5])return -1;
        res[3442+wrong]++;
        return wrong;
    }
    int signChoice(int i,int node,int target,int n,int *ids,int orig){
        if(n<2)return orig;
        int j=0;while(j<n&&ids[j]!=target)j++;
        if(j==n)return orig;
        int a=arrow(i,node);
        if(a<0)return orig;
        int dest=!a?target:orig!=target?orig:ids[(j+1+(n>2&&random(p[i].group,99000000)<.5))%n];
        res[3444]+=dest!=orig;
        return dest;
    }
    void setup(){
        bar=cfg[0];led=cfg[1];posts=cfg[2];
        for(int r=0;r<13;r++)if(lane(r)){
            double w=arc[6*r+3]-cfg[6];
            pool[23+r].cap=floor((areas[r]-1.5*cfg[6])*density);
            for(int k=0;k<2;k++){
                double b=w*(k?cfg[7]:1-cfg[7])-.20-cfg[11];
                if(b<=0){err=93;return;}
                g[k?140+r:23+r].h=1/(1.3*b*bq);
            }
        }
    }
    Person p[N+11]; Gate g[Z]; Pool pool[Z];
    const double *S,*param,*arc,*width;
    double *res,*log; const double *ex,*geo,*ready;
    int lines=0,seq=0,err=0,done=0,unknown=0,exited=0,inside=N+3,split=0,paired=0,considered=0;
    double t=0,v,vs,sl,scale,bq,density,access[13],pos[13],lo[13],hi[13],areas[13],slope;
    bool dual=false,staff,full;int pop;double firstH[9]={},units[9]={};
    uint64_t seed;
    priority_queue<Ev> heap;
    vector<Choice> history[80];
    double random(int i,int key){
        uint64_t x=seed+0x9e3779b97f4a7c15ULL*(1+uint64_t(i)*64+key);
        x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
        x=(x^(x>>27))*0x94d049bb133111ebULL;
        return ((x^(x>>31))>>11)*0x1.0p-53;
    }
    void schedule(double at,int type,int id){heap.push({at,type,id,seq++});}
    double walk(int i,double length){return length*scale/(wc(i)?param[16]:v);}
    void trace(int i,int op,double a,double b,double c,double d,double e,double f){
        if(!log)return;
        if(lines>=80000){err=90;return;}
        double *q=log+9*lines++;
        q[0]=i+1;q[1]=t;q[2]=op;q[3]=a;q[4]=b;q[5]=c;q[6]=d;q[7]=e;q[8]=f;
    }
    void init(){
        staff=ex[30];full=ex[31];pop=N+3+6*staff+int(cfg[13]);dual=param[35]==2;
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
        for(int j=0;j<55;j++){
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
                if(leader>=0&&ready[N+3+i]>0){u.group=leader;paired++;}
            }else {u.zone=3;u.m=param[17];}
            u.ready=ready[i];u.solo=i<N?S[i*11+1]/param[9]:i==N?1.95/param[16]:i==N+1?1.84/param[16]:0;
            u.consider=random(u.group,4)<ex[5];
            u.owner=(i<N?int(S[11*i+2]):int(i==N+1))+(u.zone==2?4:0);
            if(staff){
              if(i<N && u.zone<2 && !cfg[19] && covered(i,u.owner)){
                int a=station(1+u.owner);
                if(a>=6)u.owner=a;
              }
              todo[u.owner]++;
            }
            if(u.prev<0)schedule(u.ready+u.solo,3,i);
        }
        fail=ex[0];mode=ex[1];at=ex[2];half=ex[3];
        if(mode==1)disc=at;
        for(int s=0;s<2;s++){
            double w=param[19];
            L[s]=(4.23+.06*s)*(1+ex[11])*slope;
            pool[61+s].cap=floor(L[s]/slope*(1.17+w)*density);
            g[61+s].h=g[67+s].h=max(1/((.64+w)*1.30*bq),1/((.87+w)*1.01*bq));
            g[65+s].h=1/((ex[12]-.3+w)*bq*1.3*ex[23]);
            if(!staff)continue;pool[9+2*s].occ++;pool[27+4*s].occ++;pool[15+s].occ++;
        }
        if(staff)for(int a=0;a<6;a++){
            int i=N+3+a;auto &u=p[i];u.group=i;u.owner=a;u.slot=a<2?9+2*a:a<4?27+4*(a-2):15+a-4;
            u.consider=true;u.zone=4;
            if(ex[10]>0)schedule(ex[10],4,a);
        }
        for(int a=6;a<6+cfg[13];a++){
            int id=site(a),k=id==5?39:id<=2?8+4*(id-1):26+6*(id-3);
            int i=N+3+a;auto &u=p[i];u.group=i;u.owner=a;u.zone=4;u.slot=k;u.consider=true;
            if(++pool[k].occ>pool[k].cap)err=96;
            if(id<=2)up++;
            res[5050+a-6]=todo[a];
        }
        for(int a=6;a<6+cfg[13];a++)check(a);
    }
    // cfg 13 count, 14/15 site, 16/17/18 probabilities, 19 no split,
    // 20 mute site, 21 late site, 22 delayed clearance site, 23 coverage.
    int site(int a){return int(cfg[14+a-6]);}
    int station(int id){
        for(int a=6;a<6+cfg[13];a++)if(site(a)==id)return a;
        return -1;
    }
    bool covered(int i,int side){
        auto s=S+i*11;
        if(!s[0])return abs(s[5]-13.55)<=cfg[23];
        int h=side?7:3;
        return (s[3]==h && s[5]<=cfg[23])||(s[4]==h && s[6]<=cfg[23]);
    }
    int hint(int i,int id,int orig,int n,int *ids,double *cost){
        int a=station(id);
        if(a<0||i>=N||n<2||closing[a]||t<5+30*(cfg[21]==id)||cfg[20]==id)return orig;
        int key=200000000+id*8;
        double *stats=res+5000+16*(a-6);
        stats[0]++;
        if(random(i,key)>=cfg[16])return orig;
        stats[1]++;
        bool informed=t>=news(a);
        if(informed)p[i].heard=true;
        int best=-1,other=-1,valid=0;
        for(int h=0;h<n;h++){
            if(known(i,ids[h]))continue;
            valid++;
            if(best<0||cost[h]<cost[best]||(cost[h]==cost[best]&&ids[h]==orig))best=h;
        }
        if(!valid)return orig;
        for(int h=0;h<n;h++)if(h!=best&&!known(i,ids[h])&&(other<0||ids[h]==orig))other=h;
        int ans=orig;double z=random(i,key+1);
        if(z<cfg[17]||known(i,orig)){ans=ids[best];stats[2]++;}
        else if(z<cfg[17]+cfg[18]&&other>=0){ans=ids[other];stats[3]++;}
        stats[4]+=ans!=orig;
        if(p[i].contact)stats[5]++;
        p[i].contact=true;
        trace(i,11,id,orig,ids[best],ans,news(a),z);
        return ans;
    }
    bool wc(int i){return i>=N&&i<N+3;}
    int fail,mode,todo[8]={},up=4;double at,half,disc=1e8,L[2],leave[8]={},last[6]={},stamp[6]={};
    bool closing[8]={},turned=false;
    vector<int> stair[2];
    void check(int a){
        if(ex[10]>0||closing[a]||todo[a]||(a>=2&&a<4&&up))return;
        if(a>=6){
          int id=site(a);
          if(id>=3&&up)return;
          if(cfg[19] && id<5 && !closing[id-1])return;
          if(id==5){
              if(todo[2]||todo[3])return;
              for(int b=6;b<6+cfg[13];b++)if(site(b)>=3&&site(b)<5&&todo[b])return;
          }
        }
        closing[a]=true;schedule(t+ex[9]+ex[14]+(a>=6&&site(a)==cfg[22]?30:0),4,a);
        if(a<4&&cfg[19]){int b=station(a+1);if(b>=6)check(b);}
    }
    void passTask(int i,int j){
        if(i>=N+3)return;
        int &a=p[i].owner;
        if((j>=6&&j<=14)||j==21||j==22){
            int b=2+(p[i].slot>29||(p[i].slot==29&&a%2));
            int side=b-2;
            int alt=station(3+side);
            if(!cfg[19]&&alt>=6&&abs(p[i].slot-(26+side*6))<=1)b=alt;
            todo[b]++;todo[a]--;check(a);a=b;
            if(a>=6)res[5050+a-6]++;
        }else if((j>=36&&j<=38)||(j>=44&&j<=47)||j==65||j==66){
            int f=station(5);
            todo[a]--;check(a);a=-1;
            if(f>=6){
                if(j==37&&!cfg[19]){a=f;todo[f]++;res[5050+f-6]++;}
                check(f);
            }
        }else if(j>=39&&j<=43&&a>=6){
            todo[a]--;check(a);a=-1;
        }
    }
    void release(int a){
        int i=N+3+a,k=p[i].slot,s=a%2;
        leave[a]=t;p[i].released=t;
        if(a>=6){
            int id=site(a);
            if(todo[a])err=77;
            res[5006+16*(a-6)]=t;
            if(id<=2){schedule(t+ex[14],5,a);reach(i,k,0);}
            else if(id<5)ringMove(i,id==3?25:31,k);
            else nextLeg(i,37);
            return;
        }
        res[20+a]=t;res[40+a]=todo[a];
        if(a<2||a>=4)schedule(t+ex[14],5,a);
        if(a<2)reach(i,k,0);
        else if(a<4)ringMove(i,21+s,k);
        else {
            bool n=!(fail==65+s&&!half&&t>=news(a))&&geo[2*1326+2+s]/2+L[s]/vs<geo[2*1326+2+s]/2+2*sl+14;
            reach(i,n?61+s:15+s,walk(i,geo[2654+s]/2));
        }
    }
    double news(int a){
        if(mode==1||mode==3)return at;
        int own=fail>=65?4+fail-65:fail>=44?2+(fail>=46):fail>=39?2:(fail>10);
        return disc+(ex[29]==a?15:0)+ex[13]*(a==own?.5:1);
    }
    bool known(int i,int j){
        if(fail!=j||half||t<at)return false;
        return mode==1||p[i].heard||(i>=N+3&&t>=news(i-N-3));
    }
    int guide(int i,int a,int key,double ca,double cb,bool bad){
        if(!staff)return -1;
        if(i>=N+3)return ca<=cb?0:1;
        if(t<5||leave[a])return -1;
        trace(i,5,a,ca,cb,news(a),random(i,48+a),random(i,54+a));res[26+a]++;p[i].contact=true;
        if(t>=news(a)+2&&random(i,48+a)<ex[6])p[i].heard=true;
        if(random(i,48+a)>=ex[6])return -1;
        res[32]++;p[i].listened=true;res[2000+a]++;
        if(!ex[4])return -1;
        int rec=ca<=cb?0:1;
        if(a<2&&(posts&1))rec=0;
        if(a>=2&&a<4&&(posts&2))rec=0;
        if(a>=4&&(posts&4))rec=0;
        if(!stamp[a]||t>=stamp[a]+ex[15]){
            if(stamp[a]&&abs(ca-cb)<5)rec=last[a];
            if(stamp[a]&&last[a]!=rec)res[39]++;
            stamp[a]=t;last[a]=rec;
        }else rec=last[a];
        if(bad&&t>=news(a))rec=0;
        double z=random(i,54+a);
        if(z<ex[7]){res[33]++;res[2010+a]++;if(rec&&bad&&t>=at)res[2040]++;else p[i].good=true;return rec;}
        if(z<ex[7]+ex[8]){res[34]++;res[2020+a]++;p[i].wrong=true;return 1-rec;}
        return -1;
    }
    double visible(int j){
        bool reduced=j==fail&&half&&t>=disc;
        return max(0.,g[j].clock-t)+g[j].size()*g[j].h*(reduced?2:1);
    }
    int choose(int i,int stage,int node,int n,int *ids,double *cost){
        auto &u=p[i];int remember=-1;
        double s[6]={},total=0,high=-1e30,den=0;
        auto &past=history[node];
        for(auto k=past.rbegin();k!=past.rend()&&k->t>=t-param[15];++k){
            if(k->t>=t||k->id==u.group)continue;
            for(int j=0;j<n;j++)if(k->gate==ids[j]){s[j]++;total++;}
        }
        int idx=-1;
        for(int j=0;j<n;j++){
            if(ids[j]==remember)idx=j;
            s[j]=-param[12]*cost[j]+((full?((stage==2&&ids[j]==15+node-32)||(stage==3&&ids[j]==0)):((stage==3||stage==2)&&j==0))?param[13]:0)+param[14]*(total?s[j]/total:0);
            high=max(high,s[j]);
        }
        for(int j=0;j<n;j++)den+=s[j]=exp(s[j]-high);
        if(!(den>=1)){err=11;return ids[0];}
        double draw=random(u.group,8+stage+64*(node+1)*2048),cum=0;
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
    int pr(int b){return b==44?1:b==45?3:b==46?9:11;}
    double toE(int i,double x){
        double best=1e6;
        for(int f=0;f<3;f++)for(int e=0;e<5;e++)if(!known(i,39+e))
            best=min(best,abs(x-38-(f-1)*2.99)+(f==1?2.:2.34)+1.45+hypot(5.17,(40.5+40.5*f-40.25*e)*.0798168));
        return best;
    }
    double rem(int i,int h){
        if(!full||ex[32])return remain(h);
        int r=hc(h);double x=pos[r],d=toE(i,x);
        if(r!=6)for(int b=(r<6?44:46);b<=(r<6?45:47);b++)
            if(!known(i,b))d=min(d,abs(x-pos[pr(b)])+1.78);
        return access[r]+(h==10?.37:0)+d;
    }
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
        if(k==0&&(param[28]||known(i,id[0]))){id[0]=id[1];l[0]=l[1];n=1;}
        if(n==2&&known(i,id[1]))n=1;
        double est[2];
        for(int j=0;j<n;j++)est[j]=walk(i,l[j]+rem(i,id[j]))+(decide&&j==0?visible(id[j]):0);
        if(!decide){len=*min_element(est,est+n);return -1;}
        int ans=choose(i,1,8+a,n,id,est);len=l[ans==id[0]?0:1];return ans;
    }
    int altH(int i,int j){
        if(j==10)return random(i,61)<.5?9:11;
        if(j==6||j==14)return j==6?7:13;
        if(j==9||j==11)return j==9?8:12;
        return hdist(j,j-1)<=hdist(j,j+1)?j-1:j+1;
    }
    double hdist(int j,int b){return ex[27]*abs(pos[hc(j)]-pos[hc(b)]);}
    void start(int i){
        auto &u=p[i];int target=10;
        if(i<N){
            auto s=S+11*i;int side=s[2];
            if(u.zone==0){
                int ids[3];double est[3];int near=0;
                for(int k=1;k<3;k++)if(adist(i,k)<adist(i,near))near=k;
                for(int j=0;j<3;j++){
                    int a=ids[j]=j+3*side;double post;
                    int h=fromA(i,a,false,post);
                    int hh=a==1?8:a==4?12:a==2?9:a==3?11:-1;
                    if(hh>0&&known(i,hh))post=walk(i,5.4+hdist(hh,altH(i,hh))+rem(i,altH(i,hh)));
                    est[j]=walk(i,adist(i,a))+param[10]+post+((param[34]||min(a,5-a)==near)?visible(a):0);
                }
                target=choose(i,0,side,3,ids,est);
                if(cfg[13]&&covered(i,side)){
                    double score[3];
                    for(int j=0;j<3;j++){
                       int a=ids[j],h=a==1?8:a==4?12:a==2?9:a==3?11:-1;
                       score[j]=walk(i,adist(i,a))+visible(a)+(h>0?visible(h):0);
                       if(h>=0&&h==fail&&!half&&station(1+side)>=6&&t>=news(station(1+side)))score[j]+=1e7;
                    }
                    target=hint(i,1+side,target,3,ids,score);
                    history[side].back().gate=target;
                }
                if(led&1)target=signChoice(i,1,int(cfg[32+i]),3,ids,target);
                u.leg=walk(i,adist(i,target))+param[10];
            }else if(u.zone==1){
                int ids[2],n=0;double cost[2],len[2];
                for(int j=0;j<2;j++)if(s[3+j]){
                    int h=s[3+j]+5;
                    if(known(i,h)||(param[28]&&(h==6||h==14)))continue;
                    ids[n]=h;len[n]=s[5+j];cost[n]=walk(i,len[n]+rem(i,h))+(!j||s[7]?visible(h):0);n++;
                }
                if(!n){ids[0]=altH(i,s[3]+5);len[0]=s[5]+hdist(ids[0],s[3]+5);cost[0]=len[0];n=1;}
                target=choose(i,1,14+ids[0],n,ids,cost);
                if(cfg[13]&&covered(i,side)){
                    double score[2];for(int h=0;h<n;h++)score[h]=walk(i,len[h])+visible(ids[h]);
                    target=hint(i,1+side,target,n,ids,score);history[14+ids[0]].back().gate=target;
                }
                if(led&1)target=signChoice(i,2,int(cfg[32+i]),n,ids,target);u.leg=walk(i,len[target!=ids[0]]);
            }else{
                int a=4+side;double d=geo[2*i],n=geo[2*i+1],l=geo[2654+side];
                bool cross=n<l/2+5;
                double cd=walk(i,d+18)+2*sl+visible(15+side),cn=walk(i,n)+L[side]/vs;
                int r=cross?guide(i,a,2,cd,cn,fail==65+side&&!half):-1;
                if(half&&fail==65+side&&n<5&&t>=disc)cn+=visible(61+side);
                bool can=!known(i,65+side)&&(random(u.group,5)<ex[5]||n<5||r>=0||(cross&&staff&&t>=5&&!leave[a]&&random(i,48+a)<ex[6]));
                int ids[]={15+side,61+side,16-side};double cost[]={cd,cn,walk(i,s[6]+18)+2*sl+visible(16-side)};
                if(!can&&s[4]){ids[1]=ids[2];cost[1]=cost[2];}
                target=can&&r>=0?ids[r]:choose(i,2,32+side,1+can+(s[4]>0),ids,cost);
                if((led&8)&&r<0){
                    int a=arrow(i,3);
                    if(a>=0){
                        bool use=(led&16)&&cfg[32+i]>0;
                        if(a)use=!use;
                        if(!use||!known(i,65+side))target=(use?61:15)+side;
                    }
                }
                u.leg=walk(i,target>=61?n:target==15+side?d:s[6]);
            }
        }
        if(target>=6&&target<15&&known(i,target)){int h=altH(i,target);u.leg+=walk(i,hdist(h,target));target=h;}
        enqueue(i,G+target,target>=61?target-46:target);
    }
    void enqueue(int i,int j,int dest){
        auto &u=p[i];u.queued=true;u.arr=t;u.target=dest;u.path=j;
        if(j>=6&&j<15&&!firstH[j-6])firstH[j-6]=t;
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
        auto &x=p[i];x.queued=false;
        if((j==9||j==11)&&i<N){
            int a=(j==11);
            int r=guide(i,a,1,remain(j)/v,14/v,fail==45+a&&!half);
            if(r>=0)x.sideP=r;
            if(staff&&t>=5&&!leave[a]&&random(i,48+a)<ex[6])x.consider=true;
        }
        if(j>=6&&j<15&&known(i,j)){int h=altH(i,j);dt+=walk(i,hdist(j,h));j=h;}
        if(j==fail&&(mode==2||mode==3)){
            double sight=(j>=65?2:j>=44?3:j>=39?5:2)*ex[16];
            double hit=max(at,t+max(0.,dt-sight/(j>=65?vs:wc(i)?param[16]:v)));
            if(hit<=t+dt+1e-9&&hit+ex[17]<disc){
                disc=hit+ex[17];if(j>=65&&!half)schedule(disc,6,j);
            }
        }
        auto &u=p[i];u.entered=t;u.path=j;
        if(u.exit<0)u.move+=dt;
        schedule(t+dt,j==65||j==66?8:1,i);
    }
    // One choice per distinct next direction. A shared segment ends at a P junction.
    void ringFull(int i,int j,int k,double x,double offset){
        auto &u=p[i];int r=k-23,side=r>6,a=2+side;
        int outer=side?47:44,inner=side?46:45;
        int z=min(r,12-r);
        auto bad=[&](int b){
            return known(i,b)||(fail==b&&!half&&t>=disc&&
                (pr(b)==r||(abs(r-pr(b))==1&&t>=disc+9/ex[26])));
        };
        // Only D: consume the H instruction at its own entrance. An explicit
        // P target must survive the shared approach to the P junction.
        if(staff){
            int rec=-1;
            if(z==5 && j==9+2*side){
                rec=u.sideP;
                u.sideP=-1;
            }else if(z==4){
                double cf=walk(i,toE(i,x))+visible(k);
                double ci=walk(i,abs(x-pos[pr(inner)])+1.78);
                rec=guide(i,a,3,cf,ci,fail==inner&&!half);
            }
            if(rec==0)u.aim=0;
            if(rec==1&&!bad(inner))u.aim=inner;
            if(z==4 || (z==5 && j==9+2*side))
                trace(i,6,j,r,rec,u.aim,inner,bad(inner));
        }
        bool replan=u.aim>0&&bad(u.aim);
        if(replan){u.heard=true;u.aim=-1;}
        bool split=(u.aim==-2&&z==3);bool forward=u.aim==-4&&z==3;
        if(u.aim==-1||split||forward||z==1&&j<140&&j>=23&&u.aim==-3){
            int ids[3],n=0;double c[3];
            auto add=[&](int b,double cost){ids[n]=b;c[n++]=cost;};
            double cf=walk(i,toE(i,x))+visible(k);
            auto cp=[&](int b){return bad(b)?1e9:walk(i,abs(x-pos[pr(b)])+1.78)+(r==pr(b)?visible(b):0);};
            double co=cp(outer),ci=cp(inner);
            // At z=0, all paths first go to z=1.
            if(z==0){u.aim=-3;}
            else{
                if(!split)add(0,z<=2?min(cf,ci):cf);
                if(z>=4){if(min(ci,co)<1e8)add(inner,min(ci,co)+visible(140+r));}
                else{
                    if(ci<1e8&&z==3)add(inner,ci);
                    if(co<1e8&&!forward)add(outer,co);
                }
                if(!n)add(0,cf);
                int dest=n==1?ids[0]:choose(i,3,40+r,n,ids,c);
                u.aim=dest==0&&z<=2?-2:dest==inner&&z>=4?-2:dest;
                if(z<=2&&dest==0)u.aim=-4;
                if(z==3&&j>=23&&j<140&&dest==outer&&!replan)u.aim=0;
            }
        }
        if(u.aim>0&&pr(u.aim)==r){reach(i,u.aim,walk(i,offset+abs(x-pos[r])+1.78));return;}
        bool reverse=(u.aim>0&&z>min(pr(u.aim),12-pr(u.aim)))||(u.aim==-2&&z>3);
        reach(i,reverse?140+r:k,walk(i,offset+abs((reverse!=side?lo[r]:hi[r])-x)));
    }
    void ringMove(int i,int j,int k){
        auto &u=p[i];int r=k-23;
        double x=j<23?pos[r]:j>=140?(r<6?hi[r]:lo[r]):r<6?lo[r]:r>6?hi[r]:j==28?lo[r]:hi[r];
        double offset=j<23?access[r]+(j==10?.37:0):0;
        if(r==6){
            int ids[]={36,37,38};double cost[3],L0[3];
            for(int b=0;b<3;b++){
                L0[b]=abs(x-38-(b-1)*2.99)+(b==1?2.:2.34)+offset;
                cost[b]=walk(i,L0[b]+6.62)+visible(ids[b]);
            }
            int dest=wc(i)?37:i>=N+3?36+int(min_element(cost,cost+3)-cost):choose(i,4,36,3,ids,cost);
            if(i<N&&p[i].foyer)dest=signChoice(i,20,p[i].foyer<0?36:38,3,ids,dest);
            reach(i,dest,walk(i,L0[dest-36]));return;
        }
        if(lane(r)&&min(r,12-r)==1&&j<23){
            auto &ch=g[140+r];
            double delay=max(0.,ch.clock-t);
            ch.clock=t+delay+ch.h*u.m;ch.wt+=delay;offset+=delay*v;
        }
        if(i<N&&!u.passedP&&j>=6&&j<15){
            int side=r>6,z=min(r,12-r);
            int target=z==1?44+3*side:45+side;
            int rec=-1;
            if(z==5&&u.sideP>=0)rec=u.sideP;
            else if(bar&&lane(r)){
                if(random(u.group,87000000)<1-cfg[3])rec=z<5;
                else {res[3443]++;offset+=1.5;}
            }else if((z<=2&&z>=1&&(led&2))||(z==5&&(led&4))){
                int e=arrow(i,10+z);
                if(e>=0)rec=(z<5)^e;
            }
            if(rec==1&&known(i,target))rec=-1;
            if(rec>=0){
                u.sideP=rec;u.aim=rec?target:0;
                if(!rec&&z==5&&(led&4))u.foyer=side?44:-40;
            }
        }
        if(i<N&&(j==21||j==22)&&(led&8)){
            int a=arrow(i,19);
            if(a>=0){u.sideP=a;u.aim=a?45+(r>6):0;if(!a)u.foyer=r>6?43:-41;}
        }
        if(full&&i<N&&!u.passedP){ringFull(i,j,k,x,offset);return;}
        int side=r>6,a=2+side,b=(r<=1?44:r>=11?47:45+side),rp=b==44?1:b==45?3:b==46?9:11;
        bool local=r==rp;
        double cf=walk(i,abs(x-38)+6)+visible(k),cp=walk(i,abs(x-pos[rp])+1.78)+(local?visible(b):0);
        if(!wc(i)&&!u.passedP){
            if(local&&half&&b==fail&&t>=disc&&j<23)u.sideP=-1;
            if(r==4||r==8){
                cp+=visible(140+r);
                int h=guide(i,a,3,cf,cp,fail==b&&!half);
                if(h>=0)u.sideP=h;
                if(i>=N+3||(staff&&t>=5&&!leave[a]&&random(i,48+a)<ex[6]))u.consider=true;
            }
            if(known(i,b)||((local||r==4||r==8)&&t>=disc+(local?0:9/ex[26])&&fail==b&&!half&&j<140))u.sideP=0;
            else if((local||u.consider)&&u.sideP<0){
                int ids[]={0,1};double costs[]={cf,cp};
                u.sideP=i>=N+3?int(cp<cf):choose(i,3,40+r,2,ids,costs);
            }
            if(local&&i<N&&(b==45||b==46)&&!known(i,b)){
                int ids[]={0,1};double costs[]={cf,cp};
                u.sideP=hint(i,3+side,u.sideP,2,ids,costs);
                if(known(i,b))u.sideP=0;
            }
            if(u.sideP==1&&local){u.passedP=true;reach(i,b,walk(i,offset+abs(x-pos[r])+1.78));return;}
            if(u.sideP==1&&abs(r-6)<abs(rp-6)){
                reach(i,140+r,walk(i,offset+abs((side?hi[r]:lo[r])-x)));return;
            }
            if(local){u.sideP=-1;if(b==45||b==46)u.passedP=true;}
        }
        reach(i,k,walk(i,offset+abs((side?lo[r]:hi[r])-x)));
    }
    void nextLeg(int i,int j){
        auto &u=p[i];int k=u.slot;
        if(j>=G&&j<140){
            u.released=t;
            if(u.next>=0){
                auto &x=p[u.next];schedule(max(t+param[30],x.ready+x.solo),3,u.next);
            }
            reach(i,j-G,u.leg);
        }else if(j<6)reach(i,k,walk(i,uLink[i]));
        else if(j<15||j==21||j==22||(j>=23&&j<36)||(j>=140&&j<=152)){
            ringMove(i,j,k);
        }else if(dual&&j<17)reach(i,k,sl);
        else if(dual&&(j==17||j==18||j==55||j==56))reach(i,j+2,walk(i,1.4));
        else if(dual&&(j==19||j==20||j==57||j==58))reach(i,j>=57?j-36:j+2,sl);
        else if(j<17)reach(i,j+2,0);
        else if(j<19)reach(i,j+2,sl+walk(i,1.4));
        else if(j<21)reach(i,j+2,sl);
        else if(j<=38){
            double x=403.5+40.5*(j-36);
            
            int ids[5],n=0;double cost[5],L[5];
            for(int b=0;b<5;b++){
                if(known(i,39+b)||(fail==39+b&&!half&&t>=disc+6.62/ex[26]))continue;
                ids[n]=39+b;
                L[b]=1.45+hypot(5.17,(x-363-40.25*b)*.0798168);
                cost[n]=wc(i)?abs(b-2):walk(i,L[b])+visible(39+b);n++;
            }
            int dest=i>=N?ids[min_element(cost,cost+n)-cost]:choose(i,5,37,n,ids,cost);
            if(i<N&&cfg[13]&&j==37){
                dest=hint(i,5,dest,n,ids,cost);
                history[37].back().gate=dest;
            }
            if(i<N&&u.foyer)dest=signChoice(i,21,abs(u.foyer)-1,n,ids,dest);
            reach(i,dest,walk(i,L[dest-39]));
        }else if(j<=47){
            if(u.exit>=0){err=2;return;}
            finish(i,j);if(wc(i))return;

            reach(i,k,walk(i,(j<=43?2.0:j==44||j==47?17:2.8)*param[32]));
        }else if(j<=50)reach(i,k,(j==48?6.07:j==49?2.9:2.89)*slope*scale/vs);
        else if(j<=53)done++;
        else if(j==61||j==62){stair[j-61].push_back(i);reach(i,j+4,L[j-61]/vs);}
        else if(j==65||j==66)finish(i,j);
        else if(j==67||j==68)reach(i,j-52,walk(i,geo[2654+j-67]));
    }
    double uLink[N+3]={};
    void arrive(int i){
        int j=p[i].path,dest;
        if(j>=140)dest=j-140+23+(j-140<6?-1:1);
        else if(j==61||j==62)dest=j;
        else if(j==67||j==68)dest=j-52;
        else if(dual&&j>=55&&j<=58)dest=j+2;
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

    void finish(int i,int j){
        auto &u=p[i];u.exitgate=j;u.exit=t;exited++;
        if(t>=at&&j==fail&&!half)err=91;
        if(i<N)res[j>=65?51:j>=44?50:49]++;
        if(i<N+3)res[j>=65?54:j>=44?53:52]++;
        if(i>=N+3&&i<N+9)res[55+i-N-3]=j;
        if(wc(i))res[61+i-N]=u.arr;
    }
    void turn(int j){
        if(turned||t<disc)return;
        turned=true;int s=j-65;double tail=t;
        for(auto it=stair[s].rbegin();it!=stair[s].rend();++it){
            int i=*it;auto &u=p[i];if(u.exit>=0)continue;
            double x=min(L[s],(t-u.entered)*vs);
            u.move-=L[s]/vs-x/vs;u.wait+=max(0.,t-u.entered-L[s]/vs);
            trace(i,4,j,x,t-u.entered,vs,ex[18],disc);u.ret=true;u.extra+=x+x;u.delay+=3;res[35]++;
            tail=max(tail,t+3+x/(vs*ex[18]));u.move+=x/(vs*ex[18]);u.path=67+s;
            schedule(tail,7,i);
        }
    }
    void reroute(int i,int j){
        auto &u=p[i];u.heard=true;res[36]++;trace(i,3,j,disc,u.slot,u.arr,t,0);
        int h;double d;
        if(j<15){h=altH(i,j);d=hdist(j,h);}
        else if(j<44){h=j==43?42:j==39?40:j+(random(i,60)<.5?1:-1);d=3.21;}
        else if(j<48&&full&&i<N){
            u.aim=-1;u.sideP=-1;double delay=max(0.,disc-t)+ex[19];
            u.delay+=delay;u.extra+=1.78;
            // Return to the same junction after confirmation, not before.
            u.move+=walk(i,1.78);u.queued=false;schedule(t+delay+walk(i,1.78),9,i);return;
        }
        else if(j<48){h=u.slot;int r=h-23;d=1.78+abs(pos[r]-(r<6?hi[r]:lo[r]));u.sideP=0;u.passedP=true;}
        else {h=j-46;d=geo[2654+j-61];}
        u.extra+=d;double delay=max(0.,disc-t)+ex[19];u.delay+=delay;
        reach(i,h,walk(i,d)+delay);u.move-=delay;
    }
    void serve(int j){
        auto &q=g[j];q.tick=false;
        int i=q.fifo[q.head];auto &u=p[i];int d=u.target,old=u.slot;
        if(j==fail&&t>=at&&disc>=1e7)disc=t+ex[17];
        if(j>=6&&j<15&&j==fail&&!half&&t>=disc)u.heard=true;
        if(j==fail&&j>=65&&!half&&t>=at){schedule(max(t,disc),6,j);return;}
        if(!half&&((j==fail&&t>=at)||((j==61||j==62)&&fail==j+4&&t>=disc))){
            q.head++;u.wait+=t-u.arr;wake(j);reroute(i,j);return;
        }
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
        // Keep recovery space for transfers against the dominant traffic.
        double reserve=d>=23&&d<36&&j<140?ex[24]:0;
        if(d>=0&&pool[d].occ+u.m>pool[d].cap-reserve+1e-8){
            q.peak=max(q.peak,q.size());pool[d].blocked.push_back(j);q.blocked=true;
            return;
        }
        q.block+=max(0.,t-max(q.clock,u.arr));
        if(q.count==0)q.first=t;
        if(q.last>t+1e-9||t<q.clock-1e-9){err=4;return;}
        q.last=t;q.clock=t+q.h*u.m;
        if(j==fail&&half&&q.clock>at)q.clock+=q.clock-max(t,at);
        if((j>=23&&j<=35)||j>=140){
            int r=j>=140?j-140:j-23;
            double x=g[23+r].size(),y=g[140+r].size();
            double eta=lane(r)?1:1-ex[25]*2*min(x,y)/max(1.,x+y);
            q.clock=t+u.m*max(q.h,1/(1.3*bq*(arc[6*r+3]-.4)))/eta;
        }
        if(j>=6&&j<15){
            if(i<N+3){res[3500+j-6]++;if(t<180)res[3510+j-6]++;}
            int h=j-6;
            if(t+1e-6<firstH[h]+units[h]*q.h)return void(err=89);
            units[h]+=u.m;res[2050+h]=firstH[h];res[2060+h]=units[h];res[2070+h]=t;
            if(t<180)res[2080+h]++;
        }
        q.count++;q.walk+=i<N;q.wt+=t-u.arr;
        q.head++;
        if(!q.size())q.busy+=t-q.mark;
        trace(i,0,j,old,d,u.entered,u.arr,u.m);
        if((j<G||j>=140)&&u.exit<0)u.wait+=t-u.arr;
        if(old>=0&&!(j==54&&param[26])){
            mark(old);auto &vac=pool[old];vac.occ-=u.m;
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
            mark(d);auto &x=pool[d];x.occ+=u.m;x.peak=max(x.peak,x.occ);
            if(x.peak>x.cap+1e-7)err=6;
        }
        u.slot=d;wake(j);if(staff)passTask(i,j);
        nextLeg(i,j);
    }
    int run(){
        init();setup();if(mode==1&&fail>=65&&!half)schedule(at,6,fail);
        schedule(180,-1,0);
        while(!heap.empty()&&!err){
            if(seq>100000)return -999;
            auto e=heap.top();heap.pop();t=e.t;int i=e.k;
            if(e.type==-1){
                for(int a=0;a<pop;a++){
                    auto &u=p[a];if(u.exit>=0)continue;
                    int k=a>=N+3&&!leave[a-N-3]?4:a==N+2&&!u.released?5:u.ready>=180?0:!u.released?1:u.ret||u.queued?3:2;
                    res[10+k]++;
                }
            }
            if(e.type==0)serve(i);
            if(e.type==1||(e.type==8&&(p[i].path==65||p[i].path==66))){
                int j=p[i].path;
                if(j>=65&&j<=66&&j==fail&&!half&&t>=at){
                    if(disc>=1e7)disc=t+ex[17];schedule(max(t,disc),6,j);
                }else arrive(i);
            }
            if(e.type==9)ringFull(i,-1,p[i].slot,pos[p[i].slot-23],0);
            if(e.type==3)start(i);
            if(e.type==4)release(i);
            if(e.type==5){up--;check(2);check(3);for(int a=6;a<6+cfg[13];a++)check(a);}
            if(e.type==6)turn(i);
            if(e.type==7){p[i].ret=false;arrive(i);}
        }
        if(err)return -err;
        for(int a=0;a<6+cfg[13];a++)if(staff&&(!leave[a]||todo[a]))return -76;
        int A=0,H=0,B=0;
        for(int j=0;j<6;j++)A+=g[j].walk;
        for(int j=6;j<15;j++)H+=g[j].walk;
        for(int j:{21,22,65,66})B+=g[j].walk;
        if(exited==pop&&(A!=527||H!=1010||B!=316||pool[48].occ!=6))return -97;
        if(exited!=pop)return exited-5000;
        res[37]=disc<1e7?disc:-1;
        for(int i=0;i<pop;i++){
            auto &u=p[i];if(i<1335)res[64+i]=u.exit;res[3600+i]=u.exit;res[2100+i]=u.exitgate;
            if(u.exit<0||abs(u.exit-u.released-u.wait-u.move-u.delay)>1e-5)return -98;
            if(i<N+3){
                res[46]+=u.extra;res[2030]+=u.contact;res[2031]+=u.listened;res[2032]+=u.good;res[2033]+=u.wrong;
                res[2034]+=u.wait;res[2035]+=u.move;res[2036]+=u.delay;
            }
            if(i<N){res[47]+=u.ready/N;res[48]+=u.released/N;}
            if(log)trace(i,2,u.ready,u.released,u.move,u.wait,u.delay,u.exit);
        }
        for(int j=0;j<G;j++){
            res[1400+j]=g[j].count;res[1500+j]=g[j].wt;res[1600+j]=g[j].peak;res[1700+j]=g[j].block;res[1800+j]=pool[j].peak;res[1900+j]=pool[j].cap;
        }
        for(int j=0;j<51;j++){mark(j);res[3520+j]=highOcc[j];}
        for(int r=0;r<13;r++)res[3445]+=g[140+r].wt+g[23+r].wt;
        return lines;
    }
};
extern "C" __declspec(dllexport) int sim5(const double *s,const double *param,const double *arc,const double *width,
    uint64_t seed,double *result,double *log,const double *ex,const double *geo,const double *ready,const double *cfg){
    auto m=make_unique<Model>();
    m->cfg=cfg;m->S=s;m->param=param;m->arc=arc;m->width=width;m->res=result;m->seed=seed;m->log=log;
    m->ex=ex;m->geo=geo;m->ready=ready;return m->run();
}

