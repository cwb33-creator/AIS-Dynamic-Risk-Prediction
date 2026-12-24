from base import *
import json,hashlib,numpy as np
D=U.parent;S=D/'S06_v01';L=S/'锁定'
def check():
 for f in read(S/'汇总/运行校验.csv'):assert hashlib.sha256((S/f['文件']).read_bytes()).hexdigest()==f['SHA256']
 for f,v in json.loads((L/'SHA256.json').read_text()).items():assert hashlib.sha256((L/f).read_bytes()).hexdigest()==v
check()
def key(x):return x['库'],x['id'],x['时点']
pr={key(x):x for x in read(S/'private/预测.csv')}
X=[x for x in read(L/'private/候选分析队列.csv') if int(x['基础'])]
assert len(X)==len(pr)==7107
b={r['留出折']:r for r in read(S/'汇总/系数.csv') if r['模型']=='普通四参数'}
def f(v):
 try:return float(v)
 except:return math.inf
for d in 'ME':
 z=[x for x in X if x['库']==d]
 times=defaultdict(list);vals=defaultdict(lambda:defaultdict(lambda:defaultdict(set)));gc=defaultdict(lambda:defaultdict(set))
 for x in z:times[x['id']].append(int(x['预测截止']))
 def put(i,k,t,s,v):
  for h in times[i]:
   if h-(10080 if k=='cr' else 360)<=t<=h and s<=h:vals[i,h][k][t].add(v)
 for r in read(A/(d+'v.csv')):
  i=r['id']
  if i not in times:continue
  t=f(r['t'])
  if d=='M':
   k=r['k'];v=f(r['v']);s=f(r['st'])
   if k in ['220052','225312','220181'] and 10<=v<=300:put(i,'im' if k!='220181' else 'nm',t,s,v)
   if k in ['223900','223901','220739']:gc[i,t][k].add((s,v))
  elif 10<=f(r['im'])<=300:put(i,'im',t,t,f(r['im']))
 if d=='M':
  for (i,t),c in gc.items():
   if len(c)==3 and all(len(c[k])==1 and 1<=next(iter(c[k]))[1]<=mx for k,mx in [('223900',5),('223901',6),('220739',4)]):
    put(i,'gcs',t,max(next(iter(a))[0] for a in c.values()),sum(next(iter(a))[1] for a in c.values()))
 else:
  for r in read(A/'En.csv'):
   if 10<=f(r['nm'])<=300:put(r['id'],'nm',f(r['t']),f(r['t']),f(r['nm']))
  for r in read(A/'Eg.csv'):
   if 3<=f(r['v'])<=15:put(r['id'],'gcs',f(r['t']),f(r['st']),f(r['v']))
 for r in read(A/(d+'lab.csv')):
  if r['k'] in ['50912','creatinine'] and r['u']=='mg/dl' and 0<f(r['v'])<math.inf and f(r['t'])<=f(r['st']):put(r['id'],'cr',f(r['t']),f(r['st']),f(r['v']))
 for r in read(P/(d+'oxygen.csv')):
  v=r['v'];k=r['k']
  if k=='fio2':
   v=f(v.rstrip('%'));v=v*100 if .21<=v<=1 else v
   if not 21<=v<=100:continue
  else:
   if not v or 'other' in v:continue
   v='空气' if v in ('none','none (room air)') else '气道或呼吸机' if v in ('endotracheal tube','tracheostomy tube','ventilator') else '其他给氧'
  put(r['id'],k,f(r['t']),f(r['st']),v)
 for x in z:
  p=pr[key(x)];assert p['事件']==x['候选']
  def predict(co):
   return 1/(1+math.exp(-f(co['截距'])-sum(f(x[k])*f(co[j]) for k,j in [('hr','心率'),('rr','呼吸频率'),('spo','血氧'),('时点','小时')])))
  assert abs(predict(b[x['折'] or '0'])-f(p['普通四']))<1e-9
  v=vals[x['id'],int(x['预测截止'])]
  def last(k):
   a=v[k]
   if not a or len(a[max(a)])!=1:return ''
   return next(iter(a[max(a)]))
  spo=f(x['spo']);dev=last('device')
  for k in ['gcs','im','nm','cr','fio2','device']:x[k]=last(k)
  x.update(map=last('nm') or last('im'),band='≤94' if spo<=94 else '95–97' if spo<=97 else '98–99' if spo<100 else '100',support=dev or '无明确记录',pred=f(p['普通四']),final=predict(b['0']))
 print(d,Counter(x['support'] for x in z),Counter(x['首项'] for x in z))
save(P/'复核.csv',X)
