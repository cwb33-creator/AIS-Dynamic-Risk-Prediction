from common import *
import sys
grp=sys.argv[1];d='M' if grp=='内部' else 'E'
a=M if d=='M' else E
ix=np.unique([r['站点'] for r in src('E')],return_inverse=True)[1] if grp=='医院' else a[:,0].astype(int)
n=ix.max()+1
rng=np.random.default_rng(715 if grp=='医院' else 714)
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
H=['联合',6,12,24,48]
sel=[[np.flatnonzero(((a[:,7]==h) if h!='联合' else np.ones(len(a),bool)) & ((a[:,3]==1) if k else True)) for k in range(3)] for h in H]
A=np.full((2001,5,4,7),np.nan);Ls=[]
for i in range(2001):
 if d=='M':
  if not (P/'boot'/f'{i}.bin').exists():continue
  R,b=rep(i);w=R[:,0];p=R[:,1:];Ls.append(b[1:,1:,0])
 else:
  p=V;w=np.ones(len(a)) if not i else np.bincount(rng.integers(n,size=n),minlength=n)[ix].astype(float)
 for j in range(5):
  for k,I in enumerate(sel[j]):A[i,j,k]=score(a[I,2],p[I,k],w[I])
  A[i,j,3]=A[i,j,2]-A[i,j,1]
out=[]
for j,h in enumerate(H):
 for k,name in enumerate(names+['岭五减四']):
  I=sel[j][min(k,2)]
  for q,label in enumerate(met):
   b=A[1:,j,k,q];lo,hi=np.nanpercentile(b,[2.5,97.5])
   out.append(dict(重抽=grp,时点=h,模型=name,时点数=len(I),事件时点=int(a[I,2].sum()),指标=label,估计=A[0,j,k,q],下限=lo,上限=hi,失败=int(np.isnan(b).sum())))
save(G/(grp+'.csv'),out)
if Ls:
 l=np.array(Ls)[1:]
 for k in range(2):print('edge',k,np.sum(l[:,:,k]==10),np.sum(l[:,:,k]==1e-5),l.shape)
print(grp,'fail',max(x['失败'] for x in out))
