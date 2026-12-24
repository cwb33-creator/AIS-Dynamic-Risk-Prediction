from audit import *
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
import pypdfium2 as pdf
from pypdf import PdfReader,PdfWriter
from collections import Counter
c=canvas.Canvas('S07_tables_figures.pdf',pagesize=(820,620))
c.setTitle('AIS | Landmark models and independent extensions')
ink='#15344A';teal='#00766C';blue='#415EAE';orange='#BC521B';gray='#506777';pale='#E8F3F1'
def txt(x,y,s,size=11,b=False,col=ink,align=0):
 f='Helvetica-Bold' if b else 'Helvetica';s=str(s);xx=x-align*stringWidth(s,f,size)
 assert xx>=0 and xx+stringWidth(s,f,size)<820,s
 c.setFont(f,size);c.setFillColor(HexColor(col));c.drawString(xx,620-y,s)
def box(x,y,w,h,col):
 c.setFillColor(HexColor(col));c.rect(x,620-y-h,w,h,fill=1,stroke=0)
def line(x,y,a,b,col=gray,w=1):
 c.setLineWidth(w);c.setStrokeColor(HexColor(col));c.line(x,620-y,a,620-b)
def dot(x,y,col,r=3):
 c.setFillColor(HexColor(col));c.circle(x,620-y,r,stroke=0,fill=1)
def start(j,t,s):
 box(0,0,820,6,teal);txt(36,32,'AIS    /    LANDMARK PREDICTION      +      S07     ',10,True,teal);txt(784,32,j,10,True,teal,1)
 txt(36,64,t,21,True);txt(36,87,s,11,False,gray);line(36,101,784,101,'#D2DFE1')
def end(lines):
 line(36,543,784,543,'#AEC8C7')
 for i,t in enumerate(lines):txt(36,561+16*i,t,10,False,gray)
 c.showPage()
def table(y,head,rows,xx,height=24):
 for n,row in enumerate([head]+rows):
  yy=y+height*n
  if not n or n%2:box(36,yy,748,height,ink if not n else '#F0F5F6')
  for j,s in enumerate(row):txt(xx[j],yy+height*.68,s,10.4,not n or j==0,'#FFFFFF' if not n else ink,int(j>0))
start('TABLE 1','Performance within each evaluation sample','MIMIC uses pooled out-of-fold predictions. eICU uses the fixed MIMIC models without recalibration.')
for y,d,title in [(115,'M','MIMIC   /   Development'),(325,'E','eICU   /   External evaluation')]:
 txt(36,y+9,title,12,True,teal)
 rows=[]
 for r in summary:
  if r['库']!=d:continue
  def num(k):return f"{float(r[k+'_估计']):.3f}"
  ci=num('AUROC')+' ['+' - '.join(f"{float(r['AUROC_'+j]):.3f}" for j in ['下限','上限'])+']'
  rows.append([r['人群']+' / '+r['模型'],str(r['事件患者'])+' / '+str(r['患者']),str(r['事件时点'])+' / '+str(r['时点']),ci,num('AUPRC'),f"{float(r['Brier_估计']):.5f}",num('校准截距'),num('校准斜率')])
 table(y+18,['Sample / model','Cases / N','Events / rows','AUROC [95% CI]','AP','Brier','Intercept','Slope'],rows,[44,214,309,487,557,629,710,772],22)
end(['M0: standard logistic model with heart rate, respiratory rate, SpO2 and landmark hour. AP: average precision.','Trend: ridge models without (R4) and with (R5) respiratory rate slope. E02: M1 adds creatinine and M2 adds mean arterial pressure.','M0c is the four-term refit on E02. Compare models within each sample only. Cases count patients with at least one event.'])
start('FIGURE 1','From eligible landmark rows to paired comparisons','Rows represent patient-landmark observations. A patient can contribute to more than one window.')
for x,d,vals in [(46,'MIMIC',['2,716','23','2,705','1,126','2,589','1,113','2,285','1,051','2,576','1,110']),(424,'eICU',['5,083','155','4,932','2,092','4,518','1,952','4,485','1,945','4,480','1,948'])]:
 txt(x+174,130,d,15,True,ink,.5)
 assert int(vals[0].replace(',',''))-int(vals[1])+(12 if d=='MIMIC' else 4)==int(vals[2].replace(',',''))
 for j,(t,u) in enumerate([('Eligible before label review',vals[0]+' rows'),('Recorded outcome available',vals[2]+' rows  /  '+vals[3]+' patients'),('M0 predictors complete',vals[4]+' rows  /  '+vals[5]+' patients')]):
  y=147+j*94;box(x,y,348,53,pale);txt(x+174,y+20,t,12,True,teal,.5);txt(x+174,y+40,u,11,False,ink,.5)
  if j<2:
   line(x+35,y+53,x+35,y+94,teal,1.4);txt(x+48,y+77,('Unresolved: 11 rows' if d=='MIMIC' else 'Unresolved: 151 rows') if not j else ('Missing predictors: 116 rows' if d=='MIMIC' else 'Missing predictors: 414 rows'),10,False,gray)
 line(x+174,388,x+174,414,teal);line(x+84,414,x+264,414,teal)
 for i in range(2):
  a=x+180*i;line(a+84,414,a+84,434,teal);box(a,435,168,80,ink)
  for k,t in enumerate([['Trend pair','E02 comparison'][i],vals[6+2*i]+' rows',vals[7+2*i]+' patients']):txt(a+84,456+20*k,t,11,k==0,'#FFFFFF',.5)
end(['Flow starts at the pre-adjudication risk set after the prior-support screen. The two branches overlap and are not additive.','The E02 sample requires valid MAP and creatinine. The Trend sample requires respiratory observations in at least three hourly bins.','The endpoint is the first recorded creatinine-defined AKI, sustained vasopressor initiation or ICU death within the next 24 hours.'])
for roc in [True,False]:
 start('FIGURE 2' if roc else 'FIGURE 3','Discrimination on the E02 common sample' if roc else 'Calibration on the E02 common sample','M0: locked predictions     /     M1: added log2 creatinine     /     M2: added mean arterial pressure')
 for j,d in enumerate('ME'):
  x=82+385*j;y=438;w=284;maxi=1 if roc else .16
  txt(x+w/2,132,['MIMIC','eICU'][j],15,True,ink,.5)
  for i in range(5):
   t=i/4;lab=f'{t:.2f}' if roc else f'{int(t*16)}%'
   line(x+t*w,y,x+t*w,y-w,'#DEE9E9');line(x,y-t*w,x+w,y-t*w,'#DEE9E9')
   txt(x+t*w,y+16,lab,10,False,gray,.5);txt(x-8,y-t*w+3,lab,10,False,gray,1)
  c.setDash(3,3);line(x,y,x+w,y-w,'#829499');c.setDash()
  txt(x+w/2,480,'False-positive rate' if roc else 'Mean predicted risk',11,True,ink,.5)
  c.saveState();c.translate(x-44,620-y+w/2);c.rotate(90);c.translate(-100,0);txt(100,620,'True-positive rate' if roc else 'Observed event rate',11,True,ink,.5);c.restoreState()
  for n,(m,col) in enumerate(zip(['M0','M2','M1'],[gray,orange,teal])):
   t,p=data[d,'E02',m]
   if roc:a,b=curve(t,p)
   else:
    ix=np.array_split(p.argsort(),5);a=[p[I].mean() for I in ix];b=[t[I].mean() for I in ix]
   pts=[(x+w*i/maxi,y-w*k/maxi) for i,k in zip(a,b)]
   assert max(a)<=maxi and max(b)<=maxi
   path=c.beginPath();path.moveTo(pts[0][0],620-pts[0][1])
   for u,v in pts[1:]:path.lineTo(u,620-v)
   c.setStrokeColor(HexColor(col));c.setLineWidth(1.25 if roc else 1.8);c.drawPath(path)
   if not roc:
    for u,v in pts:dot(u,v,col,3.4)
   xx=x+n*100;line(xx,511,xx+15,511,col,2.5);txt(xx+20,515,m+(f' {auc(t,p):.3f}' if roc else ''),10.5,True,col)
 end(['Both panels use the same three models and matched observations within each database.','Dashed line: chance discrimination. Legend values are AUROCs.' if roc else 'Dashed line: ideal calibration. Each point represents one fifth of the sample ranked by predicted risk within each model.','Outcome frequencies were 5.05% in MIMIC and 4.29% in eICU.'])
start('FIGURE 4','Paired changes in prediction performance','Point estimates and percentile 95% intervals from 2,000 paired resamples. Negative Brier differences favor the extension.')
for j,(met,scale) in enumerate([('Brier',.003),('AUROC',.20)]):
 y=132+j*213;txt(36,y,met+' difference',13,True,teal)
 x=402
 for i in [-1,-.5,0,.5,1]:
  line(x+175*i,y+13,x+175*i,y+160,ink if not i else '#D7E3E4');txt(x+175*i,y+176,f'{scale*i:.4f}' if not j else f'{scale*i:.2f}',9,False,gray,.5)
 for n,r in enumerate(t for t in pa if t['指标']==met):
  v=y+26+n*24;col=teal if 'M1' in r['比较'] else orange if 'M2' in r['比较'] else blue
  txt(38,v+3,{'M':'MIMIC','E':'eICU'}[r['库']],10.5,True);txt(111,v+3,r['比较'],11,True,col)
  a,b,t=[r[k] for k in ['下限','上限','估计']]
  line(x+175*a/scale,v,x+175*b/scale,v,col,1.8);dot(x+175*t/scale,v,col,4)
  f=6 if not j else 3;txt(782,v+3,f'{t:.{f}f} [{a:.{f}f}, {b:.{f}f}]',10,False,ink,1)
end(['Positive AUROC differences favor the extension. R5 vs R4 uses the Trend sample. M1 and M2 vs M0 use the E02 sample.','The internal resamples retained patient-level folds and repeated fitting. External resamples used fixed predictions by patient.','These intervals describe exploratory analyses. Model upgrades were not supported by the external Brier comparisons.'])
c.save()
p=PdfReader('S07_tables_figures.pdf');assert len(p.pages)==5
for j,page in enumerate(p.pages):
 a=PdfWriter();a.add_page(page)
 with open(['Table1','Fig1_flow','Fig2_ROC','Fig3_calibration','Fig4_forest'][j]+'.pdf','wb') as f:a.write(f)
doc=pdf.PdfDocument('S07_tables_figures.pdf')
from PIL import Image
preview=Image.new('RGB',(984,1116),'white')
for j in range(5):preview.paste(doc[j].render(scale=.6).to_pil(),(j%2*492,j//2*372))
preview.save('preview.png')
