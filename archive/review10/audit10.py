from base import *
sys.path.insert(0,str(U.parent/'review07'))
import sources
sources.P=U.parent/'review07/private'
R=U.parent/'review09/private'
data=list(read(R/'核查.csv'))
out=[]
for d in 'ME':
 Z=sources.traces(d);W={r['id']:r for r in read(A/(d+'w.csv'))}
 by=defaultdict(list)
 for r in read(P/(d+'detail.csv')):by[r['id']].append(r)
 for r in data:
  if r['库']!=d or not int(r['升压']):continue
  i=r['id'];h=int(r['时点'])*60;a=Z[i];w=W[i];b=min(h+1440,float(w['ue']),float(w['he']),float(w.get('dt') or math.inf))
  t,g,f=min((u,j,v) for u,j,v in a['P'] if h<u<=b)
  assert not any(u<=h for u,j,v in a['P'])
  start=any(j==g and h<u<=b and abs(t-u)<=120 for u,j in a['start'])
  repeat=any(j==g and 30<=u-t<=360 and u<=b for u,j,v in a['P'])
  order=any(j==g and t-1440<=u<=min(t+120,b) for u,j in a['order'])
  tx=any(j==g and h<u<=b and abs(t-u)<=120 for u,j in a['tx'])
  strict=(start and f-t>=30) if d=='M' else repeat and (order or tx)
  assert int(strict)==int(r['严升压'])
  stop=any(j==g and h<u<=t for u,j in a['Pstop'])
  near=any(h<u<=b and abs(u-t)<=120 for u in a['intub']|a['air'])
  duration=0;delayed=0;multi=0;re=0
  if d=='M':
   kmap={'221906':'nor','221289':'epi','221749':'phe','222315':'vas','221662':'dop','229630':'phe','229631':'phe','229632':'phe'}
   rows=sorted((float(x['t']),float(x['f']),x['link'],float(x['st'] or math.inf),x['status']) for x in by[i] if kmap.get(x['k'])==g and x['status']!='rewritten' and float(x['v'] or 0)>0 and float(x['f'])>float(x['t']))
   s,e,link,st,status=next(x for x in rows if x[0]==t and x[1]==f)
   delayed=int(st>b)
   for u,v,l,store,act in rows:
    if u<=t or u>b or u>e+1 or l!=link or not link or status in ('paused','stopped'):continue
    if v>e:e=v;status=act;multi+=1
   duration=min(e,b)-t
   sustain=duration>=30
   re=any(j==g and t-120<=u<=min(b,t+120) for u,j in a['restart'])
   if strict:cat='原严格'
   elif f-t<30 and sustain:cat='调速拼接后满30分钟'
   elif not sustain:cat='窗内不足30分钟'
   else:cat='持续但缺同药启动旁证'
  else:
   times=sorted({u for u,j,v in a['P'] if j==g and t<=u<=min(b,t+360)})
   for u in times[1:]:
    if any(j==g and t<=s<=u for s,j in a['Pstop']):break
    if u-t-duration>120:break
    duration=u-t;multi+=1
   sustain=duration>=30
   if strict:cat='原严格'
   elif sustain:cat='连续正速缺旁证'
   elif repeat:cat='正速间隔过长或夹停药'
   else:cat='缺30分钟后重复正速'
  strong=int(sustain and not stop and not re)
  r['持续']=str(strong)
  out.append(dict(库=d,id=i,时点=r['时点'],药=g,起始=t,截止=b,持续跨度=duration,原严格=int(strict),持续=strong,分组=cat,气道近时=int(near),记录晚于截止=delayed,重复数=multi,同药启动=int(start),同药医嘱=int(order),治疗旁证=int(tx),裁定=''))
for x in data:
 x['持续']=x.get('持续','0')
 x['补充']=str(max(int(x[k]) for k in ['AKI','死亡','持续']))
save(P/'逐项.csv',out);save(P/'合并.csv',data)
agg=[]
for d in 'ME':
 for h in ['6','12','24','48','合并']:
  for k in sorted({x['分组'] for x in out if x['库']==d}):
   a=[x for x in out if x['库']==d and (h=='合并' or x['时点']==h) and x['分组']==k]
   agg.append(dict(库=d,时点=h,类别=k,行=len(a),人数=len({x['id'] for x in a}),持续行=sum(x['持续'] for x in a),气道近时=sum(x['气道近时'] for x in a),晚录=sum(x['记录晚于截止'] for x in a)))
save(G/'升压核对.csv',agg)
print(Counter((x['库'],x['原严格']) for x in out))
