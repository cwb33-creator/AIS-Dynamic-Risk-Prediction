from pairs import *
import numpy as np
data=list(read(P/'候选.csv'));rng=np.random.default_rng(81217)
assert len(data)==len({(x['id'],x['库'],x['小时'],x['方案']) for x in data})
res=[];sim=[]
for d in 'ME':
 old=[x for x in data if x['库']==d and x['方案']=='原四项']
 ref={(r['id'],r['小时']):r['事件'] for r in read(R/'复核.csv') if r['库']==d and r['风险']=='1'}
 assert {(r['id'],r['小时']):r['信号'] for r in old}==ref
 for label in dict.fromkeys(x['方案'] for x in data):
  z=[x for x in data if x['库']==d and x['方案']==label]
  for h in ['6','12','24','48','去重']:
   a=[x for x in z if h in ('去重',x['小时'])];g=[x for x in a if int(x['完整'])]
   def ids(a,key='id'):return {r['id'] for r in a if r[key]!='0'}
   so=ids(a,'信号');prior=ids([r for r in old if h in ('去重',r['小时'])],'信号')
   res.append(dict(库=d,方案=label,小时=h,风险=len(ids(a)),信号=len(so),增=len(so-prior),减=len(prior-so),可用人数=len(ids(g)),可用信号人数=len(ids(g,'信号')),可用行=len(g),可用信号行=sum(int(r['信号']) for r in g)))
  if d=='E':continue
  ix={i:j for j,i in enumerate(sorted(ids(g)))};n=len(ix);mat=np.zeros((n,8))
  for x in g:
   row=ix[x['id']];j=['6','12','24','48'].index(x['小时']);mat[row,j]=1;mat[row,j+4]=int(x['信号'])
  pats,freq=np.unique(mat,axis=0,return_counts=True)
  b=np.random.default_rng(81217).multinomial(n,freq/n,size=4000)
  m=pats[:,:4].sum(axis=1);ev=pats[:,4:].sum(axis=1)
  N=b@m;E=b@ev;p=E/N
  v=b@(ev**2)-2*p*(b@(ev*m))+p**2*(b@(m**2))
  for mode,eff in [('经验',N*N*p*(1-p)/v),('相关0.5',N*N/(N+.5*(b@(m*m)-N)))]:
   for r2 in [.05,.1,.15]:
    mx=1-np.exp(2*(p*np.log(p)+(1-p)*np.log(1-p)))
    req=np.ceil(np.maximum.reduce([4/((s-1)*np.log(1-r2*mx/s)) for s in [.9,r2/(r2+.05)]]+[1.96**2*p*(1-p)/.05**2]))
    sim.append(dict(方案=label,人数=n,信号人数=len(ids(g,'信号')),相关=mode,R2=r2,折算=round(np.median(eff)),需求=round(np.median(req)),达标率=round(100*np.mean(eff>=req),2)))
save(G/'比较.csv',res);save(G/'四参数.csv',sim)
print('QA passed')
