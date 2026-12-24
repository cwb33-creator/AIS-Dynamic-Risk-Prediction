from base import *
import numpy as np
q=list(read(P/'独立核验.csv'))
raw={(r['库'],r['id'],r['时点']):r for r in read(U.parent/'S06_E02/private/核对.csv')}
for r in read(U.parent/'review12/private/候选状态.csv'):
 k=r['库'],r['id'],r['时点']
 if k in raw:raw[k]['分类']=r['分类']
F=[];B=[];G0=[]
for d in 'ME':
 a=[x for x in q if x['库']==d and x['修订MAP']]
 for x in a:
  r=raw[d,x['id'],x['时点']]
  x['排线索']=int(x['额外线索']=='1' and r['分类']!='短时未达标')
  x['未决合并']=int(int(x['未决']) or x['排线索'])
 print(d,Counter((x['首肾'],x['线索源'],raw[d,x['id'],x['时点']]['分类']) for x in a if int(x['额外线索'])))
 for h in ['联合','6','12','24','48']:
  z=[x for x in a if h in ('联合',x['时点'])]
  cnt=lambda y:len({r['id'] for r in y})
  ids=lambda k:cnt([x for x in z if int(x[k])])
  n=lambda k:sum(int(x[k]) for x in z)
  base=dict(库=d,时点=h,人=cnt(z),行=len(z),事件人=ids('事件'),事件=n('事件'),首肾=n('首肾'),非肾人=ids('非肾'),非肾=n('非肾'),无事件=len(z)-n('事件'),全程非肾=n('含后续'),不明确=n('未决合并'),额外=n('排线索'))
  G0.append(base)
  if h=='联合':print(base)
  if d=='M':
   for f in '12345':
    tr=[x for x in z if x['折']!=f];te=[x for x in z if x['折']==f]
    assert not {x['id'] for x in te}&{x['id'] for x in tr}
    for tag,w in [('训练',tr),('验证',te)]:
     v=np.array([[float(raw[d,x['id'],x['时点']][k]) for k in ['hr','rr','spo','时点']]+[np.log2(float(raw[d,x['id'],x['时点']]['cr'])),float(x['修订MAP'])] for x in w])
     if tag=='训练' and h=='联合':
      for j in [4,5]:
       m=v[:,[0,1,2,3,j]];assert np.linalg.matrix_rank(np.column_stack([np.ones(len(w)),m]))==6
     F.append(dict(时点=h,折=f,用途=tag,人数=cnt(w),事件人=cnt([x for x in w if int(x['事件'])]),非肾人=cnt([x for x in w if int(x['非肾'])]),非肾行=sum(int(x['非肾']) for x in w)))
 if d=='E':continue
 for j in ['全体','1','2','3','4','5']:
  for label in ['事件','非肾']:
   g=defaultdict(lambda:[0,0])
   for x in a:
    if x['折']==j or (label=='非肾' and x['未决合并']):continue
    g[x['id']][0]+=1;g[x['id']][1]+=int(x[label])
   n=len(g);pat,freq=np.unique(np.array(list(g.values())),axis=0,return_counts=True)
   wt=np.random.default_rng(81217).multinomial(n,freq/n,size=4000);m,e=pat.T;N=wt@m;p=(wt@e)/N
   mx=1-np.exp(2*(p*np.log(p)+(1-p)*np.log1p(-p)))
   for rho in [.25,.5,1]:
    eff=N*N/(N+rho*(wt@(m*m)-N))
    for k in [4,5,6]:
     for r in [.05,.1,.15]:
      need=np.ceil(np.maximum.reduce([k/((s-1)*np.log(1-r*mx/s)) for s in [.9,r/(r+.05)]]+[1.96**2*p*(1-p)/.05**2]))
      b=dict(留出折=j,标签=label,参数=k,相关=rho,R2=r,人数=n,折算=round(np.median(eff)),需求=round(np.median(need)),达标率=round(100*np.mean(eff>=need),2),规划人数=math.ceil(n*np.quantile(need/eff,.9)))
      B.append(b)
      if rho==.5 and r==.1 and (j=='全体' or label=='事件' and k==5):print(*b.values())
save(G/'修订口径.csv',G0);save(G/'五折.csv',F);save(G/'规划情景.csv',B)
print('zero',Counter(x['时点'] for x in F if x['非肾人']==0))
