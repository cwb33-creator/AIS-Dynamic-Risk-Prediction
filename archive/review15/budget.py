from base import *
import numpy as np
X=list(read(P/'候选分析队列.csv'));details=[];ss=[]
assert not any(x['正式裁定'] for x in X)
for d in ['M']:
 for h in ['联合']:
  for mode in ['滚动','原定义','留出1','留出2','留出3','留出4','留出5']:
   a=[x for x in X if x['库']==d and (not mode.startswith('留出') or x['折']!=mode[-1]) and (mode!='原定义' or x['固定可用']=='1')]
   for col,k in [('基础',4),('单项',5),('单项',4)]:
    z=[x for x in a if x[col]=='1']
    mat=defaultdict(lambda:[0,0])
    for x in z:
     t=mat[x['id']];t[0]+=1;t[1]+=int(x['固定信号' if mode=='原定义' else '候选'])
    m,e=np.array(list(mat.values())).T;n=len(m)
    info=dict(库=d,时点=h,处置=mode,资料=col,参数=k,人数=n,事件人数=int(sum(e>0)),行=sum(m),信号=sum(e),信号率=round(100*sum(e)/sum(m),3))
    ss.append(info)
    if d=='E' or not k:continue
    pats,f=np.unique(np.stack([m,e],1),axis=0,return_counts=True)
    b=np.random.default_rng(81217).multinomial(n,f/n,size=4000);m,e=pats.T
    N=b@m;p=(b@e)/N
    assert np.all((p>0)&(p<1))
    mx=1-np.exp(2*(p*np.log(p)+(1-p)*np.log(1-p)))
    for rho in [.25,.5,1]:
     eff=N*N/(N+rho*(b@(m*m)-N))
     minr=.9*(1-np.exp(-10*k/np.floor(eff)))/mx
     thresh=np.quantile(minr,.90)
     for r2 in [.05,.075,.10,.125,.15]:
      req=np.ceil(np.maximum.reduce([k/((s-1)*np.log(1-r2*mx/s)) for s in [.9,r2/(r2+.05)]]+[1.96**2*p*(1-p)/.05**2]))
      details.append(dict(**info,相关=rho,R2=r2,折算=round(np.median(eff)),需求=round(np.median(req)),达标率=round(100*np.mean(eff>=req),2),收缩门槛90=round(thresh,4),情景人数90=math.ceil(n*np.quantile(req/eff,.9))))
save(G/'参数预算.csv',details)
for r in details:
 if r['相关']==.5 and r['R2']==.1:print(*r.values())
for k in ['基础','单项']:
 a=[x for x in read(G/'五折.csv') if x['资料']==k and x['用途']=='验证' and x['时点']!='联合']
 print(k,min(int(x['事件人数']) for x in a),max(int(x['事件人数']) for x in a))
