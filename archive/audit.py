from features import *
from math import inf,log,ceil,exp
import re
from itertools import groupby
OUT=Path('汇总');OUT.mkdir(exist_ok=True)
def save(p,rows):
 with open(p,'w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def cross(x,y):
 return 0<y[0]-x[0]<=10080 and (y[1]+1e-7>=1.5*x[1] or (y[0]-x[0]<=2880 and y[1]-x[1]>=.3-1e-7))
def build(d):
 M=d=='M'
 with open(P/(d+'.pkl'),'rb') as f:z,early,bleed=pickle.load(f)
 w={r['id']:r for r in read(d,'w')}
 assert len(w)==len(set(r['subject_id' if M else 'uniquepid'] for r in w.values()))==sum(1 for r in read(d,'w'))
 logs=defaultdict(lambda:defaultdict(set))
 ckd={r['id'] for r in read(d,'ckd')}
 lab=defaultdict(lambda:defaultdict(set));scr=defaultdict(lambda:defaultdict(set))
 for r in read(d,'lab'):
  i=r['id'];t=num(r['t']);s=num(r['st']);k=r['k'];v=num(r['v'])
  k=dict(zip('50912 51006 50931 50983 50971 50813 50862 51301'.split(),['creatinine','bun','glucose','sodium','potassium','lactate','albumin','wbc x 1000'])).get(k,k)
  if k=='creatinine':
   if r['u']!='mg/dl' or not 0<v<inf:logs[i]['bad'].add(t);continue
   scr[i][t].add((v,s))
  if t>=0 and 0<v<inf:lab[i][k].add((t,s))
 if M:
  for r in read(d,'rrt'):logs[r['id']]['rrt'].add(num(r['t']))
 else:
  for r in read(d,'adm'):
   i=r['id'];t=num(r['t'])
   if r['k'].startswith('cva'):logs[i]['adm'].add(t)
   if 'intracranial' in r['k'] or 'subarachnoid' in r['k']:bleed[i]=min(t,bleed.get(i,inf))
  for r in read(d,'monitor'):logs[r['id']]['mon'].add(num(r['t']))
  for r in read(d,'tx'):
   a=logs[r['id']];t=num(r['t']);k=r['k']
   if re.search('dialysis|renal replacement|cvvh',k):a['rrt'].add(t)
   if 'vasopressor' in k:a['px'].add(t)
   if 'mechanical ventilation' in k or '|intubation' in k:a['vx'].add(t)
 for r in read(d,'vp'):
  t=num(r['t']);a=logs[r['id']];v=num(r['v'])
  if 0<v<inf:
   a['p'].add(t)
   if M and num(r['f'])-t>=30:a['pl'].add(t)
   if M and num(r['st'])>t:a['delay'].add(t)
  elif v==inf:a['px'].add(t)
 for r in read(d,'vent'):
  t=num(r['t']);a=logs[r['id']];k=r['k']
  if M:
   a['direct' if k=='proc' else 'vx'].add(t)
   if k=='proc' and num(r['f'])-t>=30:a['vl'].add(t)
  else:
   s=num(r['s']);f=num(r['f'])
   if k in ('oral ett','nasal ett','tracheostomy'):
    a['vx'].add(t)
    if s!=0 and s<=t and (f==0 or f>s):
     a['direct'].add(s)
     if 30<=f-s<inf:a['vl'].add(s)
   elif s!=0 and s<=t and s<f<inf:a['vx'].add(s)
 out=[]
 for i,r in w.items():
  a=logs[i];ue=num(r['ue']);he=num(r['he'])
  if M:
   dt=num(r['dt']);bad=(r['flag']!='1' if dt<inf else r['flag']!='0') or (dt<inf and dt!=he) or (ue-he>360 and dt==inf)
   death=dt if dt<=ue else inf
  else:
   early[i]=num(r['early'])
   bad=r['us'] not in ('Alive','Expired') or he<ue or (r['us']=='Expired' and r['hs']!='Expired')
   death=ue if r['us']=='Expired' else inf
  cr=[]
  for t,vals in sorted(scr[i].items()):
   if len(set(v for v,s in vals))!=1:a['bad'].add(t)
   else:cr.append((t,vals.copy().pop()[0],max(s for v,s in vals)))
  def first(k):return min(a[k],default=inf)
  for h in H:
   if min(ue,death,he)<=h:continue
   b=min(ue,death,he,h+1440)
   def within(t):return h<t<=b
   x=dict(库=d,时点=h//60,id=i,时序AIS=int(early.get(i,inf)<=h<bleed.get(i,inf)),入院卒中记录=int(first('adm')<=h),死亡异常=int(bad),死亡=int(not bad and within(death)),活出ICU=int(not bad and min(ue,he)<=h+1440 and death==inf),住院先结束=he<ue,死亡宽=int(within(death) if M and r['flag']=='1' else (not M and r['us']=='Expired' and r['hs']=='Expired' and ue<=h+1440)),死亡近时=int(not bad and within(death) and ue-death<=360))
   pre=[j for j in cr if j[0]<=h];base=[j for j in pre if j[2]<=h and h-j[0]<=10080];after=[j for j in cr if within(j[0])]
   prior=any(cross(j,k) for j in pre for k in pre)
   late=any(j[2]>h for j in pre)
   kidney=i in ckd or first('rrt')<=h
   risk=bool(base) and not(prior or kidney or late or first('bad')<=h)
   aki=risk and any(cross(j,k) for j in base for k in after)
   x.update(无可用基线=not base,既往肌酐达标=prior,肾替代或终末期=kidney,基线延迟=late,肌酐疑点=first('bad')<=b,肾风险=risk,复测=risk and bool(after),AKI=aki,重复基线达标=aki and len(base)>=2,重复基线复测=risk and len(base)>=2 and bool(after),末段复测=risk and any(j[0]>=h+1080 for j in after),窗内另起基线=risk and not aki and any(cross(j,k) for j in after for k in after),无复测早退=risk and not after and b<h+1440,无复测满窗=risk and not after and b==h+1440,窗内透析=risk and within(first('rrt')))
   vr=min(first('vx'),first('direct'))>h;pr=min(first('p'),first('px'))>h
   v=vr and within(first('direct'));p=pr and within(first('p'))
   vc=v and any(abs(t-first('direct'))<=120 and t<=b for t in a['vx'])
   pc=p and (first('p') in a['pl'] if M else any(30<=t-first('p')<=360 and t<=b for t in a['p']))
   x.update(通气风险=vr,通气直接=v,通气近时旁证=vc,通气仅弱=vr and not v and within(first('vx')),升压风险=pr,升压阳速=p,升压持续线索=pc,升压仅弱=pr and not p and within(first('px')),输注表可见=not M and first('mon')<=b)
   riskall=vr and pr and risk and not bad
   x.update(复合风险=riskall,复合信号=riskall and (aki or p or v or x['死亡']),复合较严信号=riskall and (aki or pc or vc or x['死亡']),复合仅肌酐=riskall and aki and not(p or v or x['死亡']),复合缺复测=riskall and not after and not(p or v or x['死亡']))
   zz=z.get((i,h),{})
   for k in 'hr rr spo im nm sb db temp g'.split():
    l,u,bits=zz.get(k,(0,0,0));x[k]=bits>0;x[k+'双点']=u>l;x[k+'跨小时']=bits.bit_count()>=2
   for suffix in ('','双点','跨小时'):
    x['三项'+suffix]=all(x[k+suffix] for k in ['hr','rr','spo'])
    x['加MAP'+suffix]=x['三项'+suffix] and (x['im'+suffix] or x['nm'+suffix])
   for k in ['creatinine','bun','glucose','sodium','potassium','lactate','albumin','wbc x 1000']:
    n=len({t for t,s in lab[i][k] if t<=h and s<=h and t>=h-1440})
    x[k]=n>0;x[k+'双点']=n>1
   out.append({k:int(v) if type(v)==bool else v for k,v in x.items()})
 assert len(out)==len({(r['id'],r['时点']) for r in out})
 save(P/(d+'风险集.csv'),out)
 return out
def need(p,k,r):
 mx=1-exp(2*(p*log(p)+(1-p)*log(1-p)))
 return max([ceil(k/((s-1)*log(1-r*mx/s))) for s in (.9,r/(r+.05))]+[ceil(1.96**2*p*(1-p)/.05**2)])
def agg():
 totals=[];size=[];un=[];cov=[]
 for d in 'ME':
  rows=build(d)
  for scope in ['回顾','时序']:
   pop=[r for r in rows if scope=='回顾' or r['时序AIS']]
   for h in [6,12,24,48]:
    sub=[r for r in pop if r['时点']==h]
    key=dict(库=d,范围=scope,时点=h)
    a=dict(**key,N=len(sub))
    for k in rows[0]:
     if k not in ['id','库','时点']:a[k]=sum(r[k] for r in sub)
    assert a['肾风险']==a['复测']+a['无复测早退']+a['无复测满窗']
    totals.append(a)
    for event,den in [('AKI','复测'),('死亡',None),('通气直接','通气风险'),('升压阳速','升压风险'),('复合信号','复合风险')]:
     n=a[den] if den else a['N']-a['死亡异常'];e=a[event]
     cut=[r for r in sub if (r[den] if den else not r['死亡异常'])]
     s=dict(**key,事件=event,分母=n,信号=e,比例=round(e/n*100,2) if n else '',跨小时三项人数=sum(r['三项跨小时'] for r in cut),跨小时三项事件=sum(r['三项跨小时']*r[event] for r in cut))
     if d=='M' and 0<e<n:
      for k in (3,6,10):
       for rr in (.05,.1,.15):s[f'参数{k}_R2N{rr}']=need(e/n,k,rr)
     size.append(s)
    cov.append(dict(**key,N=len(sub),**{k:round(100*v/len(sub),2) for k,v in a.items() if k in list(a)[list(a).index('hr'):] and sub}))
   un.append(dict(库=d,范围=scope,总人数=len(set(r['id'] for r in pop)),行数=len(pop),**{k:len({r['id'] for r in pop if r[k]}) for k in ['肾风险','复测','AKI','死亡','通气直接','升压阳速','复合风险','复合信号','复合较严信号']}))
 save(OUT/'人数.csv',totals);save(OUT/'参数情景.csv',size);save(OUT/'覆盖率百分比.csv',cov);save(OUT/'跨时点去重.csv',un)
 for r in totals:print(*[r[k] for k in '库 范围 时点 N 死亡异常 死亡 肾风险 复测 AKI 通气风险 通气直接 通气近时旁证 升压风险 升压阳速 升压持续线索 复合风险 复合信号 复合缺复测 三项跨小时'.split()])
 print(un)
if __name__=='__main__':agg()
