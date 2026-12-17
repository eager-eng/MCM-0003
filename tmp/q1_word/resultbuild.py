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
fonts(h.add_run('计算结果与结论     v1.2'),9,'526678');fonts(h.add_run('\t'),9);field(h,'PAGE')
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
 for k in ('top','bottom','left','right'):tag(mar,'w:'+k,type='dxa',w=(47 if pg in (1,5,6) else 70) if k in ['top','bottom'] else 94)
 for c,width in zip(t.columns,widths):c.width=Inches(6.50*width/100)
 numcols=list(range(1,len(widths)))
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
body=(base/'results.txt').read_text(encoding='utf-8')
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
  elif s in ('I1','I2'):
   p=d.add_paragraph();p.alignment=Align.CENTER
   p.paragraph_format.keep_with_next=True;p.paragraph_format.space_after=Pt(2)
   pic=p.add_run().add_picture(str(next((root/'figures/问题一计算结果').glob('图'+s[1]+'*.png'))),width=Inches(6.45))
   pic._inline.docPr.set('descr','正常散场模拟结果，详见下方图注')
  elif s[:2] in ['C ','N ']:
   p=d.add_paragraph(style='Caption');p.paragraph_format.space_before=Pt(4);p.paragraph_format.keep_with_next=False
   words(p,s[2:],10,'405868')
  else:
   p=d.add_paragraph();p.paragraph_format.alignment=Align.JUSTIFY
   if i and chunk.splitlines()[i-1].strip()=='%':p.paragraph_format.space_before=Pt(6)
   words(p,s)

d.core_properties.title='问题一计算结果与结论'
d.save(root/'reports/问题一计算结果.docx')
md=[];istable=False
for line in body.splitlines():
 if line=='~':continue
 if line.startswith('T '):md+=['# '+line[2:]]
 elif line.startswith('K '):md+=[line[2:]]
 elif line.startswith('#'):md+=['#'+line]
 elif line.startswith('@'):istable=True
 elif line=='%':md+=['']
 elif line.startswith('~e '):md+=['$$'+line[3:]+'$$']
 elif line.startswith('I'):
  md+=['![图'+line[1]+'](../'+next((root/'figures/问题一计算结果').glob('图'+line[1]+'*.png')).relative_to(root).as_posix()+')']
 elif line[:2] in ('C ','N '):md+=['> '+line[2:]]
 elif '|' in line:
  md+=['|'+line+'|']
  if istable:md+=['|---|'+'---:|'*line.count('|')];istable=False
  continue
 else:md+=[line]
 md+=['']
(root/'reports/问题一计算结果.md').write_text(chr(10).join(md),encoding='utf8')
