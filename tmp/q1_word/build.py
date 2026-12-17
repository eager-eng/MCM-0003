import re,sys,os,copy,zipfile
from pathlib import Path
root=Path.cwd()
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'eq'))
from latex2mathml.converter import convert
from lxml import etree as ET
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement as X
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align,WD_TAB_ALIGNMENT as Tab
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.opc.constants import RELATIONSHIP_TYPE as RT
transform=ET.XSLT(ET.parse('C:/Program Files/Microsoft Office/root/Office16/MML2OMML.XSL'))
d=Document()
sec=d.sections[0]; sec.page_width=Inches(8.5);sec.page_height=Inches(11)
sec.left_margin=sec.right_margin=sec.top_margin=sec.bottom_margin=Inches(1)
sec.header_distance=sec.footer_distance=Inches(.46)
for el in sec._sectPr.xpath('./w:docGrid'): el.getparent().remove(el)
def tag(p,name,**kw):
 x=X(name)
 for k,v in kw.items():x.set(qn('w:'+k),str(v))
 p.append(x);return x
def fonts(obj,size=12,color='161C21',bold=False,cn='宋体'):
 obj.font.name='Times New Roman'
 obj.font.size=Pt(size);obj.font.color.rgb=RGBColor.from_string(color)
 obj.font.bold=bold
 f=obj._element.get_or_add_rPr().rFonts
 for k in list(f.attrib):
  if 'theme' in k.lower(): del f.attrib[k]
 f.set(qn('w:eastAsia'),cn)
 return obj
for name,size,cn,bd in [('Normal',12,'宋体',False),('Title',18,'黑体',True),('Heading 1',15,'黑体',True),('Heading 2',13,'黑体',True),('Caption',10,'宋体',False)]:
 st=d.styles[name];fonts(st,size,'000000' if bd else '151B21',bd,cn)
 st.font.italic=False
 for el in st.element.xpath('./w:pPr/w:pBdr'):el.getparent().remove(el)
 pf=st.paragraph_format; pf.line_spacing=1.1;pf.space_after=Pt(6);pf.space_before=Pt(6 if bd else 0)
def field(p,name):
 z=tag(p._p,'w:fldSimple',instr=' '+name+' ');tag(tag(z,'w:r'),'w:t').text='1'
h=sec.header.paragraphs[0];h.style='Normal';h.paragraph_format.tab_stops.add_tab_stop(Inches(6.5),Tab.RIGHT)
fonts(h.add_run('BAILEY HALL     /     问题一'),9.5,'37617B',True,'微软雅黑')
fonts(h.add_run('\t音乐会正常散场时间预测'),9.5,'465F72')
h=sec.footer.paragraphs[0];h.style='Normal';h.paragraph_format.tab_stops.add_tab_stop(Inches(6.5),Tab.RIGHT)
fonts(h.add_run('建模与求解方案     v1.2'),9,'526678');fonts(h.add_run('\t'),9);field(h,'PAGE')
tex=[]
def math(p,s,display=False,sz=12):
 tex.append(s)
 s=re.sub(r'\\ln (\d+)',lambda m:r'\ln('+m[1]+')',s)
 s=s.replace(r'\widehat T',r'\widehat{T}').replace(r'\mathcal A',r'\mathcal{A}').replace(r'\mathcal V',r'\mathcal{V}').replace(r'\mathcal P',r'\mathcal{P}')
 for fn in ('min','max','inf','exp','ln'):
  s=s.replace('\\'+fn,'\\mathrm{'+fn+'}')
 s=s.replace(r'\mathrm{ln} ',r'\mathrm{ln}\,').replace(r'\in W}e_i',r'\in W}\,e_i').replace(r'\cup U}e_i',r'\cup U}\,e_i')
 xml=ET.fromstring(convert(s,display='block' if display else 'inline').encode('utf-8'))
 obj=transform(xml).getroot()
 if obj.tag==qn('m:oMathPara'):obj=obj.find(qn('m:oMath'))
 assert obj.tag==qn('m:oMath')
 for lim in list(obj.iter(qn('m:limUpp'))):
  if ''.join(lim.find(qn('m:lim')).itertext())=='^':
   acc=X('m:acc')
   tag(tag(acc,'m:accPr'),'m:chr').set(qn('m:val'),'\u0302')
   acc.append(lim.find(qn('m:e')))
   lim.getparent().replace(lim,acc)
 if s.count(r'\sum')==2:
  group=obj.find(qn('m:d'))
  prop=group.find(qn('m:dPr'))
  sep=prop.find(qn('m:sepChr'))
  if sep is not None and sep.get(qn('m:val'))=='+':
   prop.remove(sep)
   left,right=group.findall(qn('m:e'))
   tag(tag(left,'m:r'),'m:t').text='+'
   left.extend(list(right))
   group.remove(right)
  for opt in obj.iter(qn('m:limLoc')):opt.set(qn('m:val'),'undOvr')
 for r in obj.iter(qn('m:r')):
  rp=X('w:rPr')
  tag(rp,'w:rFonts',ascii='Cambria Math',hAnsi='Cambria Math',eastAsia='宋体')
  tag(rp,'w:sz',val=int(sz*2))
  r.insert(1 if r.find(qn('m:rPr')) is not None else 0,rp)
 vals=''.join(t.text or '' for t in obj.iter(qn('m:t')))
 if '\\' in vals:print('check',s,vals)
 p._p.append(obj)
def words(p,s,sz=12,color='171C20',bd=False,cn='宋体'):
 for i,chunk in enumerate(s.split('$')):
  if i%2:math(p,chunk,False,sz)
  elif chunk:fonts(p.add_run(chunk),sz,color,bd,cn)
def hyperlink(p,t,url,sz):
 link=tag(p._p,'w:hyperlink')
 link.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
 run=fonts(p.add_run(t),sz,'145C73')
 link.append(run._r)
def table(rows,widths,pg):
 t=d.add_table(rows=0,cols=len(widths));t.autofit=False
 pr=t._tbl.tblPr
 b=tag(pr,'w:tblBorders')
 for side in ('top','bottom','left','right','insideH','insideV'):tag(b,'w:'+side,val='single',sz='4',color='D3DDE2')
 mar=tag(pr,'w:tblCellMar')
 for k in ('top','bottom','left','right'):tag(mar,'w:'+k,type='dxa',w=(47 if pg==12 else 70) if k in ['top','bottom'] else 94)
 for c,width in zip(t.columns,widths):c.width=Inches(6.50*width/100)
 numcols=[i for i in range(len(widths)) if i>0 and all(re.match(r'^([0-9,\.]+|未做)( [ms])?$',r[i]) for r in rows[1:])]
 for j,entry in enumerate(rows):
  assert len(entry)==len(widths),entry
  ro=t.add_row();pr=ro._tr.get_or_add_trPr();tag(pr,'w:cantSplit')
  if not j:tag(pr,'w:tblHeader')
  for k,(cc,w,s) in enumerate(zip(ro.cells,widths,entry)):
   cc.width=Inches(w*.065);cc.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   p=cc.paragraphs[0];pf=p.paragraph_format;pf.space_after=pf.space_before=Pt(0)
   pf.line_spacing=1.03;pf.keep_with_next=(j==0)
   p.alignment=Align.RIGHT if k in numcols else Align.LEFT
   shade='244963' if j==0 else ('F0F5F7' if j%2==0 else 'FFFFFF')
   ink='FFFFFF' if not j else '171F25'
   if s.startswith('#'):shade=s[1:];ink='FFFFFF'
   tag(cc._tc.get_or_add_tcPr(),'w:shd',fill=shade)
   words(p,s,10.5 if pg in (4,12,14,15,17) else 11,ink,j==0,'黑体' if j==0 else '宋体')
def eq(s,n):
 p=d.add_paragraph()
 pf=p.paragraph_format;pf.keep_together=True;pf.space_before=Pt(2);pf.space_after=Pt(7)
 pf.tab_stops.add_tab_stop(Inches(3.25),Tab.CENTER)
 pf.tab_stops.add_tab_stop(Inches(6.46),Tab.RIGHT)
 p.add_run('\t');math(p,s,True,13 if n in ('8','18','34') else 14)
 if n:fonts(p.add_run('\t('+n+')'),11,'344F66')
def newheading(s,level,first):
 p=d.add_heading(s,level);p.paragraph_format.space_before=Pt(0 if first else 9)
 if first:p.paragraph_format.page_break_before=True
 return p
body=(base/'body.txt').read_text(encoding='utf-8')
for pg,chunk in enumerate(body.split('\n~\n'),1):
 rows=[]
 for i,line in enumerate(chunk.strip().splitlines()):
  s=line.strip()
  if not s:continue
  if s.startswith('T '):
   p=d.add_paragraph(s[2:],'Title');p.paragraph_format.space_before=Pt(0)
  elif s.startswith('K '):
   p=d.add_paragraph();p.paragraph_format.tab_stops.add_tab_stop(Inches(6.5),Tab.RIGHT)
   words(p,re.sub('　{2,}','\t',s[2:],count=1),10.5,'31617A',True,'微软雅黑')
  elif s.startswith('# '):newheading(s[2:],1,i==0)
  elif s.startswith('## '):newheading(s[3:],2,i==0)
  elif s.startswith('='):
   n,t=s[1:].split(' ',1);eq(t,n)
  elif s.startswith('~e '):eq(s[3:],'')
  elif s.startswith('@'):
   widths=list(map(int,s[1:].split()));rows=[];assert sum(widths)==100
  elif s=='%':table(rows,widths,pg)
  elif '|' in s:rows.append(s.split('|'))
  elif s=='I':
   p=d.add_paragraph();p.alignment=Align.CENTER
   p.paragraph_format.keep_with_next=True;p.paragraph_format.space_after=Pt(2)
   pic=p.add_run().add_picture(str(root/'figures/五问共用准备/楼层与门洞核对.png'),width=Inches(5.80))
   pic._inline.docPr.set('descr','一楼七类出入口和两楼层的对照图。候选厅门与未定位外门用文字标明。')
  elif s[:2] in ['C ','N ']:
   p=d.add_paragraph(style='Caption');p.paragraph_format.space_before=Pt(4);p.paragraph_format.keep_with_next=False
   words(p,s[2:],10,'405868')
  else:
   p=d.add_paragraph();p.paragraph_format.alignment=Align.JUSTIFY
   if i and chunk.splitlines()[i-1].strip()=='%':p.paragraph_format.space_before=Pt(6)
   words(p,s)
newheading('参考文献与场馆资料',1,True)
refs=[l.split('|')[1].strip() for l in (root/'reports/问题一建模与求解方案.md').read_text(encoding='utf-8-sig').splitlines() if l.startswith('| ') and 'https://' in l]
assert len(refs)==14,len(refs)
for n,j in enumerate([0,8,9,7,5,6,2,4,3,10,11,1,12,13],1):
 p=d.add_paragraph();pf=p.paragraph_format;pf.line_spacing=1.05;pf.keep_together=True;pf.space_after=Pt(7)
 pf.left_indent=Inches(.34);pf.first_line_indent=Inches(-.34);pf.tab_stops.add_tab_stop(Inches(.34))
 words(p,'['+str(n)+']\t',10.5,'315E7A',True)
 s=refs[j];pos=0
 for m in re.finditer(r'\[([^\]]+)\]\(([^)]+)\)',s):
  words(p,s[pos:m.start()],10.5)
  hyperlink(p,m.group(1),m.group(2),10.5);pos=m.end()
 words(p,s[pos:]+'。',10.5)
p=d.add_paragraph();words(p,'场馆人数、原始图纸与分问要求采用赛题 Bail(ey)ing Out 第 1–7 页。门洞编号、测量端点及人员口径沿用本项目五问共用准备表 01–18。',10,'405868')
d.core_properties.title='Bailey Hall 音乐会正常散场时间预测'
d.core_properties.subject='问题一建模与求解方案 v1.2'
d.core_properties.author='建模小组'
out=root/'reports/问题一建模与求解方案.docx'
d.save(out)
print(out,len(tex))
(base/'eqs.txt').write_text('\n'.join(tex),encoding='utf-8')

