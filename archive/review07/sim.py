from base import *
import numpy as np
rng=np.random.default_rng(1207)
z=list(read(P/'复核.csv'))
assert len(z)==len({(a['库'],a['id'],a['小时']) for a in z})
for a in z:
 assert a['裁定']=='' and int(a['较严'])<=int(a['事件'])<=int(a['风险'])<=int(a['原风险'])
 assert int(a['事件'])==max(int(a[k]) for k in ['通气','升压','死亡','AKI'])
 for k in 'VP':
  assert sum(int(a[k+l]) for l in ('初启','延续','再启','未决'))<=1
  assert int(a[k+'双证'])<=int(a[k+'初启'])<=int(a[k+'风险'])
X={(x['库'],x['id'],x['小时']):x for x in read(U.parent/'review05/private/核验状态.csv')}
qout=[];ss=[];plus=[]
for d in 'ME':
 s=[a for a in z if a['库']==d and a['风险']=='1']
 for h in ['6','12','24','48','去重']:
  g=[x for x in s if h=='去重' or x['小时']==h]
  def cnt(f):return len(set(x['id'] for x in g if f(x)))
  plus.append(dict(库=d,小时=h,复合=cnt(lambda x:int(x['事件'])),**{k+'扩展前未计人数':len({x['id'] for x in g if int(x[k+'新增'])}-{x['id'] for x in g if int(x['事件'])}) for k in 'NSD'}))
 for key,k in [('基础',4),('单项',5),('综合',5),('综合',4)]:
  for y in ['事件','较严']:
   sub=[a for a in s if int(X[d,a['id'],a['小时']][key])]
   ids=sorted(set(a['id'] for a in sub));n=len(ids)
   qout.append(dict(库=d,方案=key,参数=k,口径=y,人数=n,信号人数=len({a['id'] for a in sub if int(a[y])}),行=len(sub),信号行=sum(int(a[y]) for a in sub)))
   if d!='M':continue
   ix={v:i for i,v in enumerate(ids)}
   mat=np.zeros((n,8))
   for a in sub:
    i=ix[a['id']];j=[6,12,24,48].index(int(a['小时']));mat[i,j]=1;mat[i,j+4]=int(a[y])
   pat,freq=np.unique(mat,axis=0,return_counts=True)
   b=rng.multinomial(n,freq/n,size=4000)
   m=pat[:,:4].sum(1);ev=pat[:,4:].sum(1)
   N=b@m;E=b@ev;p=E/N
   v=b@(ev**2)-2*p*(b@(m*ev))+p*p*(b@(m**2))
   for mode,eff in [('经验',N*N*p*(1-p)/v),('相关0.5',N*N/(N+.5*(b@(m**2)-N)))]:
    for r2 in [.05,.10,.15]:
     mx=1-np.exp(2*(p*np.log(p)+(1-p)*np.log(1-p)))
     req=np.ceil(np.maximum.reduce([k/((a-1)*np.log(1-r2*mx/a)) for a in [.90,r2/(r2+.05)]]+[1.96**2*p*(1-p)/.05**2]))
     ss.append(dict(**qout[-1],相关=mode,R2=r2,折算=round(np.median(eff)),参照=round(np.median(req)),达标百分比=round(100*np.mean(eff>=req),2)))
save(G/'模型人数.csv',qout);save(G/'压力测试.csv',ss);save(G/'探索重叠.csv',plus)
print('checks passed')
