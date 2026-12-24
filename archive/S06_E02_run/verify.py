from scores import *
from collections import Counter
pop=np.load(P/'logits.npz')
def fit2(a,y,w):
 a=np.column_stack([np.ones(len(y)),a]);b=np.zeros(a.shape[1])
 for j in range(100):
  p=sig(a@b);v=w*p*(1-p)
  sw=np.sqrt(v);q=np.linalg.lstsq(sw[:,None]*a,sw*(a@b+(y-p)/np.maximum(p*(1-p),1e-30)),rcond=None)[0]
  if np.max(abs(q-b))<1e-9:return q
  b=q
 raise ArithmeticError()
for i in [0,3,18,70,300]:
 if i:
  ar=np.load(P/'boot'/f'{i}.npy');w=np.bincount(np.random.default_rng(829000+i).integers(M.n,size=M.n),minlength=M.n)[M.id]
  assert np.array_equal(w[M.ok],ar[:,0])
 else:w=np.ones(len(M.y))
 for f in range(0 if i==0 else 1,6):
  for k,a in enumerate(M.z):
   tr=(M.f!=f)&(M.ok if k else True)
   c=fit2(a[tr],M.y[tr],w[tr]);x=E if not f else M
   sel=(x.f[x.ok]==f)
   true=(ar[:,1:] if i else pop['M' if f else 'E'])[sel,k]
   assert np.max(np.abs(c[0]+x.z[k][x.ok][sel]@c[1:]-true))<1e-6
# patient-equivalent refit, frozen label
cm,ce,co=train(1/np.bincount(M.id)[M.id],True)
out=[];cal=[]
for d,x,pp in [('M',M,cm),('E',E,ce)]:
 a=np.array(x.rows)[x.ok];y=x.y[x.ok];z=pop[d]
 get=lambda k:np.array([v[k] for v in a])
 one=np.ones(len(y),bool);w=np.ones(len(y));ww=1/np.bincount(x.id[x.ok])[x.id[x.ok]]
 for k,name in enumerate(names):
  pr=sig(z[:,k]);yt=pr[y==1,None]-pr[y==0]
  tab={r['指标']:float(r['估计']) for r in read(G/'验证.csv') if r['方法']==('内部' if d=='M' else '外部') and r['范围']=='联合' and r['模型']==name}
  assert abs(tab['AUROC']-((yt>0)+.5*(yt==0)).mean())<1e-9
  assert abs(tab['Brier']-np.mean((pr-y)**2))<1e-10
  for j,t in enumerate(np.array_split(pr.argsort(),5)):cal.append(dict(库=d,模型=name,组=j+1,时点=len(t),事件=int(y[t].sum()),预测=pr[t].mean(),观察=y[t].mean()))
 # removal changes label only for AKI-first, no alternative comparison or unresolved support omitted unless independent evidence
 alt=(get('替代')=='无可比对')|(get('替代')=='可比未再达标')
 revised=np.where(alt,get('含后续非肾').astype(float),y)
 valid=(~alt)|(revised==1)|((get('替代')=='可比未再达标')&(get('非肾不明')=='0'))
 cases=[('主分析',one,y,z,w),('参照移除诊断',valid,revised,z,w),('固定基线',get('固定可用')=='1',get('固定信号').astype(float),z,w),('仅无创',get('无创2')=='1',y,z,w),('有复测',get('未测')=='0',y,z,w),('未复测',get('未测')=='1',y,z,w),('提前活出',get('早退')=='1',y,z,w),('未提前活出',get('早退')=='0',y,z,w),('患者加权训练评价',one,y,pp[x.ok],ww)]
 for label,sel,truth,pred,wt in cases:
  r=np.array([score(truth[sel],pred[sel,k],wt[sel]) for k in range(4)])
  for k,name in enumerate(names):
   out.append(dict(库=d,情景=label,模型=name,行=sel.sum(),事件=int(truth[sel].sum()),AUROC=r[k,0],Brier=r[k,2],差=r[k,2]-r[0,2]))
  print(d,label,sel.sum(),int(truth[sel].sum()),np.round(r[1:3,2]-r[0,2],6))
save(G/'敏感性.csv',out);save(G/'校准.csv',cal)
guard();print('verified')
