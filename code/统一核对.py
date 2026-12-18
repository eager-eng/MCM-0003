from pathlib import Path
import os,sys,json,hashlib,re
import pandas as pd,numpy as np
from urllib.parse import unquote
os.chdir(Path(__file__).resolve().parents[1])
def read(i,n):return pd.read_csv(f'outputs/问题{i}计算结果/{n}.csv')
seats=pd.read_csv('outputs/问题一准备/步行席位.csv').query("zone=='O'")
assert len(seats)==527 and seats.l1.nunique()==19 and (seats.l2==0).all()
for f in Path('code').glob('q*.cpp'):assert 'double y=S[i*11+5]' in f.read_text('utf8')


o=Path('outputs/问题四计算结果')
q=read('四','逐场索引')
print(q.groupby(['group','arm']).size(),flush=True)
rows=[]
for r in q.query("arm=='O'").itertuples():
 i='二' if r.group=='A' else '三'
 x=np.load(f'outputs/问题{i}计算结果/明细/{r.case}.npz')['exits']
 y=np.load(o/'逐场'/r.file)
 z=x[:,:1329]
 diff=np.abs(y[:,:4]-np.column_stack([x.max(1),(x>=180).sum(1),z.max(1),(z>=180).sum(1)])).max(0)
 rows.append([r.group,r.case,len(x),*diff])
 if len(rows)==1:print(rows,flush=True)
d=pd.DataFrame(rows,columns='group case n T R aud Ra'.split())
d.to_csv('outputs/统一逐场核对.csv',index=False,encoding='utf-8-sig')
print(d.max(),abs(read('一','全体条件逐场').Taud_cond-read('四','日常').base).max())
old=pd.read_csv('outputs/统一修正前_20261219/问题四计算结果/排距修正/正式配对.csv')
print(old.shape,old.equals(read('四','正式配对')))

assert len(d)==118 and d.n.sum()==236000 and d.iloc[:,3:].eq(0).all().all()
assert old.equals(read('四','正式配对'))
assert np.array_equal(read('一','全体条件逐场').Taud_cond,read('四','日常').base)
assert len(read('一','全体条件逐场'))==500
assert read('二','情景汇总').pass_count.sum()==read('三','情景').pass180.sum()==read('四','正式配对').pass180.sum()==0
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
for j,(i,v,steps) in enumerate(zip('一二三四',['1.5','1.2','1.3','1.3'],['.py all 核验.py 跨问复核.py 图表.py','求解.py 核验.py 补验.py 敏感性.py 图表.py','.py 实验.py 汇总.py 图表.py','筛选.py train 统计.py 补验.py 核验.py 排距.py 敏感性.py 机制.py 重点.py 图表.py']),1):
 base='问题'+i
 dest=Path('outputs')/(base+'计算结果')
 f=dest/'复现.json'
 data=json.loads(f.read_text('utf8')) if j==1 else {}
 paths=[*Path('code').glob(f'q{j}*.cpp'),*Path('code').glob(base+'*.py'),*Path('code').glob('统一*.py'),*Path('test').glob('test_'+base+'.py'),*dest.glob('*.csv'),*Path('figures',dest.name).glob('*.pdf'),*Path('reports').glob(base+'计算结果.md'),Path('outputs/问题一准备/步行席位.csv')]
 data.update(version=v if j!=1 else sys.version,result_version=v,python=sys.executable,python_version=sys.version,coordinate='l1',order=[f'code/{base}'+x for x in steps.replace(' all','@all').replace(' train','@train').split()] + ['code/统一结果.py','code/统一核对.py'],files={str(p):sha(p) for p in paths})
 data['order']=[x.replace('@',' ') for x in data['order']]
 f.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
for p in [*Path('reports').glob('问题?计算结果.md'),*Path('reports').glob('问题?建模与求解方案.md'),Path('reports/统一修正报告.md')]:
 for url in re.findall(r'\]\(([^)]+)\)',p.read_text('utf8')):
    if url.startswith(('.','问题','统一','建模','五问')) and not (p.parent/unquote(url.split('#')[0])).exists():print('MISSING',p,url)
print('passed')
