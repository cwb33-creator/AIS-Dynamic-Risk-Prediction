from base05 import *
def collect():
 data=list(rows(L/'趋势核对.csv'))
 pre=defaultdict(set);bad=defaultdict(set)
 for x in rows(A/'Elab.csv'):
  if x['k']=='creatinine' and x['u']=='mg/dl' and float(x['v'])>0:
   t=float(x['t']);s=float(x['st'] or 'inf')
   if s<t:bad[x['id']].add(t)
   else:pre[x['id']].add((t,s))
 prev={(x['库'],x['id'],x['小时']):x for x in rows(Q/'联核.csv')}
 for x in data:
  d=x['库'];i=x['id'];h=int(x['小时'])*60
  p=prev[d,i,x['小时']]
  x['倒序']=int(d=='E' and any(h-10080<=t<=h for t in bad[i]))
  x['无可靠基线']=int(x['倒序'] and not any(h-10080<=t<=s<=h for t,s in pre[i]))
  x['状态']='直接信号' if int(x['信号']) else '肾或支持待核' if p['组别']=='肾证据疑点' or int(p['弱支持']) else '活出未测' if x['组']=='活出' and not int(x['复测']) else '活出已测' if x['组']=='活出' else '留满未测' if not int(x['复测']) else '留满末段复测' if int(x['末段']) else '留满仅早测'
  x['分层可用']=int(not x['倒序'] and x['状态'] in ['直接信号','活出已测','留满末段复测'])
  x['暂挂倍查']=int(not x['倒序'] and x['状态'] in ['直接信号','活出未测','活出已测','留满末段复测','留满仅早测'])
  assert int(x['基础'])>=int(x['单项'])>=int(x['综合'])
 assert len(data)==len({(x['库'],x['id'],x['小时']) for x in data})==7267
 save(L/'核验状态.csv',data)
 return data
def tables(data):
 out=[];summ=[];dist=[]
 for d in 'ME':
  for h in ['6','12','24','48','合计']:
   a=[x for x in data if x['库']==d and h in ('合计',x['小时'])]
   c=Counter(x['状态'] for x in a)
   out.append(dict(库=d,时点=h,总行=len(a),**{k:c[k] for k in '直接信号 肾或支持待核 活出未测 活出已测 留满未测 留满仅早测 留满末段复测'.split()},基线倒序=sum(x['倒序'] for x in a),无可靠基线=sum(x['无可靠基线'] for x in a)))
   for k in ['基础','单项','综合']:
    z=[x for x in a if int(x[k])]
    cnt=lambda a,key:len({x['id'] for x in a if int(x[key])})
    summ.append(dict(库=d,时点=h,方案=k,行=len(z),覆盖=rate(len(z),len(a)),患者=cnt(z,k),信号行=sum(int(x['信号']) for x in z),信号患者=cnt(z,'信号'),排基线倒序行=sum(not x['倒序'] for x in z),排基线倒序信号患者=cnt([x for x in z if not x['倒序']],'信号'),较严观测行=sum(x['分层可用'] for x in z)))
   for k in K+['动态幅度']:
    v=np.array([float(x[k]) for x in z])
    dist.append(dict(库=d,时点=h,变量=k,N=len(v),P25=round(np.quantile(v,.25),3),中位=round(np.median(v),3),P75=round(np.quantile(v,.75),3),零比例=rate(sum(v==0),len(v))))
 save(O/'观察状态.csv',out);save(O/'方案覆盖.csv',summ);save(O/'指标分布.csv',dist)
def sim(data):
 rng=np.random.default_rng(4162026);res=[];pro=[]
 for d in 'M':
  for inc in ['基础','单项','综合']:
   for alt,y in [('原筛查','信号'),('严格支持','严'),('最近基线','最近'),('观察较严','信号')]:
    name=inc+alt
    z=[a for a in data if a['库']==d and int(a[inc]) and (alt!='观察较严' or a['分层可用'])]
    ids=sorted(set(x['id'] for x in z));ix={v:k for k,v in enumerate(ids)};n=len(ids)
    Y=np.zeros((n,4));R=np.zeros_like(Y)
    for a in z:
     i=ix[a['id']];j=[6,12,24,48].index(int(a['小时']));R[i,j]=1;Y[i,j]=int(a[y])
    assert R.sum()==len(z)
    if d=='E':
     pro.append(dict(情景=name,患者=n,行=len(z),信号=int(Y.sum()),信号人数=int((Y.sum(1)>0).sum())))
     continue
    # pattern bootstrap preserving availability, exit and observed joint signals
    pat,cnt=np.unique(np.c_[R,Y],axis=0,return_counts=True)
    trials=4000
    for scale in ([1,1.5,2,2.5,3] if False else [1]):
     b=rng.multinomial(round(n*scale),cnt/n,size=trials).astype(float)
     m=pat[:,:4].sum(1);ev=pat[:,4:].sum(1)
     N=b@m;E=b@ev;p=E/N;people=b@(ev>0)
     # intercept information estimated from individual influence for record signal prevalence
     v=b@(ev**2)-2*p*(b@(m*ev))+p*p*(b@(m**2))
     emp=N*N*p*(1-p)/v
     for rho in ['经验',.25,.5,.75]:
      if scale!=1 and rho!='经验':continue
      eff=emp if rho=='经验' else N*N/(N+rho*(b@(m*m)-N))
      for k in (4,5,6,7):
       for r2 in ([.05,.10,.15] if rho=='经验' and scale==1 else [.1]):
        mx=1-np.exp(2*(p*np.log(p)+(1-p)*np.log(1-p)))
        req=np.ceil(np.maximum.reduce([k/((s-1)*np.log(1-r2*mx/s)) for s in [.90,r2/(r2+.05)]]+[1.96**2*p*(1-p)/.05**2]))
        def q(x,r=.5):return round(float(np.quantile(x,r)))
        res.append(dict(情景=name,倍数=scale,患者=round(n*scale),信号人数中位=q(people),信号下界=q(people,.025),信号上界=q(people,.975),相关=rho,参数=k,R2=r2,有效量=q(eff),需求=q(req),达标百分比=round(100*np.mean(eff>=req),2)))
 
 save(O/'样本量.csv',res)
if __name__=='__main__':
 a=collect();tables(a);sim(a)
