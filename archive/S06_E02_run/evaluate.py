from scores import *
from multiprocessing import Pool
pop=np.load(P/'logits.npz')
pairs=[(1,0),(2,0),(1,3),(2,3),(1,2)]
desc=names+[names[j]+'−'+names[k] for j,k in pairs]
def setup(g):
 global D0,ix,n,y,gr,p0,cn,ds
 D0=M if g=='内部' else E
 r=np.array(D0.rows)[D0.ok];y=D0.y[D0.ok];p0=pop['M' if g=='内部' else 'E']
 ix=np.unique([x['站点'] if g=='医院' else x['id'] for x in r],return_inverse=True)[1];n=ix.max()+1
 def get(k):return np.array([x[k] for x in r])
 first=get('首项');renal=first=='肾';drug=first=='药';death=first=='死';only=get('仅同标本')=='1';certain=get('非肾不明')=='0'
 gr={'联合':np.ones(len(y),bool)}
 for h in ['6','12','24','48']:gr[h]=get('时点')==h
 gr['非肾首发']=(~renal)&certain;gr['全窗非肾']=certain;gr['去唯一依赖']=~only
 ds=(get('含后续非肾')=='1').astype(float)
 cn={'肾唯一':only,'肾其他':renal&~only,'药':drug,'死':death,'无事件':y==0}
 assert np.all(sum(cn.values())==1)
def run(t):
 g,i=t
 if i==0:w=np.ones(len(y));p=p0
 elif g=='内部':
  file=P/'boot'/f'{i}.npy'
  if not file.exists():return None
  a=np.load(file);w=a[:,0];p=a[:,1:]
 else:
  w=np.bincount(np.random.default_rng((508000 if g=='医院' else 528000)+i).integers(n,size=n),minlength=n)[ix].astype(float);p=p0
 ret=[]
 for m,I in gr.items():
  target=ds if m=='全窗非肾' else y
  arr=np.array([score(target[I],p[I,j],w[I]) for j in range(4)])
  ret.append(np.vstack([arr]+[arr[j]-arr[k] for j,k in pairs]))
 err=(sig(p)-y[:,None])**2
 gain=np.array([(w[I]@err[I])/w.sum() for I in cn.values()])
 return np.array(ret),gain
def block(t):
 g,first,last=t;setup(g)
 out=[]
 for i in range(first,last):
  r=run((g,i));out.append(r if r is not None else (np.full((8,9,7),np.nan),np.full((5,4),np.nan)))
 return np.array([x[0] for x in out]),np.array([x[1] for x in out])
def ci(a):
 l,h=np.nanpercentile(a[1:],[2.5,97.5]);return dict(估计=a[0],下限=l,上限=h,失败=int(np.isnan(a[1:]).sum()))
if __name__=='__main__':
 out=[];decomp=[]
 with Pool(8) as pool:
  for g in ['内部','外部','医院']:
   setup(g)
   bb=pool.map(block,[(g,i,min(i+100,2001)) for i in range(0,2001,100)])
   a=np.concatenate([b[0] for b in bb]);c=np.concatenate([b[1] for b in bb])
   assert np.allclose(c.sum(1),a[:,0,:4,2],equal_nan=True)
   for j,(m,I) in enumerate(gr.items()):
    for k,name in enumerate(desc):
     for u,v in enumerate(met):
      if m in ['全窗非肾','非肾首发'] and u>1:continue
      out.append(dict(方法=g,范围=m,模型=name,时点数=I.sum(),事件行=(ds if m=='全窗非肾' else y)[I].sum(),指标=v,**ci(a[:,j,k,u])))
   for j,(m,I) in enumerate(cn.items()):
    for k in [1,2]:
     decomp.append(dict(方法=g,分量=m,时点数=I.sum(),模型=names[k],**ci(c[:,j,k]-c[:,j,0])))
   print(g,'done')
 save(G/'验证.csv',out);save(G/'贡献.csv',decomp);print('max fail',max(x['失败'] for x in out))
