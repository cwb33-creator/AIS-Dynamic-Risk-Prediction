import csv,numpy as np,collections
def read(f):return list(csv.DictReader(open('../'+f+'.csv',encoding='utf-8-sig')))
def save(f,z):
 with open(f+'.csv','w',encoding='utf-8-sig',newline='') as o:csv.writer(o).writerows(z)
F=[];B=[]
for d in 'ME':
 a=[x for x in read('S06_v01/锁定/private/候选分析队列') if x['库']==d]
 b=[x for x in a if int(x['基础'])]
 demo={x['id']:x for x in read('review09/private/'+d+'demo')}
 p={x['id']:x for x in sorted(b,key=lambda x:-int(x['时点']))}
 print(d,collections.Counter(demo[i]['sex'] for i in p))
 def q(v):return ' / '.join('%g'%t for t in np.percentile(list(map(float,v)),[50,25,75]))
 B.append([len(p),q([demo[i]['age'] for i in p]),sum(demo[i]['sex'] in ['Female','F'] for i in p),*[q([x[k] for x in p.values()]) for k in ['hr','rr','spo']],*[sum(x['时点']==h for x in p.values()) for h in ['6','12','24','48']]])
 w=read('private/'+d+'w')
 prev=None;f=[]
 for r in [w,read('private/'+d+'风险集'),[x for x in read('review03/private/联核') if x['库']==d and x['本轮']=='1'],[x for x in read('review13/private/趋势核对') if x['库']==d],a,b]:
  keys={(x['id'],x.get('时点',x.get('小时'))) for x in r}
  print(len(keys),len(set(i for i,h in keys)),len(keys-prev) if prev else 0)
  prev=keys;f.append(str(len(set(i for i,h in keys)))+' / '+str(len(keys)))
 F.append(f)
print(B);save('flow',F);save('baseline',B)
