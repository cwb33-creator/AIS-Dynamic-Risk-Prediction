import numpy as np
def sig(z):return 1/(1+np.exp(-np.clip(z,-500,500)))
def fit(x,y,w):
 m=w@x/w.sum();s=np.sqrt(w@((x-m)**2)/w.sum());a=np.column_stack([np.ones(len(x)),(x-m)/s])
 p=w@y/w.sum()
 if not 0<p<1:raise ArithmeticError()
 b=np.zeros(a.shape[1]);b[0]=np.log(p/(1-p))
 for j in range(70):
  p=sig(a@b);delta=np.linalg.solve(a.T@((w*p*(1-p))[:,None]*a),a.T@(w*(y-p)))
  b+=delta/max(1,max(abs(delta)))
  if max(abs(delta))<1e-8:break
 else:raise ArithmeticError()
 b[1:]/=s;b[0]-=m@b[1:]
 return b
met=['AUROC','AUPRC','Brier','校准截距','校准斜率','平均预测','事件率']
def score(y,z,w):
 n=w.sum();t=w*y;N=t.sum();neg=n-N
 if min(N,neg)==0:return [np.nan]*7
 o=np.argsort(-z);s=z[o];cw=np.cumsum(w[o]);ct=np.cumsum(t[o]);keep=np.r_[s[:-1]!=s[1:],True]
 tp=ct[keep];tot=cw[keep];tp0=np.r_[0,tp[:-1]];fp=tot-tp
 auc=1-((tp-tp0)@(fp+np.r_[0,fp[:-1]]))/(2*N*neg)
 ap=(tp-tp0)@(tp/np.maximum(1,tot))/N
 p=sig(z);br=w@((p-y)**2)/n
 m=w@p/n
 b=0.
 for j in range(35):
  q=sig(z+b);h=w@(q*(1-q))
  if h<1e-10:break
  u=(N-w@q)/h;b+=np.clip(u,-2,2)
  if abs(u)<1e-8:break
 if h<1e-10 or j==34:b=np.nan
 # centered calibration design
 r=z-w@z/n;beta=0.;alpha=np.log(N/neg);slope=np.nan
 for j in range(40):
  q=sig(alpha+beta*r);v=w*q*(1-q);g=t-w*q
  aa=v.sum();ab=v@r;bb=(v*r)@r;det=aa*bb-ab*ab
  if det<1e-11:break
  e=g.sum();f=g@r
  da=(bb*e-ab*f)/det;db=(aa*f-ab*e)/det
  scale=max(1,abs(da)/3,abs(db)/3)
  alpha+=da/scale;beta+=db/scale
  if max(abs(da),abs(db))<1e-7:slope=beta;break
 if np.isnan(slope):
  # damped Newton with likelihood line search
  c=np.array([np.log(N/neg),0.]);u=np.column_stack([np.ones(len(r)),r]);yy=1-2*y
  for _ in range(80):
   f=u@c;q=sig(f);gr=u.T@(t-w*q)
   if max(abs(gr))<1e-8:
    slope=c[1];break
   try:dc=np.linalg.solve(u.T@((w*q*(1-q))[:,None]*u),gr)
   except np.linalg.LinAlgError:break
   loss=w@np.logaddexp(0,yy*f)
   for j in range(32):
    cc=c+dc*2.**(-j)
    if w@np.logaddexp(0,yy*(u@cc))<=loss+1e-12:break
   c=cc
 return [auc,ap,br,b,slope,m,N/n]
