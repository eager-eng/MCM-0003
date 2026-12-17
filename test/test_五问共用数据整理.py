"""在项目根目录运行 python -m pytest -q test/test_五问共用数据整理.py"""
import csv
from pathlib import Path
from collections import Counter, defaultdict
from math import hypot
import json
import sys
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
DIR=ROOT/"outputs/五问共用准备"
sys.path.insert(0,str(ROOT/"code"))
from 共用空间读取 import load_space
sys.path.pop(0)

def rows(n):
    path,=DIR.glob(f"{n:02d}_*.csv")
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))

def test_files():
    log=json.loads((DIR/"核验摘要.json").read_text(encoding="utf8"))
    assert log["口径"]=="v1.2"
    for i in range(1,19):
        r=rows(i)
        assert r and all(None not in x and None not in x.values() for x in r)
    assert len(PdfReader(ROOT/"figures/五问共用准备/楼层与门洞核对.pdf").pages)==1

def test_people():
    assert sum(int(r["椅子数"]) for r in rows(5))==1326
    assert sum(int(r["实体椅合计"]) for r in rows(6))==527
    assert [int(r["题设容量"]) for r in rows(7)]==[527,486,316]
    assert all(int(r["实体椅"])+int(r["轮椅位约定"])==int(r["题设容量"]) for r in rows(7))
    assert len(rows(8))==3 and sum(bool(r["第4页x"]) for r in rows(8))==2
    assert [r["T_all基准人数"] for r in rows(9)]==["","1335","1329"]
    assert all(int(r["T_walk人数"])+3==int(r["T_aud人数"])==1329 for r in rows(9))

def test_scale():
    assert len(rows(3))==19
    for r in rows(2):
        assert abs((int(r["英尺"])*12+int(r["英寸"]))*0.0254-float(r["标注m"]))<1e-6
        assert abs(float(r["差异百分数"]))<1
    assert max(float(r["相对均值差百分数"]) for r in rows(17))<3
    for r in rows(4):
        assert abs(float(r["座位图米每单位"])/-float(r["有符号倍率"])-float(r["米每像素"]))<1e-6

def test_sections():
    s={r["平面页"]:float(r["米每像素"]) for r in rows(4)}
    data=rows(11)
    assert len({r["ID"] for r in data})==len(data)==47
    assert Counter(r["ID"][0] for r in data)==dict(A=6,H=9,F=3,E=5,P=4,D=2,N=2,R=2,K=2,X=1,Y=2,C=5,W=2,Z=2)
    for r in data:
        if r["ID"].startswith("Z"):
            assert not r["投影宽估计m"] and not r["中点x"]
            continue
        dx,dy=(int(r[k+"2"])-int(r[k+"1"]) for k in "xy")
        assert abs(hypot(dx,dy)*s[r["图页"]]-float(r["投影宽估计m"]))<.0051
    assert {r["ID"] for r in data if r["证据"]=="候选"}=={"H1","H9"}

def test_links():
    zones,links=load_space()
    connections=links.values()
    assert len(connections)==len({r["ID"] for r in connections})==41
    graph=defaultdict(set)
    for r in connections:
        assert r["起区"] in zones and r["终区"] in zones
        if r["边界类型"]=="室内至室外":
            assert r["ID"][0] in "EPZ"
        if r["备注"]!="候选" and r["ID"]!="ADA":
            graph[r["起区"]].add(r["终区"])
    for start in ("O","M","B"):
        reached={start}
        for _ in zones:
            reached |= {b for a in reached for b in graph[a]}
        assert {"PW","PE","PL","ST"}<=reached
        assert ("OUT1" in reached)==(start=="B")

def test_separate_zone_and_link_ids():
    zones,links=load_space()
    assert len(zones)==18 and len(links)==41
    for key,name in (("J1","西南汇流区"),("J2","东南汇流区")):
        assert zones[key]["区域"]==name
        assert (links[key]["起区"],links[key]["终区"])==(key,"C")
    assert sum(r["起区"]=="F" and r["终区"]=="PL" for r in links.values())==5

def test_q1_evidence_limits():
    wc={r["编号"]:r for r in rows(8)}
    assert all(wc["WC3"][k]=="" for k in ("第6页x","第6页y","第4页x","第4页y"))
    _,links=load_space()
    assert links["ADA"]["终区"]=="LIFT"
    assert not any(r["起区"]=="LIFT" for r in links.values())
    for key in ("Z1","Z2"):
        assert "门位未知" in links[key]["备注"]
    assert {k for k,r in links.items() if r["备注"]=="候选"}=={"H1","H9"}
    normal,=[r for r in rows(9) if r["情景"]=="音乐会日常"]
    assert (normal["T_walk人数"],normal["T_aud人数"],normal["T_all基准人数"])==("1326","1329","")

def test_lengths():
    sums=defaultdict(float)
    for r in rows(14):
        sums[r["名称"]]+=float(r["水平投影m"])
    for r in rows(15):
        assert abs(sums[r["名称"]]-float(r["合计投影m"]))<=.0051
    doors=rows(18)
    assert {r["ID"] for r in doors}=={r["ID"] for r in rows(11) if r["ID"][0] in "HPF"}
    assert all(0<=float(r["自西北端累计投影m"])<=sums["环廊西至东"]+.005 for r in doors)
