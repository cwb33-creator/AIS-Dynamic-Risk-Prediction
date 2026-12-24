from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from pathlib import Path
import csv,numpy as np,pypdfium2 as pdf
def read(n):return list(csv.DictReader(open(n+'.csv',encoding='utf-8-sig')))
ink='#173347';mut='#496377';blue='#3956A1';orange='#AC4614';teal='#00796C';lite='#EAF3F5';grid='#CDDCE2'
def txt(x,y,t,n=10,b=False,color=ink,align=0):
 c.setFillColor(HexColor(color));c.setFont('Helvetica-Bold' if b else 'Helvetica',n)
 [c.drawString,c.drawCentredString,c.drawRightString][align](x,y,str(t))
def line(x,y,u,v,color=grid,w=.65,dash=[]):
 c.setStrokeColor(HexColor(color));c.setLineWidth(w);c.setDash(dash);c.line(x,y,u,v);c.setDash([])
def box(x,y,w,h,col=lite):
 c.setFillColor(HexColor(col));c.rect(x,y,w,h,fill=1,stroke=0)
def mark(x,y,color):
 c.setFillColor(HexColor(color))
 if color==blue:c.rect(x-3.1,y-3.1,6.2,6.2,stroke=0,fill=1)
 else:c.circle(x,y,3.5,stroke=0,fill=1)
def ci(x0,x,x1,y,col):
 line(x0,y,x1,y,col,1.4)
 for a in [x0,x1]:line(a,y-3,a,y+3,col,1.2)
 mark(x,y,col)
def preview(f):
 doc=pdf.PdfDocument(f+'.pdf');doc[0].render(scale=1).to_pil().save(f+'.png')
A=read('Fig2_CI')
c=Canvas('Figure2_v4.pdf',pagesize=(650,785));c.setTitle('Figure 2 | Landmark discrimination')
txt(28,750,'FIGURE 2     /     POST HOC ANALYSIS',10,True,teal)
txt(28,715,'Discrimination at each ICU landmark',23,True)
txt(28,692,'Points show AUROC. Horizontal bars show pointwise 95% patient bootstrap confidence intervals.',11)
for x,label,col in [(34,'GCS alone',blue),(143,'M3',teal)]:
 mark(x,665,col);txt(x+10,661,label,11,True,col)
txt(245,661,'M3 includes GCS, heart rate, respiratory rate, oxygen saturation and time.',10)
for j,d in enumerate('ME'):
 y=629-270*j;box(26,y-6,598,23);txt(34,y+1,['A   MIMIC-IV    /    Out-of-fold predictions','B   eICU    /    External evaluation'][j],12,True)
 txt(33,y-25,'Hour',9,True,mut);txt(74,y-25,'Events / N',9,True,mut);txt(275,y-25,'AUROC',9,True,mut,1)
 for x,l,col in [(481,'GCS alone (95% CI)',blue),(578,'M3 (95% CI)',teal)]:txt(x,y-25,l,9,True,col,1)
 X=lambda v:145+270*(v-.4)/.5
 for t in [.4,.5,.6,.7,.8,.9]:
  line(X(t),y-34,X(t),y-211,mut if t==.5 else grid,.7,[3,3] if t==.5 else [])
  txt(X(t),y-226,f'{t:.1f}',9,False,mut,1)
 for i,h in enumerate([6,12,24,48]):
  yy=y-55-i*44
  if i:line(29,yy+22,622,yy+22,'#E0E8EB')
  for k,(m,col) in enumerate([('GCS',blue),('M3',teal)]):
   r=next(x for x in A if x['db']==d and x['hour']==str(h) and x['model']==m and x['unit']=='patient')
   v,l,u=[float(r[a]) for a in ['AUROC','lower','upper']];assert .4<l<v<u<.9
   ci(X(l),X(v),X(u),yy+6-k*12,col)
   txt(481+97*k,yy+1,f'{v:.3f}',11,True,col,1);txt(481+97*k,yy-11,f'({l:.3f}–{u:.3f})',9,False,ink,1)
  txt(43,yy-4,h,11,True,ink,1);txt(98,yy-4,r['events']+' / '+r['n'],10,False,ink,1)
line(28,100,622,100);txt(28,79,'Same windows within each comparison. The dashed line indicates chance discrimination.',10)
txt(28,61,'Intervals use 2,000 resamples of patients with fixed predictions. See Table S1 for paired differences.',10)
txt(28,43,'Patients may contribute at several landmarks. Eligibility changes across hours.',10)
c.save();preview('Figure2_v4')
D=read('DCA');Z=read('Net_difference')
c=Canvas('FigureS3.pdf',pagesize=(680,824));c.setTitle('Figure S3 | Net benefit with GCS available')
txt(32,787,'FIGURE S3     /     POST HOC ANALYSIS',10,True,teal)
txt(32,750,'Does M3 add value when GCS is available?',22,True)
txt(32,726,'Decision curves on the same scored windows. Net benefit is expressed per 1,000 assessments.',11)
styles=[('GCS',blue,[]),('GCS_time',orange,[5,2]),('M3',teal,[]),('all','#727980',[2,2]),('none',ink,[])]
for i,((m,col,ds),lab) in enumerate(zip(styles,['GCS alone','GCS + time','M3','Flag all','Flag none'])):
 x=[35,168,302,389,513][i];line(x,699,x+24,699,col,1.7,ds);txt(x+30,695,lab,10,True,col)
for j,d in enumerate('ME'):
 x=62+316*j;y=432;w=258;hh=195
 txt(x,654,['A   MIMIC-IV   /   2,584 windows','B   eICU   /   3,109 windows'][j],12,True)
 X=lambda v:x+v*w/.2
 Y=lambda v:y+hh*(v+10)/70
 for k in [-10,0,10,20,30,40,50,60]:
  line(x,Y(k),x+w,Y(k));txt(x-8,Y(k)-3,k,9,False,mut,2)
 for t in [0,5,10,15,20]:
  txt(X(t/100),y-15,t,9,False,mut,1)
 txt(x+w/2,y-32,'Risk threshold (%)',10,True,ink,1)
 c.saveState();c.translate(x-31,y+hh/2);c.rotate(90);txt(0,0,'Net benefit per 1,000',10,True,ink,1);c.restoreState()
 c.saveState();path=c.beginPath();path.rect(x,y,w,hh);c.clipPath(path,stroke=0)
 for idx in [3,4,0,1,2]:
  m,col,ds=styles[idx];pp=[(X(float(r['threshold'])),Y(1000*float(r[m]))) for r in D if r['db']==d]
  c.setStrokeColor(HexColor(col));c.setDash(ds);c.setLineWidth(1.45 if idx<3 else 1);path=c.beginPath();path.moveTo(*pp[0])
  for xy in pp[1:]:path.lineTo(*xy)
  c.drawPath(path);c.setDash([])
 c.restoreState()
 txt(x,351,['C   MIMIC-IV    /    Paired differences','D   eICU    /    Paired differences'][j],12,True)
 X=lambda a:x+w*(a+5)/10
 for t in [-4,-2,0,2,4]:
  line(X(t),151,X(t),328,mut if not t else grid,1 if not t else .6)
  txt(X(t),137,t,9,False,mut,1)
 for i,k in enumerate([.02,.05,.10,.15]):
  yy=307-44*i;txt(x-4,yy-3,f'{k:.0%}',10,True,mut,2)
  for l,m in enumerate(['GCS','GCS_time']):
   r=next(r for r in Z if r['db']==d and r['unit']=='patient' and float(r['threshold'])==k and r['comparator']==m)
   a,v,b=[float(r[h]) for h in ['lower','per1000','upper']]
   assert -5<a<v<b<5
   ci(X(a),X(v),X(b),yy+7-l*14,[blue,orange][l])
 txt(x+w/2,118,'M3 minus comparator per 1,000',10,True,ink,1)
txt(31,88,'C–D    Blue squares compare M3 with GCS alone. Orange circles compare M3 with GCS plus time.',10,True)
txt(31,70,'Positive differences favor M3. Bars show pointwise 95% intervals from 2,000 paired patient bootstrap samples.',10)
txt(31,52,'A–B    Curves cover 0.1% to 20%. Values below −10 per 1,000 are clipped. Thresholds are illustrative.'.replace('−','-'),10)
txt(31,34,'Each window represents an assessment opportunity. No patient outcomes under an alert intervention were measured.',10)
c.save();preview('FigureS3')
