from base import *
import numpy as np
X=list(read(U.parent/'review13/private/趋势核对.csv'));ss=[];details=[];st=[]
seen={};a=list(read(P/'滚动审查.csv'))
changes={(x['库'],x['id'],x['小时']) for x in a if x['试算']=='1'}
for x in a:
 t=float(x['滚动']) if x['试算']=='1' else float(x['首发'])
 if t<math.inf:seen.setdefault((x['库'],x['id']),set()).add(t)
print('multi',sum(len(z)>1 for z in seen.values()))
for x in X:
 if (x['库'],x['id'],x['时点']) in changes:x['候选']=x['可观察']='1'
 x['上限']=x['基础']
for d in 'ME':
 for h in ['6','12','24','48','合并']:
  g=[x for x in X if x['库']==d and h in ('合并',x['时点'])]
  un=[x for x in g if x['状态']=='升压未决']
  st.append(dict(库=d,时点=h,未决=len(un),涉及人数=len({x['id'] for x in un}),基础可用=sum(int(x['基础']) for x in un),趋势可用=sum(int(x['单项']) for x in un),肾疑点=sum(int(x['肾待核']) for x in un),未测=sum(int(x['未测']) for x in un)))
  for mode in ['滚动']:
   a=[x for x in g if (x['强旁证']=='1' if mode=='强旁证' else x['可观察']=='1' or x['状态']=='升压未决' and (mode=='均启动' or mode=='均无启动' and not int(x['肾待核'])))]
   for col,k in [('全体',0),('基础',4),('单项',5),('双格',5),('放宽',5),('上限',5),('单项',4)]:
    z=[x for x in a if not k or x[col]=='1']
    mat=defaultdict(lambda:[0,0])
    for x in z:
     t=mat[x['id']];t[0]+=1;t[1]+=int(x['候选']) or int(mode=='均启动' and x['状态']=='升压未决')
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
save(G/'滚动预算.csv',[r for r in details if r['时点']=='合并' and r['资料'] in ['基础','单项']])
for r in details:
 if r['时点']=='合并' and r['R2']==.1 and r['相关']==.5:print(*r.values())
