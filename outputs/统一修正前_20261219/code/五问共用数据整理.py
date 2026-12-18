"""Bailey Hall｜只整理题面，原图人工读数位于各表构造函数内。"""
import csv, hashlib, json, math, sys, platform
from pathlib import Path
from importlib.metadata import version
from collections import Counter, defaultdict
import numpy as np
from pypdf import PdfReader
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "题目/CMCM_2026_Bail(ey)ing_Out.pdf"
OUT = ROOT / "outputs/五问共用准备"
FIG = ROOT / "figures/五问共用准备"
SHA = "074b3a784bf53df50f01b2968c290ea568a1e71ab1ceb8fd7568ccd18e7380d7"
FT = 0.3048
SIZES = {4:(952,805),5:(617,801),6:(8479,7660),7:(10928,8302)}
# 直接使用内嵌位图，跳过 PDF 顶层遮盖门位的箭头。座位图使用归一化宽度。
W = {4:952,5:617,6:1771,7:1800}

def write(name, fields, rows):
    with (OUT / (name+".csv")).open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(fields.split())
        for row in rows:
            if len(row)!=len(fields.split()):
                raise ValueError((name,row))
            writer.writerow(row)

def read_pdf():
    if hashlib.sha256(PDF.read_bytes()).hexdigest()!=SHA:
        raise ValueError("题面已变，必须重新核对原图读数。")
    pdf=PdfReader(PDF)
    assert len(pdf.pages)==7
    pages={}; rows=[]
    for p in (4,5,6,7):
        # 已核对文件哈希，逐页读取，限制仅对该 PDF 放宽。
        old=Image.MAX_IMAGE_PIXELS
        try:
            Image.MAX_IMAGE_PIXELS=100000000
            im=pdf.pages[p-1].images[0].image
            assert im.size==SIZES[p]
            im.load()
            if p>5:
                im.thumbnail((W[p],2000))
        finally:
            Image.MAX_IMAGE_PIXELS=old
        w,h=SIZES[p]
        assert im.width==W[p] and abs(im.height-h*W[p]/w)<1
        rows.append([p,w,h,W[p],round(h*W[p]/w,2),pdf.pages[p-1].rotation,
                     "北上，原图像素" if p<6 else "舞台在下，按宽等比归一，配准时转180度"])
        pages[p]=im.convert("L")
    write("01_原图索引","页码 内嵌宽px 内嵌高px 读图宽 读图高 PDF旋转度 方向",rows)
    return pages

# 标注段取座排两端，微弧形中区只作独立近似校验。
DIM=[
 (6,"夹层西侧100段",14,0,1484,1164,1484,1382,"标定"),
 (6,"夹层东侧100段",14,0,367,1164,367,1382,"标定"),
 (6,"池座中区D排",27,0,717,1080,1136,1080,"弦长对照"),
 (7,"楼座东侧BBB排",36,4,145,823,145,1275,"标定"),
 (7,"楼座西侧BBB排",36,4,1446,823,1446,1275,"标定"),
 (7,"楼座东侧AAA排",36,2,182,823,182,1273,"长度对照")]
# 原图平面点对，p6/7 坐标在前，p4/5 坐标在后。每个点均以左上角为原点。
MATCH={
 4:[("东池座墙端",412,1384,571,178),("西池座墙端",1437,1384,317,178),
    ("东侧中段连接",420,769,569,331),("西侧中段连接",1430,769,319,331),
    ("东池座中区边",717,535,496,390),("西池座中区边",1136,535,392,390),
    ("东侧近舞台厅门",108,1130,644,241),("西侧近舞台厅门",1744,1130,245,241),
    ("东弧厅门",125,702,638,345),("西弧厅门",1721,702,250,345),
    ("中轴厅门",927,90,444,495)],
 5:[("东柱1",109,1258,514,260),("西柱1",1480,1258,84,260),
    ("东柱5",111,845,514,389),("西柱5",1481,845,84,389),
    ("南中东柱",747,160,315,604),("南中西柱",846,160,283,604),
    ("东弧柱",368,307,431,558),("西弧柱",1225,308,166,558)]}

def calibrate():
    scale={}; fit={}; q=[]; pairs=[]; refs=[]
    for page in (4,5):
        rows=[r for r in DIM if r[0]==page+2]
        k=np.median([(ft+inch/12)*FT/math.hypot(u-x,v-y) for _,_,ft,inch,x,y,u,v,role in rows if role=="标定"])
        for p,name,ft,inch,x,y,u,v,role in rows:
            d=math.hypot(u-x,v-y); m=(ft+inch/12)*FT
            refs.append([p,name,ft,inch,x,y,u,v,d,round(m,5),round(k*d,5),round(100*(k*d/m-1),3),role])
        xy=np.array([r[1:] for r in MATCH[page]],float)
        a,b=xy[:,:2],xy[:,2:]
        def align(a,b):
            ac=a-a.mean(0); bc=b-b.mean(0)
            s=(ac*bc).sum()/(ac**2).sum()
            return s,b.mean(0)-s*a.mean(0)
        s,t=align(a,b)
        assert s<0
        scale[page]=k/-s
        fit[page]=(s,t)
        residual=np.linalg.norm(s*a+t-b,axis=1)
        leave=[]
        for j,(r,e) in enumerate(zip(MATCH[page],residual)):
            sj,tj=align(np.delete(a,j,0),np.delete(b,j,0))
            leave.append(-k/sj)
            pairs.append([page+2,page,*r,round(e,3),round(e*scale[page],3),round(-k/sj,7)])
        q.append([page,page+2,round(k,8),round(s,8),*np.round(t,4),round(scale[page],7),
                  round(np.mean(residual**2)**.5*scale[page],3),round(max(residual)*scale[page],3),
                  round(min(leave),7),round(max(leave),7)])
    write("02_标尺读数","页码 对象 英尺 英寸 x1 y1 x2 y2 归一长度 标注m 反算m 差异百分数 用途",refs)
    write("03_图间控制点","座位页 平面页 对应物 座位x 座位y 平面x 平面y 残差px 残差m 剔除此点后米每像素",pairs)
    write("04_楼层标定","平面页 座位页 座位图米每单位 有符号倍率 平移x 平移y 米每像素 配准RMSE米 最大残差米 留一最小比例 留一最大比例",q)
    return scale,fit

def seats(fit):
    widths={6:[38,634,306,32],7:[0,164,132,20]}
    write("05_座椅规格","页码 宽in 宽m 椅子数",[[p,i,round(i*.0254,4),n] for p,row in widths.items() for i,n in enumerate(row,19)])
    assert [sum(r) for r in widths.values()]==[1010,316]
    # 第6页逐排数椅图符，朝向与p4相反，奇号为图中右侧（西），A排有跳号。
    labels="ABCDEFGHJKLMNPQRSTU"
    west=[6,8,8]+[9]*8+[0,7,7,6,5,3,1,0]
    ctr=[13,14,14]+[16]*13+[14,12,11]
    east=[5,6,6]+[9]*8+[0,7,7,6,5,3,1,0]
    rowdata=[[l,w,c,e,w+c+e] for l,w,c,e in zip(labels,west,ctr,east,strict=True)]
    write("06_池座逐排复核","排号 西侧奇号 中区 东侧偶号 实体椅合计",rowdata)
    orch=sum(r[-1] for r in rowdata)
    assert orch==527
    write("07_分区人数","分区ID 中文名 题设容量 实体椅 轮椅位约定 实体椅依据",[
        ["O","池座",527,orch,0,"第6页逐排数图符，与第3页容量核对"],
        ["M","夹层",486,1010-orch,3,"一楼图签减池座，分区差额为推算"],
        ["B","楼座",316,316,0,"第7页图签"]])
    wc=[]
    for i,x in enumerate([956,900,None],1):
        if x is None:
            wc.append(["WC3","M","分区差额推算",None,None,None,None,"具体位置未知，禁止用其他点或零值替代"])
        else:
            u,v=fit[4][0]*np.array([x,180])+fit[4][1]
            wc.append([f"WC{i}","M","图符及场馆资料",x,180,round(u,1),round(v,1),"DD/EE排中央平台，配准近似位置"])
    write("08_轮椅位","编号 分区ID 状态 第6页x 第6页y 第4页x 第4页y 说明",wc)
    write("09_人员口径","情景 T_walk人数 T_aud人数 基准管理员 T_all基准人数 判定",[
        ["音乐会日常",1326,1329,6,None,"不适用"],["音乐会紧急",1326,1329,6,1335,"T_all < 180 s"],
        ["课堂紧急",1326,1329,0,1329,"T_all < 180 s"]])
    write("10_原始单位换算","页码 量名 原数值 原单位 公制值 公制单位 说明",[
        [4,"首层总建筑面积",18602,"ft²",round(18602*FT**2,4),"m²","不能直接用作可通行面积"],
        [5,"二层总建筑面积",7107,"ft²",round(7107*FT**2,4),"m²","不能直接用作可通行面积"],
        [6,"池座典型排距",34,"in",.8636,"m","2 ft 10 in，非排间净宽"],
        [6,"夹层侧过道典型图注",48,"in",1.2192,"m","4 ft，局部值"],
        [6,"夹层弧段过道典型图注",53,"in",1.3462,"m","4 ft 5 in，局部值"],
        [6,"池座局部木地板坡度",1,"in/12 in",round(1/12,6),"比值","仅限图注范围"]])
    return wc

# 量图端点依原始图像像素记录，按西侧北端经南端到东侧北端排序。
def geometry(scale):
    items=[]; lines=[]; links=[]
    def group(prefix,kind,p,ab,segments,mode="图估"):
        for i,seg in enumerate(segments,1):
            key=prefix+str(i)
            x,y,u,v=seg
            center=((x+u)/2,(y+v)/2)
            d=math.hypot(x-u,y-v)
            a,b=(ab if isinstance(ab,tuple) else ab[i-1])
            tag="候选" if key in {"H1","H9"} else mode
            items.append([key,kind,p,a,b,x,y,u,v,*center,round(d,2),round(d*scale[p],2),
                          round(2*scale[p],2),tag])
            if prefix not in ("C","W","K","R"):
                links.append([key,a,b,"室内至室外" if prefix in ("E","P") else "室外" if prefix in ("X","Y") else "室内",tag])
    group("A","池座至夹层开口",4,("O","M"),[
        (318,179,318,194),(319,323,321,339),(378,415,393,422),
        (495,422,510,415),(567,339,569,323),(570,194,570,179)])
    group("H","常规厅门",4,("M","C"),[
        (254,161,254,172),(253,235,253,248),(257,338,260,352),
        (353,470,366,476),(439,495,453,495),(521,476,534,470),
        (628,352,631,338),(635,248,635,235),(634,172,634,161)])
    group("F","环廊至门厅",4,("C","F"),[(394,544,413,544),(434,544,454,544),(475,544,494,544)])
    group("E","门厅外门",4,("F","PL"),[(351,627,375,627),(391,627,415,627),(432,627,456,627),(472,627,496,627),(512,627,536,627)])
    group("P","柱廊侧门",4,[("C","PW")]*2+[("C","PE")]*2,
          [(204,234,204,249),(232,416,242,430),(646,430,656,416),(684,249,684,234)])
    group("D","门厅侧楼梯入口",5,[("B","SW"),("B","SE")],[(154,580,168,591),(430,591,444,580)])
    group("N","舞台侧楼梯入口",5,[("B","NW"),("B","NE")],[(66,235,78,235),(520,235,532,235)])
    group("R","门厅侧双通道梯段总投影宽",5,("",""),[(175,594,157,626),(421,594,440,626)],"含中间分隔")
    group("K","舞台侧单梯段投影宽",5,("",""),[(40,219,40,234),(557,219,557,234)],"仅图示单段")
    group("X","室外主台阶",4,("PL","ST"),[(326,690,563,690)])
    group("Y","柱廊窄梯",4,[("PW","ST"),("PE","ST")],[(165,448,182,476),(658,480,678,456)])
    group("C","环廊局部截面",4,("",""),[(209,276,242,276),(254,400,280,384),(444,505,444,537),(608,384,634,400),(646,276,679,276)],"截面抽查")
    group("W","柱廊墙至柱内边",4,("",""),[(177,262,199,262),(689,262,711,262)],"局部截面")
    for suffix,node in zip("12",["NW","NE"]):
        items.append(["Z"+suffix,"舞台侧最终外出口",None,node,"OUT"+suffix]+[None]*9+["仅知连接，门洞未定位"])
        links.append(["Z"+suffix,node,"OUT"+suffix,"室内至室外","第3页给出直达室外，门位未知"])
    links += [["L1","SW","J1","跨层","西梯至一楼南端"],["L2","SE","J2","跨层","东梯至一楼南端"],
              ["J1","J1","C","室内","南端汇流区，按图示接环廊"],["J2","J2","C","室内","南端汇流区，按图示接环廊"],
              ["ADA","F","LIFT","无障碍","仅普通散场备选，后续外门位置未核实"]]
    write("11_门洞与截面","ID 类别 图页 起区 终区 x1 y1 x2 y2 中点x 中点y 图距px 投影宽估计m 两端各偏1px最大变化m 证据",items)
    write("12_空间连接","ID 起区 终区 边界类型 备注",links)
    names=dict(O="池座",M="夹层",B="楼座",C="环廊",F="门厅",SW="西南楼梯",SE="东南楼梯",NW="舞台西侧梯",NE="舞台东侧梯",
               J1="西南汇流区",J2="东南汇流区",PL="主台阶上平台",PW="西柱廊",PE="东柱廊",ST="街道层",
               OUT1="舞台西侧室外",OUT2="舞台东侧室外",LIFT="门厅西侧电梯")
    write("13_区域字典","ID 区域",names.items())
    assert set(names)=={k for r in links for k in r[1:3]}
    def line(key,page,pts,note):
        for i,((x,y),(u,v)) in enumerate(zip(pts,pts[1:]),1):
            lines.append([key,page,i,x,y,u,v,round(math.hypot(x-u,y-v)*scale[page],3),note])
    line("环廊西至东",4,[(225,167),(225,241),(225,310),(230,347),(248,400),(265,424),(296,462),(329,485),(365,498),(399,514),(444,519),(489,514),(523,498),(559,485),(592,462),(623,424),(640,400),(658,347),(663,310),(663,241),(663,167)],"环廊中部折线，非个人行程")
    line("门厅南北",4,[(444,544),(444,627)],"门厅中央纵向跨度")
    line("室外主台阶",4,[(444,659),(444,735)],"仅可见踏步水平投影")
    line("西侧窄梯",4,[(205,439),(174,458)],"仅可见踏步水平投影")
    line("东侧窄梯",4,[(664,470),(692,493)],"仅可见踏步水平投影")
    line("西柱廊",4,[(190,241),(190,311),(195,353),(209,398),(222,430)],"柱廊侧向参考折线")
    line("东柱廊",4,[(698,241),(698,311),(693,353),(679,398),(666,430)],"柱廊侧向参考折线")
    line("门厅西梯",5,[(165,607),(203,627)],"仅一段图示投影，不叠加上下层重复部分")
    line("门厅东梯",5,[(433,607),(395,627)],"仅一段图示投影，不叠加上下层重复部分")
    line("舞台西梯",5,[(48,226),(29,226),(20,218),(20,195)],"图示转折，不含未知下部")
    line("舞台东梯",5,[(549,226),(568,226),(578,218),(578,195)],"图示转折，不含未知下部")
    line("池座中区西过道",4,[(389,220),(385,252),(385,388),(390,411)],"过道中线投影")
    line("池座中区东过道",4,[(499,220),(503,252),(503,388),(498,411)],"过道中线投影")
    line("二楼外围中线",5,[(73,242),(73,390),(81,444),(104,503),(133,546),(166,579),(209,601),(255,613),(299,616),(343,613),(389,601),(432,579),(465,546),(494,503),(517,444),(525,390),(525,242)],"外围通路中部折线")
    write("14_平面分段","名称 图页 段号 x1 y1 x2 y2 水平投影m 说明",lines)
    sums=defaultdict(float)
    for r in lines:sums[r[0]]+=r[-2]
    write("15_平面长度","名称 图页 合计投影m 说明",[[r[0],r[1],round(sums[r[0]],2),r[-1]] for r in lines if r[2]==1])
    write("16_边界及缺口","路径 离楼位置 离楼后核查 证据限制",[
        ["经门厅","E1–E5","上平台、主台阶至地面","台阶高差与实际有效宽度未知"],
        ["经西柱廊","P1、P2","西柱廊平台与Y1至街道","柱间净宽、梯段高差未核实"],
        ["经东柱廊","P3、P4","东柱廊平台与Y2至街道","柱间净宽、梯段高差未核实"],
        ["楼座经门厅侧楼梯","在一楼最终外门计时","按实际离楼分支","D1、D2仅为楼梯入口"],
        ["楼座经舞台侧楼梯","Z1、Z2待定位","室外去向待核实","N1、N2不是外门，不推断街道位置"],
        ["门厅西侧电梯","下层外门待核实","普通散场无障碍路径","紧急禁用，未获得完整路径"]])
    # 外圈柱不是配准用的内圈柱。两页各自量取横向柱距，不用于反向调标尺。
    checks=[]
    for label,x1,x2,y1,u1,u2,y2 in [
        ("北侧第一对外围柱",171,717,221,26,572,307),
        ("进入弧段前外围柱",171,717,303,26,572,389),
        ("外弧首对外围柱",174,714,343,29,569,429)]:
        a=(x2-x1)*scale[4];b=(u2-u1)*scale[5]
        checks.append([label,x1,x2,y1,u1,u2,y2,round(a,2),round(b,2),round(200*abs(a-b)/(a+b),2)])
    write("17_跨层复核","参考点 一楼西x 一楼东x 一楼y 二楼西x 二楼东x 二楼y 首层跨度m 二层跨度m 相对均值差百分数",checks)
    # 仅用来描述门位沿环廊的先后关系。投影偏距不是可行走路径。
    route=[r for r in lines if r[0]=="环廊西至东"]
    alignment=[]
    for row in items:
        if row[0][0] not in "HPF": continue
        pt=np.array(row[9:11]); candidates=[];total=0
        for seg in route:
            start=np.array(seg[3:5]); delta=np.array(seg[5:7])-start
            t=np.clip((pt-start)@delta/(delta@delta),0,1)
            dist=np.linalg.norm(pt-start-t*delta)*scale[4]
            candidates.append((dist,total+t*seg[7],seg[2]))
            total+=seg[7]
        d,pos,j=min(candidates)
        alignment.append([row[0],j,round(pos,2),round(d,2),row[-1]])
    write("18_环廊门位顺序","ID 参考段号 自西北端累计投影m 垂直或端点偏距m 证据",sorted(alignment,key=lambda r:r[2]))
    return items,lines

COLORS={"A":"#27669B","H":"#147A75","E":"#C04F25","F":"#71569B","P":"#C04F25",
        "N":"#315A87","D":"#315A87","X":"#93651F","Y":"#93651F"}
def draw(pages,items,wc,scale):
    plt.rcParams.update({"font.family":"Times New Roman","pdf.fonttype":42,"axes.unicode_minus":False})
    fig,axes=plt.subplots(1,2,figsize=(13,8.2))
    fig.subplots_adjust(left=.015,right=.985,top=.925,bottom=.13,wspace=.015)
    offsets={"A1":(34,8),"A6":(-34,8),"A2":(30,-18),"A5":(-30,-18),"A3":(-30,-24),"A4":(30,-24),
      "H1":(-25,-40),"H9":(25,-40),"H2":(28,-24),"H8":(-28,-24),"H3":(18,35),"H7":(-18,35),
      "H4":(-28,-33),"H6":(28,-33),"H5":(-48,-17),"P1":(-58,-10),"P4":(58,-10),"P2":(-52,-25),"P3":(52,-25),
      "Y1":(-39,33),"Y2":(39,33),"X1":(0,70),"D1":(-45,48),"D2":(45,48),"N1":(0,-53),"N2":(0,-53)}
    for ax,p in zip(axes,(4,5)):
        ax.imshow(pages[p],cmap="gray",vmin=-108,vmax=255,interpolation="nearest")
        ax.set(xlim=(45,843) if p==4 else (-35,633),ylim=(812,0) if p==4 else (807,0))
        ax.axis("off")
        ax.set_title(("01   First floor   /   Orchestra and mezzanine" if p==4 else "02   Second floor   /   Balcony"),loc="left",fontsize=14,color="#183B56",fontweight="bold")
        for r in items:
            key=r[0]; k=key[0]
            if r[2]!=p or k not in COLORS: continue
            x,y,u,v,cx,cy=r[5:11];color=COLORS[k]
            ax.plot([x,u],[y,v],color=color,lw=2.4,solid_capstyle="round")
            dx,dy=offsets.get(key,(0,44 if k=="E" else 33))
            if k=="F": dx=(int(key[1])-2)*10
            ax.annotate(key+("?" if r[-1]=="候选" else ""),(cx,cy),xytext=(cx+dx,cy+dy),
                fontsize=9,color="white",ha="center",va="center",fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.2",fc=color,ec="white",lw=.7),
                arrowprops=dict(arrowstyle="-",lw=.9,color=color,shrinkA=0,shrinkB=0))
        if p==4:
            for r in wc[:2]:
                ax.scatter(r[5],r[6],marker="o",s=24,color="#A03D6D",edgecolor="white",lw=.6,zorder=4)
            ax.annotate("2 wheelchair spaces",(444,474),xytext=(444,441),ha="center",color="#8A2358",fontsize=9,
                         bbox=dict(fc="white",ec="none",pad=1),arrowprops=dict(arrowstyle="-",color="#8A2358"))
        if p==5:
            ax.text(299,406,"N1 and N2 are stair entrances.",ha="center",color="#244C6A",fontsize=12,fontweight="bold")
            ax.text(299,434,"The final exterior doors are not shown.",ha="center",color="#486577",fontsize=11)
        x=133 if p==4 else 16; y=767 if p==4 else 718
        ax.plot([x,x+5/scale[p]],[y,y],lw=1.7,color="#183B56")
        ax.text(x,y-10,"Approx. 5 m",fontsize=9,color="#183B56")
    legend=[Line2D([],[],color=COLORS[k],lw=4,label=l) for k,l in zip("AHFENX",[
        "A  Orchestra passages","H  Auditorium doors","F  Foyer doors",
        "E / P  Exterior doors","D / N  Stair entrances","X / Y  Outdoor stairs"])]
    fig.legend(handles=legend,loc="lower center",ncol=6,frameon=False,bbox_to_anchor=(.5,.066),
               fontsize=10.5,handlelength=1.7,columnspacing=1.45,handletextpad=.55)
    fig.text(.5,.046,"North is up. A question mark indicates a possible door location. The third wheelchair space has not been located.",ha="center",color="#4C626E",fontsize=10)
    fig.text(.5,.022,"Floor plans from the problem statement, pp. 4–5. Labels follow the study’s numbering system. Colored lines show estimated opening widths.",ha="center",color="#4C626E",fontsize=10)
    for fmt in ("pdf","png"):
        fig.savefig(FIG/("楼层与门洞核对."+fmt),dpi=180)
    plt.close(fig)

def main():
    OUT.mkdir(exist_ok=True,parents=True); FIG.mkdir(exist_ok=True,parents=True)
    pages=read_pdf()
    scale,fit=calibrate()
    wc=seats(fit)
    items,lines=geometry(scale)
    assert Counter(r[0][0] for r in items)==dict(A=6,H=9,F=3,E=5,P=4,D=2,N=2,R=2,K=2,X=1,Y=2,C=5,W=2,Z=2)
    assert len(set(r[0] for r in items))==len(items)
    draw(pages,items,wc,scale)
    report=dict(口径="v1.2",题面=PDF.name,sha256=SHA,Python=platform.python_version(),
                环境包={n:version(n) for n in ("pypdf","numpy","pillow","matplotlib")},
                平面米每像素=scale,总椅数=1326,参加者=1329,音乐会基准全员=1335,
                记录行数={f.stem:len(f.read_text(encoding="utf-8-sig").splitlines())-1 for f in sorted(OUT.glob("[0-9][0-9]_*.csv"))})
    (OUT/"核验摘要.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=="__main__": main()
