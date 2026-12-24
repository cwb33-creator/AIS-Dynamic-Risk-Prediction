from base import *
from statistics import median
from math import inf
Y=U.parent
def f(s):return float(s) if s else inf
def key(x):return x['库'],x['id'],int(x['小时'])
pool=list(read(Y/'review08/private/候选.csv'))
def group(name):return {key(r):r for r in pool if r['方案']==name}
old=group('原四项');new=group('去通气');strict=group('去通气严升压')
assert old.keys()<=new.keys()==strict.keys()
Z={(d,i) for d,i,h in old}
ref={key(x):x for x in read(Y/'review07/private/复核.csv')}
labs={key(x):x for x in read(Y/'review03/private/联核.csv')}
def collect(d):
 demo={r['id']:r for r in read(P/(d+'demo.csv'))}
 W={r['id']:r for r in read(A/(d+'w.csv'))}
 b={(r['id'],int(r['时点'])):r for r in read(A/(d+'风险集.csv'))}
 ev=defaultdict(set);data=defaultdict(lambda:defaultdict(dict));gc=defaultdict(dict)
 slots=defaultdict(list)
 for a,i,h in new:
  if a==d:slots[i].append(h)
 def put(i,t,s,k,v):
  if s>2880 or not 0<v<inf:return
  for h in slots[i]:
   if h*60-360<=t<=h*60 and s<=h*60:
    z=data[i,h][k];z[t]=min(z.get(t,inf),v)
 if d=='M':
  for r in read(A/'Mv.csv'):
   i=r['id'];k=r['k']
   if i not in slots or not r['v']:continue
   t=f(r['t']);s=f(r['st']);v=f(r['v'])
   if k in ('223901','220739','223900') and 1<=v<=6:
    gc[i,t][k]=(s,v)
    if k=='223901':put(i,t,s,'motor',v)
   if k in ('220210','224690') and 0<v<=80:
    put(i,t,s,'rr',v)
    if k=='224690':put(i,t,s,'rr2',v)
   if k in ('220052','220181','225312') and 10<=v<=300:put(i,t,s,'map',v)
  for (i,t),a in gc.items():
   if len(a)==3:
    v=sum(x[1] for x in a.values())
    if 3<=v<=15:put(i,t,max(x[0] for x in a.values()),'g',v)
  for r in read(A/'Mvent.csv'):
   if r['k']=='proc':ev[r['id']].add((f(r['t']),f(r['t'])))
 else:
  for file,k,high in [(A/'Eg.csv','g',15),(P/'Emotor.csv','motor',6)]:
   for r in read(file):
    if r['v'].isdigit() and (3 if k=='g' else 1)<=int(r['v'])<=high:put(r['id'],f(r['t']),f(r['st']),k,float(r['v']))
  for file in ('Ev.csv','En.csv'):
   for r in read(A/file):
    i=r['id']
    if i not in slots:continue
    t=f(r['t']);v=f(r.get('im') or r.get('nm'))
    if 10<=v<=300:put(i,t,t,'map',v)
    if 0<f(r.get('rr'))<=80:put(i,t,t,'rr',float(r['rr']))
  for r in read(A/'Event.csv'):
   s=f(r['s']);t=f(r['t']);end=f(r['f'])
   if r['k'] in ('oral ett','nasal ett','tracheostomy') and s!=0 and s<=t and (end==0 or end>s):ev[r['id']].add((s,t))
 out=[]
 for j,n in new.items():
  a,i,h=j
  if a!=d:continue
  r=b[i,h];q=labs[j];x=ref[j];u=data[i,h];w=W[i]
  def latest(k):
   z=u[k];return z[max(z)] if z else ''
  def trend(k):
   z=u[k];return bool(z) and max(z)-min(z)>=120 and len({min(5,int((t-60*h+360)//60)) for t in z})>=3
  core=int(n['完整']);one=int(core and trend('rr'));mix=int(core and int(r['三项跨小时']) and trend('rr'))
  ak=int(q['肾信号']);vp=int(x['P初启']);sp=int(x['P双证']);de=int(r['死亡']);pos=int(n['信号']);tight=int(strict[j]['信号'])
  assert max(ak,vp,de)==pos and max(ak,sp,de)==tight and sp<=vp
  obs=any(s<=h*60 and t<=h*60 for s,t in ev[i]);late=any(s<=h*60<t for s,t in ev[i])
  out.append(dict(库=d,id=i,时点=h,站点=w.get('site','M'),原=int(j in old),原人=int((d,i) in Z),直接=int(obs),迟记=int(late and not obs),年龄=float(demo[i]['age']),性别=demo[i]['sex'],GCS=latest('g'),运动=latest('motor'),MAP=latest('map'),低压=int(min(u['map'].values())<65) if u['map'] else '',RR来源=int(bool(u['rr2'])) if d=='M' else '',基础=core,单项=one,综合=mix,复测=int(q['复测']),末段=int(r['末段复测']),肾疑点=int(q['肾疑点']),早退=int(min(f(w['ue']),f(w['he']))<(h+24)*60 and not de),AKI=ak,升压=vp,严升压=sp,死亡=de,信号=pos,严格=tight,仅宽=int(pos and not tight),弱线索=int(r['升压仅弱']),正式裁定=''))
 return out
if __name__=='__main__':
 import pickle
 z=collect('M')+collect('E')
 for d in 'ME':
  with open(A/(d+'.pkl'),'rb') as file:V,_,_=pickle.load(file)
  for x in z:
   if x['库']!=d:continue
   u=V.get((x['id'],x['时点']*60),{})
   def ok(k):
    l,t,m=u.get(k,(0,0,0));return t-l>=120 and m.bit_count()>=3
   x['综合']=int(all(ok(k) for k in ('hr','rr','spo')))
   assert x['单项']==int(x['基础'] and ok('rr')) and x['综合']<=x['单项']
 assert len(z)==len(new)
 save(P/'核查.csv',z)
 print(Counter((x['库'],x['原人'],x['原']) for x in z))
