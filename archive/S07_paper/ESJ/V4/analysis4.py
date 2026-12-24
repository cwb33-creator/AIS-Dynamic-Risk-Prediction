import csv,hashlib,json,collections
from pathlib import Path
import numpy as np
base=Path('../../..')
e=base/'S06_E03';b=base/'S06_E02_run/锁定'
def read(p):return list(csv.DictReader(open(p,encoding='utf-8-sig',newline='')))
def save(p,head,rows):
 with open(p+'.csv','w',encoding='utf-8-sig',newline='') as fp:
  a=csv.writer(fp);a.writerow(head.split());a.writerows(rows)
def guards():
 for f in [e/'结果核验.json',e/'锁定/manifest.json',b/'SHA256.json',base/'S06_v01/锁定/SHA256.json']:
  for k,v in json.loads(f.read_text(encoding='utf-8-sig')).items():assert hashlib.sha256((f.parent/k).read_bytes()).hexdigest()==v
guards()
R=read(e/'锁定/private/E03.csv')
key=lambda x:(x['库'],x['id'],x['时点'])
E2={key(x):x for x in read(b/'private/研究快照.csv')}
assert set(E2)==set(map(key,R)) and len(R)==7107
def pct(v,n):return f'{v:,} ({100*v/n:.1f})'
def iqr(arr,n=0):
 v=np.array([float(i) for i in arr if i!='']);assert np.isfinite(v).all()
 x,y,z=np.percentile(v,[50,25,75]);return f'{x:.{n}f} ({y:.{n}f}–{z:.{n}f})'
B=[];MISS=[]
for d in 'ME':
 rows=[x for x in R if x['库']==d];first={x['id']:x for x in sorted(rows,key=lambda r:-int(r['时点']))}
 n=len(first);assert n==dict(M=1113,E=1952)[d]
 demo={r['id']:r for r in read(base/f'review09/private/{d}demo.csv')}
 stay={r['id']:r for r in read(base/f'private/{d}w.csv')}
 assert len({stay[i]['subject_id' if d=='M' else 'uniquepid'] for i in first})==n
 diag=read(d+'diagnoses.csv')[0];assert int(diag['n'])==n
 z=[f'{n:,}',iqr([demo[i]['age'] for i in first]),pct(sum(demo[i]['sex'] in ('F','Female') for i in first),n)]
 z.extend(pct(int(diag[v]),n) for v in ['htn','dm','af','ckd','cad'])
 for v,source,precision in [('hr',0,0),('rr',0,0),('spo',0,0),('MAP2',1,1),('cr',1,2),('总分12',0,0)]:
  a=[(E2[key(x)] if source else x)[v] for x in first.values()];available=sum(i!='' for i in a)
  z.append(iqr(a,precision));MISS.append([d,v,n,available,n-available])
  if v=='总分12':z.extend([pct(available,n),pct(sum(i!='' and float(i)<=8 for i in a),available)])
 z.extend(pct(sum(x['时点']==h for x in first.values()),n) for h in ('6','12','24','48'))
 if d=='M':
  vent={r['id'] for r in read(base/'private/Mvent.csv') if r['id'] in first and r['k'] in ['invasivevent','proc'] and r['f'] and float(r['t'])<1440 and float(r['f'])>max(0,float(r['t']))}
  v=len(vent);den=n
 else:v=int(diag['vent']);den=int(diag['nvent'])
 z.append(f'{v}/{den:,} ({100*v/den:.1f})')
 z.append(iqr([float(stay[i]['ue'])/1440 for i in first],1));B.append(z)
labels=['Unique patients','Age, years','Female sex','Hypertension','Diabetes mellitus','Atrial fibrillation or flutter','Chronic kidney disease','Chronic coronary disease or revascularization','Heart rate, beats/min','Respiratory rate, breaths/min','Oxygen saturation, %','Mean arterial pressure, mmHg','Creatinine, mg/dL','Glasgow Coma Scale score','GCS available','GCS ≤8 among scored patients','6 hours','12 hours','24 hours','48 hours','Day 1 invasive support proxy','ICU length of stay, days']
assert len(labels)==len(B[0])==len(B[1]);save('Baseline','Characteristic MIMIC-IV eICU',zip(labels,*B));save('Availability','Cohort Field Total Available Missing',MISS)
print(B,MISS)
C={(x['model'],x['fold']):x for x in read('../coefficients.csv')}
M={x['留出折']:x for x in read(e/'系数.csv') if x['分析']=='总分12' and x['参数数']=='5'}
models=['GCS','GCS_time','M3'];perf=read('../performance.csv')
def score(x):
 f=x['折'] or '0'; g=float(x['总分12']);h=int(x['时点']);assert (f=='0')==(x['库']=='E')
 a=[float(r['intercept'])+float(r['GCS'])*g+float(r['hour'] or 0)*h for r in [C[m,f] for m in models[:2]]]
 r=M[f];a.append(float(r['截距'])+float(r['评分'])*g+float(r['小时'])*h+sum(float(x[k])*float(r[k]) for k in ['hr','rr','spo']))
 return 1/(1+np.exp(-np.array(a)))
def auc(p,t,w):
 idx=np.argsort(p);v=p[idx];k=np.r_[v[1:]!=v[:-1],True];tp=np.cumsum((w*t)[idx])[k];fp=np.cumsum((w*(1-t))[idx])[k]
 if not tp[-1]*fp[-1]:return np.nan
 return np.diff(np.r_[0,tp])@(fp+np.r_[0,fp[:-1]])/(2*tp[-1]*fp[-1])
rng=np.random.default_rng(470113);N=2000
def weights(a):
 ix=np.unique(a,return_inverse=True)[1];n=max(ix)+1
 for j in range(N):yield np.bincount(rng.integers(n,size=n),minlength=n)[ix]
def ci(r):return [*np.nanpercentile(r,[2.5,97.5]),np.isfinite(r).sum()]
A=[];D=[];Z=[];Q=[]
for d in 'ME':
 rows=[x for x in R if x['库']==d and x['总分12']];n=len(rows);t=np.array([int(x['候选']) for x in rows]);p=np.array([score(x) for x in rows]);hours=np.array([int(x['时点']) for x in rows]);ids=np.array([x['id'] for x in rows]);sites=np.array([x['站点'] for x in rows])
 assert n==dict(M=2584,E=3109)[d]
 for h in [0,6,12,24,48]:
  k=(hours==h) if h else hours>0;y=t[k];a=p[k];w=np.ones(len(y))
  assert not h or len(set(ids[k]))==len(y)
  point=np.array([auc(v,y,w) for v in a.T])
  for j,m in enumerate(models):
   old=next(r for r in perf if r['db']==d and r['model']==m and int(r['hour'])==h)
   assert np.isclose(point[j],float(old['AUROC']),atol=1e-11,rtol=0) and abs(np.mean((a[:,j]-y)**2)-float(old['Brier']))<1e-11
   assert abs(point[j]-np.mean((a[y==1,j,None]>a[y==0,j])+.5*(a[y==1,j,None]==a[y==0,j])))<1e-12
  if not h:continue
  for u,groups in [('patient',ids[k])]+([('hospital',sites[k])] if d=='E' else []):
   q=np.array([[auc(v,y,ww) for v in a.T] for ww in weights(groups)])
   for j,m in enumerate(models):
    A.append([d,h,len(y),sum(y),u,m,point[j],*ci(q[:,j])])
   for j in [0,1]:A.append([d,h,len(y),sum(y),u,'M3-minus-'+models[j],point[2]-point[j],*ci(q[:,2]-q[:,j])])
 def nb(v):return (p>=v)*(t[:,None]-v)/(1-v)
 thresholds=[.02,.05,.10,.15]
 for v in np.arange(1,201)/1000:
  means=nb(v).mean(0)
  for j in range(3):
   s=p[:,j]>=v
   assert abs((sum(s&(t==1))-sum(s&(t==0))*v/(1-v))/n-means[j])<1e-12
  D.append([d,v,*means,(t.mean()-v)/(1-v),0])
  if v in thresholds:
   for j,m in enumerate(models):Q.append([d,v,m,sum(p[:,j]>=v),sum((p[:,j]>=v)&(t==1)),sum((p[:,j]>=v)&(t==0)),means[j]*1000])
 x=np.column_stack([(nb(v)[:,2,None]-nb(v)[:,:2])*1000 for v in thresholds])
 for u,groups in [('patient',ids)]+([('hospital',sites)] if d=='E' else []):
  sims=np.array([ww@x/ww.sum() for ww in weights(groups)])
  for j in range(x.shape[1]):Z.append([d,thresholds[j//2],u,models[j%2],x[:,j].mean(),*ci(sims[:,j])])
save('Fig2_CI','db hour n events unit model AUROC lower upper valid',A);save('DCA','db threshold GCS GCS_time M3 all none',D)
save('Net_difference','db threshold unit comparator per1000 lower upper valid',Z);save('Alerts','db threshold model alerts true_positive false_positive net_per1000',Q)
guards();print('verified')
