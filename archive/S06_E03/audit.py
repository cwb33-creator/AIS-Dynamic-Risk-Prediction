from pathlib import Path
import os,csv,hashlib,json
from collections import defaultdict
os.chdir(Path(__file__).resolve().parent)
def read(p):return csv.DictReader(open(p,encoding='utf-8-sig',newline=''))
s=Path('../S06_v01')
for r in read(s/'汇总/运行校验.csv'):assert hashlib.sha256((s/r['文件']).read_bytes()).hexdigest()==r['SHA256']
for p,h in json.loads((s/'锁定/SHA256.json').read_text()).items():assert hashlib.sha256((s/'锁定'/p).read_bytes()).hexdigest()==h
key=lambda x:(x['库'],x['id'],x['时点'])
b={key(x):x for x in read(s/'private/预测.csv')}
X=list(read('../S06_d01/private/复核.csv'))
assert len(X)==len(b)==len(set(map(key,X)))==7107
out=[]
def summary(tag,z,h='全'):
 ev=[x for x in z if int(x['候选'])]
 n=lambda a:len(set(x['id'] for x in a))
 if not z:return
 out.append([d,tag,h,len(z),round(100*len(z)/sum(h=='全' or x['时点']==h for x in a),1),n(z),len(ev),n(ev),n([x for x in ev if x['首项'] in ('药','死')]),round(len(ev)*100/len(z),2),round(100*sum(float(x['pred']) for x in z)/len(z),2),min(n([x for x in ev if x['折']==str(j)]) for j in range(1,6)) if d=='M' else ''])
for d in 'ME':
 a=[x for x in X if x['库']==d]
 g=defaultdict(lambda:defaultdict(list))
 for r in read('private/'+d+'gc.csv'):
  if not r['st']:continue
  t=float(r['t']);st=float(r['st'])
  if not 0<=t<=st:continue
  k={'223901':'Motor','223900':'Verbal','220739':'Eyes'}.get(r['k'],r['k'])
  v=int(r['v']) if r['v'].isdigit() else 0
  g[r['id']][t].append((k,v,st,'ett' in r.get('txt','')))
 for x in a:
  assert b[key(x)]['事件']==x['候选'] and abs(float(b[key(x)]['普通四'])-float(x['pred']))<1e-8
  end=int(x['预测截止'])
  for t,rows in sorted(g[x['id']].items(),reverse=True):
   if not end-1440<=t<=end:continue
   c=defaultdict(set)
   for k,v,st,ett in rows:
    if st<=end:c[k].add((v,ett))
   def get(k,m):
    if len(c[k])==1:
     v,ett=next(iter(c[k]))
     if 1<=v<=m:return v
    return 0
   m,e,v,total=get('Motor',6),get('Eyes',4),get('Verbal',5),get('GCS Total',15)
   if total<3:total=0
   calc=m+e+v if m*e*v else 0
   for w in [6,12,24]:
    if t<end-w*60:continue
    def put(k,v):
     if v:x.setdefault(k+str(w),v)
    put('运动',m);put('眼运动',m+e if m*e else 0)
    if total and calc and total!=calc:continue
    put('总分',total or calc)
    if calc and (1,True) not in c['Verbal']:put('三项排明确插管',calc)
    if total:put('直录',total)
 if d=='E':
  sites=set(x['站点'] for x in a)
  for k in ['总分6','总分12']:
   z=[x for x in a if k in x]
   covered=set(x['站点'] for x in z)
   print(k,len(sites),len(covered),sum(x['站点'] not in covered for x in a),sum(x['站点'] not in covered and int(x['候选']) for x in a))
   summary(k+'无记录医院',[x for x in a if x['站点'] not in covered])
 for tag in ['pred','gcs','device','fio2','运动6','运动12','运动24','眼运动6','总分6','总分12','总分24','三项排明确插管6','直录6','运动6+device','运动6+cr']:
  for h in ['全','6','12','24','48']:
   z=[x for x in a if (h=='全' or h==x['时点']) and all(x.get(k) for k in tag.split('+'))]
   summary(tag,z,h)
 for k in ['运动6','运动12','总分6','总分12']:
  for label,fn in [('低',lambda v:0<v<(6 if k.startswith('运动') else 9)),('高',lambda v:v>=(6 if k.startswith('运动') else 9)),('缺',lambda v:not v)]:
   summary(k+label,[x for x in a if fn(x.get(k,0))])
with open('覆盖与风险.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow('库 方案 时点 记录 覆盖百分比 人 事件记录 事件人 非肾首发人 观察百分比 原预测百分比 最小验证折事件人'.split());w.writerows(out)
for r in out:
 if r[2]=='全':print(*r)
