from base import *
import random
D=U.parent
def key(x):return x['库'],x['id'],x.get('小时',x.get('时点'))
X=list(read(D/'review13/private/趋势核对.csv'))
R={key(r):r for r in read(D/'review14/private/滚动审查.csv')}
C={key(r):r for r in read(P/'肾复核.csv')}
U66={key(x) for x in X if x['状态']=='升压未决'}
assert len(U66)==66 and len(U66&set(C))==1
Z=[];ledger=[];tx=[];stats=[];inf=math.inf
for d in 'ME':
 demo={r['id']:r['subject_id' if d=='M' else 'uniquepid'] for r in read(A/(d+'w.csv'))}
 slots=defaultdict(list);l=defaultdict(dict)
 for x in X:
  if x['库']==d and int(x['基础']):slots[x['id']].append(int(x['时点'])*60)
 assert len(slots)==len({demo[i] for i in slots})
 for r in read(A/(d+'v.csv')):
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
      a=l[i,h];a[j]=max(a.get(j,(-inf,-inf)),(t,-v))
 for x in X:
  if x['库']!=d:continue
  K=key(x);i=x['id'];h=int(x['时点'])*60
  if K not in R:assert x['暂排']=='1';continue
  r=R[K];c=C.get(K);extra=c and c['复核']=='通过'
  t=float(c['时刻'] if extra else r['首发']);yes=int(t<inf)
  assert not yes or h<t<=float(r['截止'])
  cat='候选事件' if yes else x['状态']
  ok=int(yes or int(r['可用']))
  if K in U66:
   tx.append(dict(库=d,id=i,小时=h//60,药状态='未决',类型=x['分类'],处置='保留独立肾信号' if yes else '暂挂',裁定=''))
   assert ok==yes
  ledger.append(dict(库=d,id=i,小时=h//60,原状态=x['状态'],复核=cat,纳入=ok,首发=t,正式裁定=''))
  if not ok:continue
  a=l[i,h];core=int(x['基础']);trend=int(x['单项'])
  assert not core or len(a)==3
  assert trend==bool(x['斜率'])
  Z.append(dict(库=d,id=i,时点=h//60,站点=x['站点'],预测截止=h,观察截止=r['截止'],首发分钟=t if yes else '',首项='肾' if extra else r['首项'],候选=yes,固定可用=r['可用'],固定信号=x['候选'],基础=core,单项=trend,hr=-a['hr'][1] if core else '',rr=-a['rr'][1] if core else '',spo=-a['spo'][1] if core else '',趋势=x['斜率'],升压未决=int(K in U66),早退=x['早退'],未测=x['未测'],折='',正式裁定=''))
assert len(set(map(key,Z)))==len(Z)
by=defaultdict(list)
for x in Z:by[x['库'],x['id']].append(x)
for g in by.values():
 ts={x['首发分钟'] for x in g if x['候选']}
 assert len(ts)<=1
 if ts:
  t=min(ts)
  assert all(t>x['预测截止'] and x['候选']==(t<=float(x['观察截止'])) for x in g)
# Deterministic patient allocation balancing event status and landmark patterns
from collections import Counter
g={i:[x for x in v if x['基础']] for (d,i),v in by.items() if d=='M' and any(x['基础'] for x in v)}
def dims(v):
 a=[]
 for k in ['基础','单项']:
  w=[x for x in v if x[k]]
  if not w:continue
  a+=[(k,'总',max(x['候选'] for x in w))]
  a.extend((k,x['时点'],x['候选']) for x in w)
 return a
DIMS={i:dims(v) for i,v in g.items()}
rng=random.Random(150617);order=sorted(g);rng.shuffle(order)
order.sort(key=lambda i:-sum(100 if p[2] else 1 for p in DIMS[i]))
counts=Counter();fold={}
for i in order:
 f=min(range(1,6),key=lambda j:(sum(counts[j,p]*(20 if p[2] else 1)*(10 if p[1]=='总' else 1) for p in DIMS[i]),rng.random()))
 fold[i]=f
 for p in DIMS[i]:counts[f,p]+=1
for x in Z:
 if x['库']=='M':x['折']=fold.get(x['id'],'')
out=[]
for k in ['基础','单项']:
 for f in range(1,6):
  for part in ['验证','训练']:
   for h in [6,12,24,48,'联合']:
    a=[x for x in Z if x['库']=='M' and x[k] and (x['折']==f)==(part=='验证') and h in ('联合',x['时点'])]
    n=len({x['id'] for x in a});e=len({x['id'] for x in a if x['候选']})
    out.append(dict(资料=k,折=f,用途=part,时点=h,人数=n,事件人数=e,非事件人数=n-e,行=len(a),事件行=sum(x['候选'] for x in a),缺类=int(e==0 or n==e)))
    if part=='验证' and h=='联合':print(k,f,n,e,n-e)
for d in 'ME':
 for h in [6,12,24,48,'联合']:
  for k in ['全部','基础','单项']:
   a=[x for x in Z if x['库']==d and h in ('联合',x['时点']) and (k=='全部' or x[k])]
   z=dict(库=d,小时=h,资料=k,人数=len(set(x['id'] for x in a)),有事件人数=len(set(x['id'] for x in a if x['候选'])),行=len(a),信号=sum(x['候选'] for x in a))
   stats.append(z)
   if h=='联合' or k=='全部':print(*z.values())
save(P/'候选分析队列.csv',Z);save(P/'纳排.csv',ledger);save(P/'升压处置.csv',tx);save(G/'样本分布.csv',stats);save(G/'五折.csv',out)
print('missing class',sum(x['缺类'] for x in out),'minimum',min(x['事件人数'] for x in out))
