from qa import *
from collections import defaultdict
D=Path('..')
q={(x['库'],x['id'],x['时点']):x for x in rows(D/'review13/private/趋势核对.csv')}
extra=[];A=D/'private'
for d in 'ME':
 slots=defaultdict(list);l=defaultdict(dict)
 for r in rows(L/'private/升压处置.csv'):
  i=r['id']
  if r['库']==d and r['处置']=='暂挂' and q[d,i,r['小时']]['基础']=='1':slots[i].append(int(r['小时'])*60)
 with open(A/(d+'v.csv'),encoding='utf-8-sig') as stream:
  for r in csv.DictReader(stream):
   i=r['id']
   if i not in slots:continue
   k={'220045':'hr','220210':'rr','224690':'rr','220277':'spo'}.get(r.get('k'))
   if d=='M' and not k:continue
   t=float(r['t']);s=float(r['st'] or 'inf') if d=='M' else t
   for h in slots[i]:
    if h-360<=t<=h and s<=h:
     for j in ([k] if d=='M' else ['hr','rr','spo']):
      v=float(r['v' if d=='M' else j] or 0)
      if 0<v<=dict(hr=300,rr=80,spo=100)[j]:
       a=l[i,h];a[j]=max(a.get(j,(-np.inf,-np.inf)),(t,-v))
 folds={x['id']:x['折'] for x in src(d)}
 for (i,h),a in l.items():
  extra.append(dict(库=d,id=i,时点=str(h//60),折=folds.get(i,1+int(hashlib.sha256(i.encode()).hexdigest()[:8],16)%5) if d=='M' else 0,hr=-a['hr'][1],rr=-a['rr'][1],spo=-a['spo'][1],候选='0',补入=1))
assert len(extra)==64
def data(d,m):
 a=src(d)+([r for r in extra if r['库']==d] if m.startswith('未决') else [])
 def ok(x):
  u=q[d,x['id'],x['时点']]
  if m=='固定基线':return int(x['固定可用'])
  if m=='强旁证':return u['分类']!='新启动候选' or int(u['强旁证'])
  if m=='需复测':return int(x['候选']) or not int(x['未测'])
  if m=='末段复测':return int(x['候选']) or int(u['复测']) and (int(u['早退']) or int(u['末段']))
  return True
 a=[x for x in a if ok(x)]
 y=np.array([int(x['固定信号'] if m=='固定基线' else 1 if m=='未决均启动' and x.get('补入') else x['候选']) for x in a],float)
 f=np.array([int(x['折'] or 0) for x in a]);t=np.array([[1,x['hr'],x['rr'],x['spo'],x['时点']] for x in a],float)
 if m=='倍增时间':t[:,4]=np.log2(t[:,4])
 i=np.unique([x['id'] for x in a],return_inverse=True)[1]
 w=1/np.bincount(i)[i] if m=='患者等权' else np.ones(len(a))
 return t,y,f,w
res=[]
for m in ['主分析','固定基线','需复测','末段复测','强旁证','患者等权','倍增时间','未决均启动','未决均未启动']:
 x,y,f,w=data('M',m);pred=y.copy()
 for j in range(1,6):
  a=f!=j;pred[~a]=x[~a]@fit(x[a],y[a],w[a])
 c=fit(x,y,w)
 for d in 'ME':
  if d=='E':
   x,y,f,w=data('E',m);pred=x@c
  p=sig(pred);u=y==1;gap=p[u,None]-p[~u];auc=(w[u]@((gap>0)+.5*(gap==0))@w[~u])/(w[u].sum()*w[~u].sum())
  res.append(dict(库=d,方案=m,行=len(y),事件=int(y.sum()),AUROC=round(auc,5),Brier=round(np.average((p-y)**2,weights=w),6),平均预测=np.average(p,weights=w),事件率=np.average(y,weights=w)))
  print(d,m,round(auc,4))
save(G/'敏感性.csv',res)
