from lock import *
import sys,csv
guard();sys.path.insert(0,str(L.resolve()))
from method import *
from fallback import route
R=list(csv.DictReader(open(L/'private/E03.csv',encoding='utf-8-sig')))
def arr(k):return np.array([x[k] for x in R])
def num(k):return np.array([float(x[k] or 0) for x in R])
y=num('候选');f=num('折');p=num('pred');M=arr('库')=='M';assert (f[M]>0).all()
rng=np.random.default_rng(31027)
def save(file,header,data):
 with open(file+'.csv','w',encoding='utf-8-sig',newline='') as o:
  w=csv.writer(o);w.writerow(header.split());w.writerows(data)
res=[];ci=[];coef=[]
def logit(v):return np.log(v/(1-v))
def evaluate(d,tag,mask,a,b,boot=False):
 t=y[mask];u=a[mask];v=b[mask];w=np.ones(len(t));i=arr('id')[mask]
 assert np.isfinite(u+v).all()
 for name,z in [('参照',u),('扩展',v),('原M0',logit(p[mask]))]:
  res.append([d,tag,name,len(t),len(set(i)),int(t.sum()),len(set(i[t==1])),*score(t,z,w)])
 if not boot:return
 for unit in (['id'] if d=='M' else ['id','站点']):
  groups,c=np.unique(arr(unit)[mask],return_inverse=True);n=len(groups)
  delta=np.empty((2000,7))
  for j in range(2000):
   weights=np.bincount(rng.integers(n,size=n),minlength=n)[c].astype(float)
   delta[j]=np.subtract(score(t,v,weights),score(t,u,weights))
  for k,m in enumerate(met):
   ci.append([d,tag,unit,m,res[-2][7+k]-res[-3][7+k],*np.nanpercentile(delta[:,k],[2.5,97.5]),np.isfinite(delta[:,k]).sum()])
  print(*ci[-7],*ci[-5],flush=True)
for k in ['总分12','总分6','运动12']:
 g=num(k);ok=g>0;X=np.column_stack([num(h) for h in ['hr','rr','spo','时点',k]])
 Z=[]
 for j in [4,5]:
  z=np.full(len(y),np.nan)
  for fold in range(6):
   train=M&ok&(f!=fold);test=ok&((f==fold)&M if fold else ~M)
   b=fit(X[train,:j],y[train],np.ones(train.sum()))
   coef.append([k,j,fold,*b] + ([''] if j==4 else []))
   z[test]=b[0]+X[test,:j]@b[1:]
  assert np.isfinite(z[ok]).all();Z.append(z)
 a,b=Z
 for d,h in [('M',M),('E',~M)]:
  evaluate(d,k,h&ok,a,b,True)
  if k!='总分12':continue
  q=route(p,sig(b),ok)
  evaluate(d,'回退',h,logit(p),logit(q),True)
  if d=='E':
   sites=np.isin(arr('站点'),arr('站点')[h&ok])
   for flag in [True,False]:evaluate(d,'医院有评分'+str(flag),h&(sites==flag),logit(p),logit(q))
  for hour in [6,12,24,48]:evaluate(d,str(hour)+'h',h&ok&(num('时点')==hour),a,b)
  for name,flag in [('肾',arr('首项')=='肾'),('非肾',np.isin(arr('首项'),['死','药']))]:
   evaluate(d,name,h&ok&((y==0)|flag),a,b)
  evaluate(d,'低分',h&ok&(g<=8),a,b)
 save('表现','库 分析 模型 时点 人数 事件时点 事件人数 '+' '.join(met),res)
 save('差值','库 分析 单位 指标 差 下限 上限 次数',ci)
 save('系数','分析 参数数 留出折 截距 hr rr spo 小时 评分',coef)
guard()
