from check import *
rng=np.random.default_rng(302)
def arr(k):return np.array([x[k] for x in X])
y=arr('候选').astype(int);g=np.array(list(map(num,arr('总分12'))));a=arr('a');b=arr('b');m0=arr('pred').astype(float)
out=[];cal=[];dc=[];ci=[];boot=[];sites=[]
def auc(s,y,w):
 o=np.argsort(s);v=s[o];i=np.r_[v[1:]!=v[:-1],True];tp=np.cumsum((w*y)[o])[i];fp=np.cumsum((w*(1-y))[o])[i]
 return np.diff(np.r_[0,tp])@(fp+np.r_[0,fp[:-1]])/(2*tp[-1]*fp[-1]) if tp[-1]*fp[-1] else np.nan
def row(d,name,z,p=a):
 if not z.sum():return
 t=y[z];w=np.ones(len(t))
 out.append([d,name,len(t),len(set(arr('id')[z])),sum(t),t.mean(),p[z].mean(),b[z].mean(),auc(p[z],t,w),auc(b[z],t,w),np.mean((b[z]-t)**2-(p[z]-t)**2)])
 print(d,name,len(t),sum(t),*[round(k,4) for k in out[-1][7:]])
def nb(t,p,k):return (p>=k)*(t-k)/(1-k)
for d in 'ME':
 h=arr('库')==d;z=h&(g>0)
 for name,v in [('可用',z),('缺失',h&~z),('有镇静线索',z&(arr('sed')==1)),('气管线索',z&(arr('tube')==1)),('排两项',z&(arr('sed')==0)&(arr('tube')==0)),('低分',z&(g<=8)),('高分',z&(g>8)),('肾',z&((y==0)|(arr('首项')=='肾'))),('非肾',z&(arr('首项')!='肾'))]:row(d,name,v)
 if d=='E':
  cv=np.zeros(len(X));nums=[]
  for j in set(arr('站点')[h]):
   mask=h&(arr('站点')==j);cv[mask]=z[mask].mean()
   t=y[z&mask];n=sum(t)*sum(1-t)
   if n:nums.append([n,auc(a[z&mask],t,np.ones(len(t))),auc(b[z&mask],t,np.ones(len(t)))])
  r=np.array(nums);print('within',len(r),np.average(r[:,1:],weights=r[:,0],axis=0))
  for name,v in [('无',cv==0),('部分',(cv>0)&(cv<.8)),('高',cv>=.8)]:
   f=h&v;sites.append([name,len(set(arr('站点')[f])),sum(f),sum(f&z),sum(y[f]),sum(y[f&z])]);row(d,name,f,m0)
 for tag,mask,ref in [('共同',z,a),('回退',h,m0)]:
  t=y[mask];p=ref[mask];q=b[mask]
  for model,s in [('Ref',p),('M3',q)]:
   for idx in np.array_split(np.argsort(s),8):cal.append([d,tag,model,len(idx),s[idx].mean(),t[idx].mean()])
  for k in np.arange(1,201)/1000:dc.append([d,tag,k,nb(t,p,k).mean(),nb(t,q,k).mean(),(t.mean()-k)/(1-k)])
  ks=[.02,.05,.1,.15];D=np.column_stack([nb(t,q,k)-nb(t,p,k) for k in ks])
  for unit in (['id','站点'] if d=='E' else ['id']):
   ix=np.unique(arr(unit)[mask],return_inverse=True)[1];n=max(ix)+1
   R=np.zeros((2000,5));group=np.zeros((n,5));np.add.at(group,ix,np.column_stack((D,np.ones(len(t)))))
   for j in range(2000):
    w=np.bincount(rng.integers(n,size=n),minlength=n);r=w@group;R[j,:4]=r[:4]/r[4]
    if tag=='共同':R[j,4]=auc(q,t,w[ix])
   if tag=='共同' and unit=='id':boot.append(R[:,4])
   for j,k in enumerate(ks):ci.append([d,tag,unit,k,D[:,j].mean(),*np.percentile(R[:,j],[2.5,97.5])])
print('gap',np.percentile(boot[1]-boot[0],[2.5,97.5]),sites)
save('诊断','库 层 时点 人数 事件 观察 参照预测 M3预测 参照AUC M3AUC Brier差',out)
save('医院覆盖','覆盖 医院 时点 有评分 事件 有评分事件',sites)
save('校准','库 人群 模型 时点 预测 观察',cal)
save('DCA','库 人群 阈值 参照 扩展 全部',dc)
save('净获益差','库 人群 单位 阈值 差 下限 上限',ci)
save('跨库差','下限 上限',[np.percentile(boot[1]-boot[0],[2.5,97.5])])
save('院内比较','医院 参照 扩展',[[len(r) if False else len(nums),*np.average(np.array(nums)[:,1:],weights=np.array(nums)[:,0],axis=0)]])
