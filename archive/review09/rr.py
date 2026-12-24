from base import *
s=list(read(P/'核查.csv'))
idx={(r['id'],int(r['时点'])*60):r for r in s if r['库']=='M'}
rr=defaultdict(set)
for r in read(A/'Mv.csv'):
 if r['k']!='220210' or not r['v'] or not r['st'] or not 0<float(r['v'])<=80:continue
 t=float(r['t']);st=float(r['st'])
 for h in [360,720,1440,2880]:
  if h-360<=t<=h and st<=h:rr[r['id'],h].add(t)
for j,r in idx.items():
 v=rr[j];h=j[1];good=bool(v) and max(v)-min(v)>=120 and len({min(5,int((t-h+360)//60)) for t in v})>=3
 r['普通']=int(good and int(r['基础']))
 assert r['普通']<=int(r['单项'])
for r in s:
 if r['库']=='E':r['普通']=''
save(P/'单源.csv',s)
