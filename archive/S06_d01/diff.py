from base import *
import numpy as np
X=list(read(P/'复核.csv'));out=[];mix=[];path=[]
for d in 'ME':
 a=[x for x in X if x['库']==d];n=len(a)
 def v(k):return np.array([float(x[k] or -1) for x in a])
 y=v('候选');p=v('pred');top=v('spo')==100
 dev=np.array([0 if not x['device'] else 1 if x['device']=='空气' else 2 for x in a])
 g=np.where(v('gcs')<0,0,np.where(v('gcs')<=8,1,2))
 t=v('时点').astype(int)
 ids=np.unique([x['id'] for x in a],return_inverse=True)[1]
 def diff(tag,c):
  k=np.unique(c,return_inverse=True)[1];m=k.max()+1
  def vals(w):
   N=np.bincount(k*2+top,weights=w,minlength=2*m).reshape(-1,2);S=np.bincount(k*2+top,weights=w*y,minlength=2*m).reshape(-1,2)
   valid=N.min(1)>0
   return np.average(np.diff(S[valid]/N[valid],axis=1).ravel(),weights=N[valid].sum(1))*100,N[valid].sum()
  est,common=vals(np.ones(n))
  rng=np.random.default_rng(146);boot=[vals(np.bincount(rng.integers(ids.max()+1,size=ids.max()+1),minlength=ids.max()+1)[ids])[0] for _ in range(2000)]
  l,u=np.percentile(boot,[2.5,97.5]);r=dict(库=d,标准化=tag,可比行=common,百分点=round(est,3),下限=round(l,3),上限=round(u,3));print(*r.values());out.append(r)
 diff('粗差',t*0);diff('时点和GCS',t*10+g)
 if d=='M':diff('时点及GCS与设备',t*100+g*10+dev)
 for j in [0,1]:
  for k in [0,1]:
   ix=(v('早退')==j)&(v('未测')==k)
   r=dict(库=d,活出=j,未测=k,行=int(ix.sum()),占比=round(ix.mean()*100,2),观察=round(y[ix].mean()*100,3),预测=round(p[ix].mean()*100,3),贡献百分点=round((p[ix]-y[ix]).sum()*100/n,3))
   print(*r.values());mix.append(r)
 for key in ['hr','rr','spo','时点','cr']:
  print(d,key,round(v(key).mean(),3))
 for flag in [top,~top]:
  print(d,flag.sum(),round(100*y[flag].mean(),2),round(100*(g[flag]==1).mean(),2),round(100*(dev[flag]==2).mean(),2))
 for j in [0,1,2]:
  ix=g==j
  print(d,j,[(int((ix & fl).sum()),round(100*y[ix&fl].mean(),2)) for fl in [top,~top]])
 # Disjoint first component on one row per event-positive patient
 print(d,Counter({k:len({x['id'] for x in a if x['首项']==k}) for k in '肾药死'}))
 if d=='E':
  ix=np.unique([x['站点'] for x in a],return_inverse=True)[1]
  gap=100*(sum(p-y)-np.bincount(ix,weights=p-y))/(n-np.bincount(ix))
  print(len(gap),min(gap),max(gap))
save(G/'血氧标准化.csv',out);save(G/'偏差构成.csv',mix)
