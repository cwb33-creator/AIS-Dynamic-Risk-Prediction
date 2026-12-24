from base import *
z=list(read(P/'核对.csv'));out=[]
for d in 'ME':
 for h in ['联合','6','12','24','48']:
  a=[x for x in z if x['库']==d and x['共同']=='1' and h in ('联合',x['时点'])]
  a0=[r for r in a if r['首肾']=='1']
  r=dict(库=d,时点=h,原肾数=len(a0),移除无肾=sum(int(x['移除无肾']) for x in a0),无早期替代=0,有早期替代=0,无任意替代=0)
  out.append(r)
 C=defaultdict(list)
 for j in read(A/(d+'lab.csv')):
  if j['k'] in ('50912','creatinine') and j['u']=='mg/dl' and 0<float(j['v'])<math.inf:C[j['id']].append((float(j['t']),float(j['st'] or 'inf')))
 for x in z:
  if x['库']!=d or x['共同']!='1' or x['移除无肾']!='1':continue
  t=float(x['首发分钟']);k=float(x['肌酐时刻']);b=float(x['观察截止'])
  for r in out:
   if r['库']!=d or r['时点'] not in ('联合',x['时点']):continue
   p=[(s,a) for s,a in C[x['id']] if s!=k and s<=a]
   r['有早期替代' if any(t-10080<=s<t and a<=t for s,a in p) else '无早期替代']+=1
   r['无任意替代']+=int(not any(0<v-s<=10080 and a<=v for s,a in p for v,c in p if t<=v<=b))
save(G/'替代参照.csv',out)
print([r for r in out if r['时点']=='联合'])
