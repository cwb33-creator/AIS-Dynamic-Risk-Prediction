from bias import *
def sim():
 rng=np.random.default_rng(4162026);res=[];cov=[];pro=[]
 for d in 'ME':
  with open(A/(d+'.pkl'),'rb') as file:Z,_,_=pickle.load(file)
  data=[x for x in rows(F/'联合设计.csv') if x['库']==d]
  for a in data:
   z=Z.get((a['id'],int(a['小时'])*60),{})
   def ok(k):
    l,u,mask=z.get(k,(0,0,0))
    return mask.bit_count()>=3 and u-l>=120
   a['强']=int(all(ok(k) for k in ['hr','rr','spo']))
   assert int(a['强'])<=int(a['趋势'])
  for h in ['6','12','24','48','全']:
   s=[x for x in data if h in ('全',x['小时'])]
   cov.append(dict(库=d,小时=h,N=len(s),双小时=sum(int(a['趋势']) for a in s),三小时跨度=sum(a['强'] for a in s),三小时有信号=sum(a['强']*int(a['信号']) for a in s)))
  for name,inc,y in [('全风险',None,'信号'),('双小时','趋势','信号'),('三小时跨度','强','信号'),('严支持三小时','强','严'),('最近基线三小时','强','最近'),('仅复测','复测','信号')]:
   z=[a for a in data if inc==None or int(a[inc])]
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
   for scale in ([1,1.5,2,2.5,3] if name=='三小时跨度' else [1]):
    b=rng.multinomial(round(n*scale),cnt/n,size=trials).astype(float)
    m=pat[:,:4].sum(1);ev=pat[:,4:].sum(1)
    N=b@m;E=b@ev;p=E/N;people=b@(ev>0)
    # intercept information estimated from individual influence for record signal prevalence
    v=b@(ev**2)-2*p*(b@(m*ev))+p*p*(b@(m**2))
    emp=N*N*p*(1-p)/v
    for rho in ['经验',.25,.5,.75]:
     if scale!=1 and rho!='经验':continue
     eff=emp if rho=='经验' else N*N/(N+rho*(b@(m*m)-N))
     for k in (4,5,6,7,9):
      for r2 in ([.05,.10,.15] if rho=='经验' and scale==1 else [.1]):
       mx=1-np.exp(2*(p*np.log(p)+(1-p)*np.log(1-p)))
       req=np.ceil(np.maximum.reduce([k/((s-1)*np.log(1-r2*mx/s)) for s in [.90,r2/(r2+.05)]]+[1.96**2*p*(1-p)/.05**2]))
       def q(x,r=.5):return round(float(np.quantile(x,r)))
       res.append(dict(情景=name,倍数=scale,患者=round(n*scale),信号人数中位=q(people),信号下界=q(people,.025),信号上界=q(people,.975),相关=rho,参数=k,R2=r2,有效量=q(eff),需求=q(req),达标百分比=round(100*np.mean(eff>=req),2)))
 save(T/'模拟.csv',res);save(T/'趋势覆盖.csv',cov);save(T/'外部样本.csv',pro)
if __name__=='__main__':sim()
