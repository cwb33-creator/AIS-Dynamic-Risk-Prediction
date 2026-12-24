import os
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
exec(open('../V4/plots4.py',encoding='utf-8-sig').read().split('def mark(')[0].replace('Helvetica','Arial'))
for f,g in zip(['Arial','Arial-Bold'],['arial','arialbd']):pdfmetrics.registerFont(TTFont(f,os.environ['AIS_FONT_DIR'].rstrip('/')+'/'+g+'.ttf'))
def start(i,h):
 global c,n
 n='Figure'+str(i);c=Canvas(n+'.pdf',pagesize=(520,h),initialFontName='Arial');c.setTitle(n);c.setAuthor('')
def end():
 c.save();d=pdf.PdfDocument(n+'.pdf');d[0].render(scale=3).to_pil().save(n+'.png');d.close()
def dot(x,y,col,sq=0,r=3.3):
 c.setFillColor(HexColor(col))
 if sq:c.rect(x-r,y-r,2*r,2*r,fill=1,stroke=0)
 else:c.circle(x,y,r,fill=1,stroke=0)
start(1,501)
F=list(csv.reader(open('../../flow.csv',encoding='utf-8-sig')))
for j,name in enumerate(['MIMIC-IV','eICU']):
 x=6+j*261;txt(x,483,name,14,1);txt(x+245,483,'Patients / windows',10,0,mut,2)
 for i,label in enumerate(['Adults with coded stroke','Landmark records available','Stroke evidence by landmark','At risk after initial screening','Outcome ascertainment complete*','Primary model','Recent Glasgow Coma Scale score']):
  y=427-i*70
  v=F[j][i] if i<6 else ['1112 / 2584','1408 / 3109'][j]
  a,b=map(int,v.split('/'))
  if i:
   line(x+13,y+46,x+13,y+70,teal,1.3)
   for s in [-1,1]:line(x+13,y+46,x+13+s*4,y+51,teal,1.3)
   txt(x+24,y+54,f'{last-b:,} windows removed' if i>1 else 'Up to four windows per patient',9,0,mut)
  last=b
  box(x,y,245,46,'#DDEFEA' if i==5 else '#EFF4F7')
  txt(x+10,y+28,label.replace('Outcome ascertainment complete*','Eligible after outcome checks'),11,1);txt(x+10,y+9,f'{a:,} / {b:,}' if i else f'{a:,} patients',11)
end()
start(2,401)
data=read('../V4/Fig2_CI')
def X(z):return 98+(float(z)-.3)*255/.7
for i,(m,k,col) in enumerate([('GCS','GCS alone',blue),('M3','GCS, vital signs and time (M3)',orange)]):
 dot(103+i*125,389,col,i);txt(112+i*125,385,k,10,1,col)
for j,d in enumerate('ME'):
 top=355-j*171
 txt(4,top,['A    MIMIC-IV','B    eICU'][j],12,1);txt(378,top,'AUROC (95% CI)',10,1)
 for z in np.arange(.3,1.01,.1):
  x=X(z);line(x,top-8,x,top-145,mut if abs(z-.5)<.01 else grid,.7,[3,2] if abs(z-.5)<.01 else [])
  txt(x,top-158,f'{z:.1f}',9,0,mut,1)
 for i,h in enumerate([6,12,24,48]):
  y=top-25-i*34;txt(6,y-3,str(h)+' h',10,1)
  for l,(m,col) in enumerate([('GCS',blue),('M3',orange)]):
   v=next(a for a in data if a['db']==d and a['hour']==str(h) and a['model']==m and a['unit']=='patient')
   a,b,g=map(float,[v['lower'],v['upper'],v['AUROC']]);z=y+6-l*12
   assert .3<a<b<1
   line(X(a),z,X(b),z,col,1.4);dot(X(g),z,col,l)
   txt(378,z-3.6,f'{g:.3f} ({a:.3f}–{b:.3f})',10,0,col)
  txt(38,y-3,v['events']+'/'+v['n'],9,0,mut)
txt(226,6,'AUROC',10,1,ink,1);end()
post='../../../S06_E03/post/'
for k in [1,2,3]:
 start('S'+str(k),492 if k<3 else 458)
 dat=read(post+['校准','DCA'][k-1] if k<3 else '../V4/DCA')
 names=['Reference','GCS strategy','All','None'] if k<3 else ['GCS alone','GCS + time','M3','All','None']
 if k==1:names=names[:2]+['Ideal']
 cols=[blue,orange,mut,ink] if k<3 else [blue,teal,orange,mut,ink]
 dash=[[5,3],[],[2,2],[6,2,1,2]] if k<3 else [[5,3],[6,2,1,2],[],[2,2],[7,3]]
 for i,m in enumerate(names):
  x=100+(i-1)*110 if k==3 else 45+i*122
  if k==3:x=10+i*107
  y=476 if k<3 else 443
  line(x,y,x+21,y,cols[i],1.6,dash[i]);txt(x+26,y-3,m,10,1)
  if k==1 and i<2:dot(x+10,y,cols[i],i)
 for j,pop in enumerate(['共同','回退'] if k<3 else ['共同']):
  for u,d in enumerate('ME'):
   x=54+241*u;y=44+224*(1-j) if k<3 else 235
   a,b=(.18,.18) if k==1 else (.2,60);lo=0 if k==1 else -10
   def XY(q,z):return x+208*q/a,y+158*(z-lo)/(b-lo)
   txt(x-21,y+173,'ABCD'[j*2+u]+'   '+['MIMIC-IV','eICU'][u]+'   ·   '+['GCS recorded','All windows'][j],11,1)
   for z in (np.arange(0,.181,.03) if k==1 else range(-10,61,10)):
    v=XY(0,z)[1];line(x,v,x+208,v);txt(x-5,v-3,round(100*z if k==1 else z),9,0,mut,2)
   for z in (np.arange(0,.181,.03) if k==1 else np.arange(0,.201,.05)):
    v=XY(z,0)[0];txt(v,y-13,round(100*z),9,0,mut,1)
   line(x,y,x,y+158,mut);line(x,y,x+208,y,mut)
   txt(x+104,y-30,'Mean predicted risk (%)' if k==1 else 'Risk threshold (%)',10,1,ink,1)
   if u==0:
    c.saveState();c.translate(x-35,y+79);c.rotate(90);txt(0,0,'Observed proportion (%)' if k==1 else 'Net benefit per 1,000',10,1,ink,1);c.restoreState()
   c.saveState();r=c.beginPath();r.rect(x-4 if k==1 else x,y-3 if k==1 else y,212 if k==1 else 208,161 if k==1 else 158);c.clipPath(r,stroke=0)
   src=[t for t in dat if t['db']==d] if k==3 else [t for t in dat if t['库']==d and t['人群']==pop]
   for i,m in reversed(list(enumerate(names))):
    if k==1:
     pts=[XY(0,0),XY(.18,.18)] if i==2 else [XY(float(t['预测']),float(t['观察'])) for t in src if t['模型']==['Ref','M3'][i]]
     assert len(pts)==(2 if i==2 else 8)
    else:
     assert len(src)==200
     pts=[XY(float(t['threshold' if k==3 else '阈值']),1000*float(t.get((['参照','扩展','全部','none'] if k==2 else ['GCS','GCS_time','M3','all','none'])[i],0))) for t in src]
    r=c.beginPath();r.moveTo(*pts[0])
    for p in pts[1:]:r.lineTo(*p)
    c.setStrokeColor(HexColor(cols[i]));c.setLineWidth(1.45 if i<2 or (k==3 and i==2) else 1);c.setDash(dash[i]);c.drawPath(r);c.setDash([])
    if k==1 and i<2:
     for p in pts:dot(*p,cols[i],i,2.7)
   c.restoreState()
 
 if k==3:
  nd=read('../V4/Net_difference')
  for u,d in enumerate('ME'):
   x=54+241*u
   txt(x-21,192,'CD'[u]+'   '+['MIMIC-IV','eICU'][u]+'   ·   M3 minus comparator',10.5,1)
   def dx(z):return x+208*(float(z)+6)/12
   for v in range(-6,7,2):
    xp=dx(v);line(xp,47,xp,162,ink if v==0 else grid,1 if v==0 else .6);txt(xp,32,v,9,0,mut,1)
   for i,thr in enumerate([.02,.05,.1,.15]):
    y=146-28*i;txt(x-6,y-3,str(round(thr*100))+'%',9,0,mut,2)
    for j,m in enumerate(['GCS','GCS_time']):
     r=next(t for t in nd if t['db']==d and t['unit']=='patient' and float(t['threshold'])==thr and t['comparator']==m)
     assert -6<float(r['lower'])<float(r['upper'])<6
     yp=y+5-j*10
     line(dx(r['lower']),yp,dx(r['upper']),yp,cols[j],1.4);dot(dx(r['per1000']),yp,cols[j],j,3)
   txt(x+104,13,'Net benefit difference per 1,000',10,1,ink,1)
  txt(61,171,'Circle   vs GCS alone',9,1,blue);txt(181,171,'Square   vs GCS + time',9,1,teal)
 end()
