from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from pypdf import PdfReader,PdfWriter
from pathlib import Path
import csv,zipfile
c=Canvas('Figure1.pdf',pagesize=(600,760))
def t(x,y,v,n=11,b=False,col='#183649'):
 c.setFillColor(HexColor(col));c.setFont('Helvetica-Bold' if b else 'Helvetica',n);c.drawString(x,y,v)
t(36,715,'PATIENT SELECTION     /     FOUR LANDMARKS',10,True,'#00766C')
t(36,674,'From coded stroke to prediction windows',24,True)
F=list(csv.reader(open('../../flow.csv',encoding='utf-8-sig')))
for j,name in enumerate(['MIMIC-IV','eICU']):
 x=35+j*270;t(x,630,name,15,True)
 for i,label in enumerate(['Eligible adults with coded stroke','Landmark records available','Stroke evidence available by landmark','Composite risk set after screening','Outcome available','Primary model','GCS comparison subset']):
  y=558-i*77
  v=F[j][i] if i<6 else ['1112 / 2584','1408 / 3109'][j]
  if i:
   c.setStrokeColor(HexColor('#00766C'));c.line(x+123,y+56,x+123,y+77)
   if i>1:t(x+132,y+63,'−'.replace('−','-')+str(last-int(v.split('/')[-1]))+' windows',9)
  last=int(v.split('/')[-1])
  c.setFillColor(HexColor('#E1F1F0' if i==5 else '#F0F4F7'));c.roundRect(x,y,250,56,6,fill=1,stroke=0)
  t(x+10,y+36,label,11,True);t(x+10,y+13,v+(' patients / stays' if i==0 else ' patients / windows'))
t(35,65,'One selected ICU stay per patient. A patient could contribute up to four prediction windows.',10)
t(35,46,'The fallback strategy retains all primary windows. The GCS subset excludes windows without a usable score.',10)
c.save()
