from pathlib import Path
import os,sys,csv,hashlib,json,collections,math
import numpy as np
os.chdir(Path(__file__).resolve().parent)
def read(f):return list(csv.DictReader(open(f,encoding='utf-8-sig')))
def save(f,h,a):
 with open(f+'.csv','w',encoding='utf-8-sig',newline='') as fp:
  w=csv.writer(fp);w.writerow(h.split());w.writerows(a)
for root,f in [('../','结果核验.json'),('../锁定/','manifest.json')]:
 for k,v in json.loads(Path(root+f).read_text(encoding='utf8')).items():assert hashlib.sha256(Path(root+k).read_bytes()).hexdigest()==v
def num(v):
 try:return float(v)
 except:return 0
co={(r['参数数'],r['留出折']):r for r in read('../系数.csv') if r['分析']=='总分12'}
X=read('../锁定/private/E03.csv')
for d in 'ME':
 sed=collections.defaultdict(list);tube=collections.defaultdict(list);gc=collections.defaultdict(list)
 for r in read('private/'+d+'sed.csv'):
  if d=='M' and not r['st']:continue
  if d=='E' and not (num(r['v'])>0 or (not r['v'].strip() and num(r['r'])>0)):continue
  sed[r['id']].append((float(r['t']),num(r.get('en')),num(r.get('st'))))
 if d=='E':
  for r in read('../../review07/private/Eresp.csv'):
   if r['st'] and r['v'].strip() and r['k'].startswith(('endotracheal','secured at-ett')):tube[r['id']].append((float(r['t']),float(r['st'])))
 for r in read('../private/'+d+'gc.csv'):
  if r['st'] and 0<=float(r['t'])<=float(r['st']):gc[r['id']].append(r)
 for x in X:
  if x['库']!=d:continue
  i=x['id'];h=int(x['时点'])*60;g=num(x['总分12'])
  x.update(sed=0,tube=0,a=float(x['pred']),b=float(x['pred']))
  if not g:continue
  times=collections.defaultdict(lambda:collections.defaultdict(set))
  for r in gc[i]:
   if h-720<=float(r['t']) and float(r['st'])<=h:times[float(r['t'])][r['k']].add((int(r['v']) if r['v'].isdigit() else 0,'ett' in r.get('txt','')))
  for t,c in sorted(times.items(),reverse=True):
   def get(k,m):
    if len(c[k])==1:
     v=next(iter(c[k]))[0]
     if 1<=v<=m:return v
    return 0
   A,B,C=[get(k,m) for k,m in zip(('220739','223900','223901') if d=='M' else ('Eyes','Verbal','Motor'),(4,5,6))]
   T=get('GCS Total',15);T=T if T>=3 else 0
   S=A+B+C if A*B*C else 0
   if (S or T) and not(S and T and S!=T):break
  assert (T or S)==g
  x['tube']=int((1,True) in c['223900'] if d=='M' else any(0<=a<=t and t-a<=360 and b<=h for a,b in tube[i]))
  x['sed']=int(any(a<=t and b<=h and (en>t-360 if d=='M' else a>=t-360) for a,en,b in sed[i]))
  for j,k in [('4','a'),('5','b')]:
   r=co[j,x['折'] or '0']
   x[k]=1/(1+math.exp(-float(r['截距'])-sum(float(x[v])*float(r[v if v!='时点' else '小时']) for v in ['hr','rr','spo','时点'])-num(r['评分'])*g))
save('private/paired','库 id 站点 时点 候选 首项 总分12 sed tube a b pred',[[x[k] for k in '库 id 站点 时点 候选 首项 总分12 sed tube a b pred'.split()] for x in X])
print(len(X))
