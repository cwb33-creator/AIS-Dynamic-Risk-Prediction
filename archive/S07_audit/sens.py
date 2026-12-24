from audit import *
out=[]
def aucs(y,p,w):
 i=np.argsort(-p);k=np.r_[np.diff(p[i])!=0,True];t=np.cumsum((w*y)[i])[k];n=np.cumsum(w[i])[k];a=n-t
 return 1-(np.diff(np.r_[0,t])@(a+np.r_[0,a[:-1]]))/(2*t[-1]*a[-1])
for d,unit in [('M','id'),('E','id'),('E','站点')]:
 r=[x for x in snap.values() if x['库']==d and x['配对']=='1'];a=[ext[key(x)] for x in r]
 ix=np.unique([x[unit] for x in r],return_inverse=True)[1];n=ix.max()+1
 y=arr(a,'事件');c=arr(r,'cr');pr=np.column_stack([arr(a,'M0'),arr(a,'M1')]);z=np.load(E/'private/logits.npz')[d]
 assert np.max(abs(pr-1/(1+np.exp(-z[:,:2]))))<1e-9
 tests={'全部':c>0,'去高端':c<=hi,'中央98%':(c>=lo)&(c<=hi),'低于1.5':c<1.5,'至少1.5':c>=1.5}
 b=[]
 for i in range(2001):
  if not i:w=np.ones(len(r));p=pr
  elif d=='M':
   tmp=np.load(E/'private/boot'/f'{i}.npy');w=tmp[:,0];p=1/(1+np.exp(-tmp[:,1:3]))
  else:
   w=np.bincount(np.random.default_rng((528000 if unit=='id' else 508000)+i).integers(n,size=n),minlength=n)[ix].astype(float);p=pr
  err=(p[:,1]-y)**2-(p[:,0]-y)**2
  row=[]
  for tag,I in tests.items():
   u=w*I
   row.append([aucs(y,p[:,1],u)-aucs(y,p[:,0],u),u@err/u.sum(),u@err/w.sum()])
  b.append(row)
 v=np.array(b)
 for j,tag in enumerate(tests):
  for k,metric in enumerate(['AUROC差','Brier差','Brier总体贡献']):
   x=v[:,j,k];assert np.isfinite(x).all()
   l,h=np.percentile(x[1:],[2.5,97.5])
   if j==0 and unit=='id' and k<2:
    ref=next(t for t in pa if t['库']==d and t['比较']=='M1 - M0' and t['指标']==metric[:-1])
    assert abs(l-ref['下限'])+abs(h-ref['上限'])<1e-8
   out.append(dict(库=d,单位='患者' if unit=='id' else '医院',情景=tag,指标=metric,差值=x[0],下限=l,上限=h))
   if d=='E' and unit=='id' and j>0:print(tag,metric,*np.round([x[0],l,h],6))
save('敏感性区间',out)
