from common import *
def fit(x,y,w,l=0):
 mu=np.average(x[:,1:],axis=0,weights=w);s=np.sqrt(np.average((x[:,1:]-mu)**2,axis=0,weights=w))
 a=np.column_stack([np.ones(len(x)),(x[:,1:]-mu)/s])
 b=np.zeros(x.shape[1]);D=np.eye(len(b))*l*w.sum();D[0,0]=0
 for _ in range(80):
  p=sig(a@b);q=np.linalg.solve(a.T@((p*(1-p)*w)[:,None]*a)+D,a.T@(w*(y-p))-D@b)
  b+=q
  if abs(q).max()<1e-9:break
 else:raise ArithmeticError()
 b[1:]/=s;b[0]-=mu@b[1:]
 return b
def checkfit(i):
 o,b=rep(i);w=o[:,0];y=M[:,2]
 for f in range(0 if not i else 1,6):
  for k in range(3):
   ix=(M[:,1]!=f)&((M[:,3]>0) if k else True)
   x=X[:,:5+(k==2)];l=b[f,k,0]
   if k:
    folds=M[:,1] if f==0 else M[:,8+f]
    loss=[]
    for v in np.logspace(1,-5,25):
     ls=0
     for j in range(1,6):
      tr=ix&(folds!=j);va=ix&(folds==j)
      assert not set(M[tr,0])&set(M[va,0])
      pred=x[va]@fit(x[tr],y[tr],w[tr],v)
      ls+=w[va]@np.logaddexp(0,pred*(1-2*y[va]))
     loss.append(ls)
    assert np.isclose(l,np.logspace(1,-5,25)[np.argmin(loss)])
   c=fit(x[ix],y[ix],w[ix],l)
   assert np.allclose(c,b[f,k,1:1+len(c)],atol=1e-7)
   if f:assert np.allclose(x[M[:,1]==f]@c,o[M[:,1]==f,k+1],atol=1e-7)
if __name__=='__main__':
 for i in [0,1,99]:checkfit(i)
 z=[];mod=[];base=[]
 for f in range(6):
  for k in range(3):
   l=B[f,k,0];u=B[f,k,1:];beta=u[1:]/[20,5,3,15,1]
   mod.append(dict(留出折=f,模型=names[k],惩罚=l,截距=u[0]-beta@[80,20,97,20,0],心率=beta[0],呼吸频率=beta[1],血氧=beta[2],小时=beta[3],趋势=beta[4]))
 save(G/'系数.csv',mod)
 for d,a,p,grp in [('M',M,sig(O[:,1:]),'内部'),('E',E,sig(V),'外部')]:
  y=a[:,2];t=a[:,3].astype(bool)
  for r,u in zip(src(d),p):
   z.append(dict(库=d,id=r['id'],时点=r['时点'],折=r['折'],事件=r['候选'],普通四=u[0],岭四=u[1] if int(r['单项']) else '',岭五=u[2] if int(r['单项']) else ''))
  for k in range(3):
   s=t if k else np.ones(len(t),bool)
   b=p[s,k];e=y[s];diff=b[e==1,None]-b[e==0];auc=((diff>0)+.5*(diff==0)).mean()
   tab={x['指标']:float(x['估计']) for x in rows(G/(grp+'.csv')) if x['模型']==names[k] and x['时点']=='联合'}
   assert abs(tab['AUROC']-auc)<1e-10 and abs(tab['Brier']-np.mean((b-e)**2))<1e-10
  ref=np.array([M[M[:,1]!=f,2].mean() for f in a[:,1]])
  base.append(dict(库=d,常数Brier=np.mean((ref-y)**2),模型Brier=np.mean((p[:,0]-y)**2)))
 save(P/'预测.csv',z);save(G/'基准.csv',base);print('verified',base)
