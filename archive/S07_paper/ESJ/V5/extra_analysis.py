from pathlib import Path
import sys,os,csv,numpy as np,collections,math
os.chdir(Path(__file__).resolve().parent.parent/'V4')
exec(Path('analysis4.py').read_text(encoding='utf-8-sig').split('B=[];MISS=[]')[0])
out=Path('../V5')
sys.path.insert(0,str(e.resolve()/'锁定'))
from method import score as fullscore
exec('C={(x'+Path('analysis4.py').read_text(encoding='utf-8-sig').split('C={(x')[1].split("for d in 'ME':")[0])
L={key(r):r for r in read(base/'S06_v01/锁定/private/候选分析队列.csv') if r['基础']=='1'}
assert set(L)==set(map(key,R))
a=read(base/'review13/private/趋势核对.csv');l=read(base/'review15/private/纳排.csv')
print('flow',collections.Counter((r['库'],r['状态']) for r in a if r['暂排']=='1'),collections.Counter((r['库'],r['原状态']) for r in l if not int(r['纳入'])))
obs=[];comp=[];results=[];sub=[];delta=[]
rng=np.random.default_rng(5137)
for d in 'ME':
 rows=[r for r in R if r['库']==d]
 for k,filt in [('Low',lambda v:0<v<=8),('Higher',lambda v:v>8),('Missing',lambda v:v==0)]:
  g=[L[key(x)] for x in rows if filt(float(x['总分12'] or 0))]
  s=[d,k,len(g),sum(int(x['未测'])==0 for x in g),sum(int(x['早退']) for x in g),sum(int(x['候选']) for x in g)]
  obs.append(s);print(s)
 rows=[r for r in rows if r['总分12']];t=np.array([int(r['候选']) for r in rows]);n=len(t)
 ids=np.array([r['id'] for r in rows]);p=np.array([score(x) for x in rows]);sites=np.array([x['站点'] for x in rows])
 def eq(x):
  r=next(r for r in read(e/'系数.csv') if r['分析']=='总分12' and r['参数数']=='4' and r['留出折']==(x['折'] or '0'))
  return 1/(1+math.exp(-float(r['截距'])-float(r['小时'])*int(x['时点'])-sum(float(x[k])*float(r[k]) for k in ['hr','rr','spo'])))
 ref=np.array([eq(x) for x in rows])
 pp=np.column_stack((p,ref));logits=np.log(pp/(1-pp))
 renal=np.array([x['首项']=='肾' for x in rows]);non=(t==1)&~renal
 assert np.all(t[renal]==1)
 def binary(w):
  r=[]
  for mask in [renal,non]:
   j=mask|(t==0);z=np.array([auc(v[j],t[j],w[j]) for v in [ref,p[:,2]]]);r.extend([*z,z[1]-z[0]])
  return r
 for lab,k in [('AKI',renal),('Other',non),('Negative',t==0)]:
  sub.append([d,lab,k.sum(),len(set(ids[k])),np.sum(((p[:,2]-t)**2-(ref-t)**2)[k])/n])
 z=np.ones(n);point=binary(z);main=np.array([fullscore(t,v,z) for v in logits.T])
 assert abs((point[2]*renal.sum()+point[5]*non.sum())/t.sum()-(main[2,0]-main[3,0]))<1e-10
 assert abs(sum(x[-1] for x in sub if x[0]==d)-(main[2,2]-main[3,2]))<1e-10
 print(d,'nonrenal share',point[5]*non.sum()/t.sum()/(main[2,0]-main[3,0]),flush=True)
 for unit,group in [('patient',ids)]+([('hospital',sites)] if d=='E' else []):
  other=[];boot=[]
  for w in weights(group):
   other.append(binary(w));boot.append([fullscore(t,v,w.astype(float)) for v in logits.T])
  other=np.array(other);boot=np.array(boot)
  for j,q in enumerate(point):comp.append([d,unit,['AKI','Other'][j//3],['Reference','M3','Change'][j%3],q,*ci(other[:,j])])
  for j,m in enumerate(models+['Reference']):
   if j<3:
    orig=next(r for r in perf if r['db']==d and r['hour']=='0' and r['model']==m)
    for i,k in enumerate(['AUROC','AUPRC','Brier','校准截距','校准斜率','平均预测','事件率']):assert abs(main[j,i]-float(orig[k]))<1e-8
   for i,name in enumerate(['AUROC','AP','Brier','Intercept','Slope','Mean','Rate']):
    results.append([d,unit,m,name,main[j,i],*ci(boot[:,j,i])])
    if j!=2:delta.append([d,unit,m,name,main[2,i]-main[j,i],*ci(boot[:,2,i]-boot[:,j,i])])
  print(d,unit,flush=True)
save(out.as_posix()+'/components','db unit component model value low high valid',comp)
save('../V5/observation','db GCS windows repeat early events',obs)
save('../V5/contributions','db category windows patients Brier_share',sub)
for name,res in [('performance',results),('differences',delta)]:save('../V5/'+name,'db unit model measure value low high valid',res)
guards()
