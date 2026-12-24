from model import *
pop=np.load(P/'logits.npz');out=[]
for g in ['内部','外部','医院']:
 x=M if g=='内部' else E
 a=np.array(x.rows)[x.ok];y=x.y[x.ok]
 get=lambda k:np.array([r[k] for r in a])
 ids=np.unique(get('站点' if g=='医院' else 'id'),return_inverse=True)[1];n=ids.max()+1
 alt=np.isin(get('替代'),['可比未再达标','无可比对'])
 yy=np.where(alt,get('含后续非肾').astype(float),y)
 keep=~alt|(yy==1)|((get('替代')=='可比未再达标')&(get('非肾不明')=='0'))
 res=[]
 for i in range(2001):
  if not i:w=np.ones(len(y));z=pop['M' if g=='内部' else 'E']
  elif g=='内部':
   tmp=np.load(P/'boot'/f'{i}.npy');w=tmp[:,0];z=tmp[:,1:]
  else:
   w=np.bincount(np.random.default_rng((508000 if g=='医院' else 528000)+i).integers(n,size=n),minlength=n)[ids]
  err=(sig(z)-yy[:,None])**2
  b=(w[keep]@err[keep])/sum(w[keep])
  res.append(b[1:3]-b[0])
 v=np.array(res)
 for j in range(2):
  lo,hi=np.percentile(v[1:,j],[2.5,97.5]);r=dict(方法=g,模型=names[j+1],行=keep.sum(),事件=int(yy[keep].sum()),差=v[0,j],下限=lo,上限=hi);print(*r.values());out.append(r)
save(G/'参照移除.csv',out)
