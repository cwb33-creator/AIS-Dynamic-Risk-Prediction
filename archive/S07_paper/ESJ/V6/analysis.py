import os,sys,csv,math,json,hashlib
from pathlib import Path
import numpy as np
def read(p):return list(csv.DictReader(open(p,encoding='utf-8-sig')))
def save(n,h,a):
 with open(n+'.csv','w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(h.split());w.writerows(a)
exec("base="+Path('../V5/verify.py').read_text(encoding='utf-8-sig').split("base=")[1].split("M,S=")[0])
exec(Path('../V4/analysis4.py').read_text(encoding='utf-8-sig').split('def auc(')[1].split('rng=np')[0].join(['def auc(','']))
R=read(base/'S06_E03/锁定/private/E03.csv')
co={(r['参数数'],r['留出折']):r for r in read(base/'S06_E03/系数.csv') if r['分析']=='总分12'}
gco={r['fold']:r for r in read('../coefficients.csv') if r['model']=='GCS_time'}
rng=np.random.default_rng(261225);ranking=[];alerts=[];cal=[];compare=[]
for d in 'ME':
 a=[r for r in R if r['库']==d]
 def arr(k):return np.array([r[k] for r in a])
 y=arr('候选').astype(int);p=arr('pred').astype(float);q=p.copy();g=p.copy();h=arr('时点').astype(int);has=arr('总分12')!=''
 for i,r in enumerate(a):
  if has[i]:
   f=r['折'] or '0';z=co['5',f];s=gco[f];v=float(r['总分12'])
   q[i]=1/(1+math.exp(-float(z['截距'])-sum(float(z[k])*float(r[k]) for k in ['hr','rr','spo'])-h[i]*float(z['小时'])-v*float(z['评分'])))
   g[i]=1/(1+math.exp(-float(s['intercept'])-v*float(s['GCS'])-h[i]*float(s['hour'])))
 pid=np.unique(arr('id'),return_inverse=True)[1];site=np.unique(arr('站点'),return_inverse=True)[1];unit=pid if d=='M' else site
 assert len(set(zip(pid,h)))==len(a)
 assert all(len(set(site[pid==j]))==1 for j in set(pid))
 assert abs(auc(q,y,np.ones(len(y)))-dict(M=.6675103572071877,E=.6845263072565494)[d])<1e-10
 non=(y==1)&(arr('首项')!='肾');ok=non|(y==0)
 def patients(x):return len(set(pid[x]))
 print(d,'nonrenal',non.sum(),patients(non),patients(non&has),patients(non&~has))
 def alerts_at(x,m):
  for k in [.05,.10]:
   t=x>=k;alerts.append([d,m,k,t.sum(),patients(t),sum(t&(y==1)),sum(t&non),patients(t&non),sum(t&(y==0)),1000*np.mean(t*(y-k)/(1-k))])
 for m,x in zip(['M0','Fallback','Simple'],[p,q,g]):alerts_at(x,m)
 if d=='E':
  assert len(set(site))==134
  order=np.argsort(-np.bincount(site),kind='stable');fold=np.empty(134,int);fold[order]=np.arange(134)%5;F=fold[site]
  def correct(w):
   z=np.log(q/(1-q));b=np.zeros(5)
   def rest(t):
    v=np.bincount(F,weights=w*t,minlength=5);return v.sum()-v
   tr=(np.arange(5)[:,None]!=F)*w; target=tr@y
   for j in range(8):
    t=1/(1+np.exp(-z-b[:,None]));step=(target-(tr*t).sum(1))/(tr*t*(1-t)).sum(1);b+=step
    if max(abs(step))<1e-10:break
   assert max(abs(step))<1e-7
   return 1/(1+np.exp(-z-b[F])),b
  corr,off=correct(np.ones(len(y)));print('offsets',off)
  for i in range(5):
   tr=F!=i
   assert abs(sum(y[tr])-sum(1/(1+(1/q[tr]-1)*np.exp(-off[i]))))<1e-7
  for name,mask in [('Fold '+str(i+1),F==i) for i in range(5)]+[('All',h>0),('GCS',has),('Missing',~has)]+[(str(i),h==i) for i in [6,12,24,48]]:
   r=y[mask];cal.append([name,len(r),sum(r),r.mean(),q[mask].mean(),corr[mask].mean(),np.mean((q[mask]-r)**2),np.mean((corr[mask]-r)**2)])
  alerts_at(corr,'Offset')
  for k in [.05,.1]:
   sets=[set(pid[non&(x>=k)]) for x in [q,g,corr]]
   print(k,len(sets[0]&sets[1]),len(sets[0]&sets[2]))
  print("sites",len(set(site[non])))
  vals=[]
  for i in range(134):
   u=[auc(x[ok],y[ok],(site!=i)[ok]*1.) for x in [p,q,g]]
   vals.append([u[1]-u[0],u[1]-u[2]])
  print(np.min(vals,0),np.max(vals,0))
  def target(x,w,budget):
   r=np.zeros(2)
   for hour in [6,12,24,48]:
    j=np.flatnonzero((h==hour)&(w>0));j=j[np.argsort(-x[j])]
    ww=w[j];n=budget*ww.sum();t=x[j[np.searchsorted(ww.cumsum(),n)]]
    a=x[j]>t;u=x[j]==t;wt=ww*(a+u*((n-ww[a].sum())/ww[u].sum()))
    assert abs(wt.sum()-n)<1e-7
    r+=[wt@y[j],wt@non[j]]
   return r/[w@y,w@non]
  cap=[];random=np.random.default_rng(3471)
  for k in [.1,.2]:
   def pair(w):
    u=target(q,w,k);v=target(g,w,k);return np.r_[u,v,u-v]
   a0=pair(np.ones(len(y)))
   runs=np.array([pair(np.bincount(random.integers(134,size=134),minlength=134)[site]) for j in range(2000)])
   assert np.isfinite(runs).all()
   for name,p0,l0,h0 in zip('combined nonrenal simple simpleNR delta deltaNR'.split(),a0,*np.percentile(runs,[2.5,97.5],axis=0)):cap.append([k,name,p0,l0,h0])
  save('capacity','budget metric value low high',cap)
  basefold=F.copy();rep=[];rr=np.random.default_rng(546)
  for j in range(200):
   F=(rr.permutation(134)%5)[site];cc,_=correct(np.ones(len(y)))
   rep.append([np.mean((cc-y)**2-(q-y)**2),np.mean(cc-y),np.mean([abs(np.mean((cc-y)[F==i])) for i in range(5)]),np.mean([abs(np.mean((q-y)[F==i])) for i in range(5)])])
  F=basefold;print(np.percentile(rep,[5,50,95],axis=0));save("splits","Brier bias MAEnew MAEold",rep)
 def calc(w):
  au=[auc(x[ok],y[ok],w[ok]) for x in [p,q,g]]
  out=au+[au[1]-au[0],au[1]-au[2]]
  if d=='E':
   c=correct(w)[0];mean=lambda x:np.average(x,weights=w)
   out.extend([mean(q-y),mean(c-y),mean((c-y)**2-(q-y)**2),auc(c,y,w)-auc(q,y,w)])
   for k in [.05,.1]:out.append(1000*mean(((c>=k).astype(float)-(q>=k))*(y-k)/(1-k)))
  return out
 point=calc(np.ones(len(y)));n=max(unit)+1
 sims=np.array([calc(np.bincount(rng.integers(n,size=n),minlength=n)[unit]) for j in range(2000)])
 assert np.isfinite(sims).all()
 for name,v,ab in zip('M0 Fallback Simple vsM0 vsSimple Before After Brier AUROC NB5 NB10'.split(),point,np.percentile(sims,[2.5,97.5],axis=0).T):
  compare.append([d,name,v,*ab])
 ranking.append([d,sum(non),patients(non),sum(y==0),patients(non&has),patients(non)-patients(non&has)])
save('events','db windows patients negatives scored extra',ranking)
save('intervals','db metric value low high',compare)
save('alerts','db model threshold flags people TP nonrenal detected FP NB',alerts)
save('calibration','group windows events rate original adjusted oldBrier newBrier',cal)
guard()
