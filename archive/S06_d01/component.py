from base import *
import numpy as np
z=list(read(P/'复核.csv'));o=[]
for d in 'ME':
 a=[x for x in z if x['库']==d]
 for k in '肾药死':
  y=np.array([float(x['pred']) for x in a if x['首项']==k])
  v=np.array([float(x['pred']) for x in a if not x['首项']])
  b=y[:,None]-v
  r=dict(库=d,首发=k,事件行=len(y),无事件行=len(v),事件人=len(set(x['id'] for x in a if x['首项']==k)),排序一致率=round(((b>0)+.5*(b==0)).mean(),4))
  print(*r.values());o.append(r)
 y=np.array([int(x['候选']) for x in a]);p=np.array([float(x['pred']) for x in a])
 ix=np.unique([x['站点'] if d=='E' else x['id'] for x in a],return_inverse=True)[1];n=ix.max()+1
 rng=np.random.default_rng(2612);bs=rng.multinomial(n,np.ones(n)/n,size=2000)
 for s in [np.ones(len(y),bool),np.array([x['早退']==x['未测']=='1' for x in a])]:
  g=100*(bs@np.bincount(ix,weights=(p-y)*s))/(bs@np.bincount(ix));print(d,np.percentile(g,[2.5,97.5]))
save(G/'分量排序.csv',o)
