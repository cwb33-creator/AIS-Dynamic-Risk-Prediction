import io,contextlib,collections,math
with contextlib.redirect_stdout(io.StringIO()):
 from audit import *
L={key(x):x for x in read(s/'锁定/private/候选分析队列.csv') if int(x['基础'])}
assert set(L)==set(b)
def save(p,rows):
 with open(p,'w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
res=[];data=[]
for d in 'ME':
 raw=defaultdict(list);folds=defaultdict(set)
 for r in read('private/'+d+'gc.csv'):
  if not r['st']:continue
  t=float(r['t']);st=float(r['st'])
  if 0<=t<=st:raw[r['id']].append((t,st,r['k'],r['v'],r.get('txt','')))
 stats=collections.Counter()
 for x in X:
  if x['库']!=d:continue
  assert all(x[k]==v for k,v in L[key(x)].items())
  folds[x['id']].add(x['折'])
  h=int(x['预测截止']);assert h==60*int(x['时点'])
  times=defaultdict(lambda:defaultdict(set));late=False
  for t,st,k,v,txt in raw[x['id']]:
   if not h-720<=t<=h:continue
   if st>h:late=True;continue
   times[t][k].add((int(v) if v.isdigit() else 0,'ett' in txt))
  stats['有延录被屏蔽']+=late
  good=[];conf=False
  for t,c in times.items():
   def val(k,m):
    if len(c[k])!=1:return 0
    n=next(iter(c[k]))[0];return n if 1<=n<=m else 0
   u,v,w=('220739','223900','223901') if d=='M' else ('Eyes','Verbal','Motor')
   A,B,C=val(u,4),val(v,5),val(w,6)
   T=val('GCS Total',15);T=T if T>=3 else 0
   S=A+B+C if A*B*C else 0
   if T and S and T!=S:conf=True;continue
   if T or S:good.append((t,T or S,(1,True) in c[v]))
  stats['有总分分项冲突']+=conf
  t,n,ett=max(good,default=(-1,0,False))
  assert n==x.get('总分12',0)
  stats['选中插管语言项']+=ett
  stats['需回退']+=not n
  stats['回退事件']+=int(x['候选'])*(not n)
  stats['超过6小时']+=bool(n and t<h-360)
  assert 0<float(x['pred'])<1
  data.append({k:x.get(k,'') for k in '库 id 时点 站点 候选 首项 折 hr rr spo pred 总分12 总分6 运动12'.split()})
 assert all(len(f)==1 for f in folds.values())
 print(d,len(folds),dict(stats))
 res.append(dict(库=d,人数=len(folds),**stats))
save('准入核查.csv',res)
save('private/E03.csv',data)
