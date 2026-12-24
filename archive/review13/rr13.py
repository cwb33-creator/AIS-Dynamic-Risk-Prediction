from base import *
from statistics import median
X=list(read(U.parent/'review12/private/候选状态.csv'))
assert len(X)==7809 and sum(x['状态']=='升压未决' for x in X)==66
res=[];tests=[]
for d in 'ME':
 slots=defaultdict(list);v=defaultdict(dict)
 for x in X:
  if x['库']==d and x['基础']=='1':slots[x['id']].append(int(x['时点'])*60)
 for r in read(A/(d+'v.csv')):
  i=r['id']
  if i not in slots:continue
  if d=='M' and (r['k'] not in ('220210','224690') or not r['st']):continue
  y=float(r.get('rr' if d=='E' else 'v') or 0)
  if not 0<y<=80:continue
  t=float(r['t']);st=float(r['st']) if d=='M' else t
  for h in slots[i]:
   if h-360<=t<=h and st<=h:
    u=v[i,h];u[t]=min(y,u.get(t,math.inf))
 for x in X:
  if x['库']!=d:continue
  h=int(x['时点'])*60;u=v[x['id'],h];g=defaultdict(list)
  for t,y in u.items():g[min(5,int((t-h+360)//60))].append(y)
  z=sorted((k,median(vals)) for k,vals in g.items())
  span=max(u)-min(u) if u else 0
  assert (len(g)>=3 and span>=120)==bool(int(x['单项']))
  x.update(格=len(g),跨度=span,双格=int(len(g)>=2 and span>=120),放宽=int(len(g)>=2 and span>=60),斜率='',两端='',中间='')
  if x['单项']=='1':
   x['斜率']=median((b-a)/(j-i) for i,a in z for j,b in z if j>i)
   for sep in [1,2]:
    pairs=[(b-a)/(j-i) for i,a in z for j,b in z if j-i>=sep]
    x['稀疏'+str(sep)]=sum(abs(v-x['斜率']) for v in pairs)/len(pairs)
   x['两端']=(z[-1][1]-z[0][1])/(z[-1][0]-z[0][0])
   x['中间']=int(any(k[0]-j[0]>1 for j,k in zip(z,z[1:])))
 for h in ['6','12','24','48','合并']:
  z=[x for x in X if x['库']==d and h in ['合并',x['时点']] and x['可观察']=='1' and x['基础']=='1']
  good=[x for x in z if x['单项']=='1']
  for meth in ['稀疏1','稀疏2']:
   tests.append(dict(库=d,时点=h,间隔格数=meth[-1],行=len(good),平均绝对差=round(sum(x[meth] for x in good)/len(good),3)))
  for meth in ['两端','零趋势']:
   dif=[abs(x['斜率']-(x['两端'] if meth=='两端' else 0)) for x in good]
   res.append(dict(库=d,时点=h,方法=meth,可测=len(z),原趋势=len(good),双格=sum(x['双格'] for x in z),放宽=sum(x['放宽'] for x in z),单格=sum(x['格']==1 for x in z),零格=sum(not x['格'] for x in z),平均绝对差=round(sum(dif)/len(dif),3),差超1=sum(a>1 for a in dif)))
save(G/'稀疏检验.csv',tests);save(P/'趋势核对.csv',X);save(G/'遮蔽检验.csv',res)
print([r for r in res if r['时点']=='合并'])
