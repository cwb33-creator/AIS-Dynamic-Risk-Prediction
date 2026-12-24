from base import *
import numpy as np
data=list(read(P/'单源.csv'));res=[];size=[]
for d in 'ME':
 for name,sel in [('全组',lambda x:True),('仅原时点',lambda x:int(x['原'])),('暂挂仅宽',lambda x:not int(x['仅宽'])),('去肾疑点',lambda x:not int(x['肾疑点'])),('原时点及有直接通气',lambda x:int(x['原']) or int(x['直接'])),('普通呼吸重算',lambda x:d=='M' and int(x['普通'])),('去224690',lambda x:d=='M' and x['RR来源']=='0')]:
  if name=='去224690' and d=='E':continue
  for col in ['基础','单项','综合']:
   if name=='普通呼吸重算' and col!='单项':continue
   g=[x for x in data if x['库']==d and int(x[col]) and sel(x)]
   ix={i:j for j,i in enumerate(sorted({x['id'] for x in g}))};n=len(ix)
   for label in ['信号','严格']:
    mat=np.zeros((n,8))
    for x in g:
     j=[6,12,24,48].index(int(x['时点']));i=ix[x['id']]
     mat[i,j]=1;mat[i,j+4]=int(x[label])
    assert mat[:,:4].sum()==len(g)
    r=dict(库=d,范围=name,资料=col,口径=label,人数=n,信号人数=int(np.any(mat[:,4:],axis=1).sum()),行=len(g),信号行=int(mat[:,4:].sum()))
    size.append(r)
    if d=='E':continue
    pat,freq=np.unique(mat,axis=0,return_counts=True)
    b=np.random.default_rng(81217).multinomial(n,freq/n,size=4000)
    m=pat[:,:4].sum(1);ev=pat[:,4:].sum(1)
    N=b@m;E=b@ev;p=E/N
    v=b@(ev**2)-2*p*(b@(ev*m))+p*p*(b@(m**2))
    for mode,eff in [('经验',N*N*p*(1-p)/v),('相关0.5',N*N/(N+.5*(b@(m*m)-N)))]:
     for r2 in [.05,.10,.15]:
      mx=1-np.exp(2*(p*np.log(p)+(1-p)*np.log(1-p)))
      for k in ([4] if col=='基础' else [4,5]):
       req=np.ceil(np.maximum.reduce([k/((s-1)*np.log(1-r2*mx/s)) for s in [.9,r2/(r2+.05)]]+[1.96**2*p*(1-p)/.05**2]))
       res.append(dict(**r,参数=k,相关=mode,R2=r2,折算=round(np.median(eff)),需求=round(np.median(req)),达标率=round(100*np.mean(eff>=req),2),情景人数90=math.ceil(n*np.quantile(req/eff,.9))))
save(G/'样本量.csv',res);save(G/'模型人群.csv',size)
