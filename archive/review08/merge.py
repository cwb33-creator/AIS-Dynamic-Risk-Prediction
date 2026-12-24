from sepsis import *
import pickle
def air():
 c=defaultdict(list);ap=set();mv=defaultdict(set);air=defaultdict(set)
 for x in read(P/'Ecare.csv'):
  i=x['id'];t,s,f,ps,pf=[float(x[k] or 0) for k in ('t','s','f','ps','pf')]
  tube=x['k'] in ['oral ett','nasal ett','tracheostomy']
  c[i].append((t,s,f,ps,pf,tube))
  if tube:air[i].add(t)
 for x in read(P/'Eday.csv'):
  if x['intubated']=='1':ap.add(x['id'])
 for x in read(R/'Eexam.csv'):
  if x['k'].endswith(('/intubated','/tracheostomy')):air[x['id']].add(float(x['t']))
  if x['k'].endswith('/ventilated'):mv[x['id']].add(float(x['t']))
 for x in read(A/'Etx.csv'):
  if 'mechanical ventilation' in x['k']:mv[x['id']].add(float(x['t']))
 for x in read(R/'Eresp.csv'):
  if x['k']=='o2 device' and x['v']=='ventilator' or x['k']=='mechanical ventilator mode':mv[x['id']].add(float(x['t']))
  if 'endotracheal' in x['k'] or x['k'].startswith('secured at-ett'):air[x['id']].add(float(x['t']))
 def tags(i,h,b):
  raw=[s for t,s,f,ps,pf,tube in c[i] if tube and h<s<=t<=b and (f==0 or f>s)]
  t0=min(raw,default=inf)
  prior=[(ps,pf) for t,s,f,ps,pf,tube in c[i] if t<=b and ps!=0 and ps<pf and ps<=h]
  return dict(既往段=bool(prior),跨点=any(ps<=h<pf for ps,pf in prior),首日插管=h>=1440 and i in ap,气道近时=any(h<t<=b and abs(t-t0)<=120 for t in air[i]),模式近时=any(h<t<=b and abs(t-t0)<=120 for t in mv[i]),追记既往=any(t>h and t<=b and ps!=0 and ps<=h and pf>ps for t,s,f,ps,pf,tube in c[i]),气道六小时=any(h<t<=b and abs(t-t0)<=360 for t in air[i]),当日插管=b>=1440 and i in ap and t0<=1440,近时双证=any(h<t<=b and abs(t-t0)<=120 for t in air[i]) and any(h<t<=b and abs(t-t0)<=120 for t in mv[i]))
 return tags
def run():
 vent=air()
 prev={(x['库'],x['id'],x['小时']):x for x in read(U.parent/'review03/private/联核.csv') if x['本轮']=='1'}
 lost=defaultdict(set)
 for x in read(A/'Elab.csv'):
  if x['k']=='creatinine' and x['u']=='mg/dl' and float(x['v'])>0:lost[x['id']].add((float(x['t']),float(x['st'] or inf)))
 aout=[];sout=[];model=[];det=[]
 for d in 'ME':
  with open(P/(d+'.pkl'),'rb') as f:sp=pickle.load(f)
  with open(A/(d+'.pkl'),'rb') as f:Z,_,_=pickle.load(f)
  W={r['id']:r for r in read(A/(d+'w.csv'))}
  B={(r['id'],r['时点']):r for r in read(A/(d+'风险集.csv'))}
  for x in read(R/'复核.csv'):
   if x['库']!=d:continue
   i=x['id'];hour=x['小时'];h=int(hour)*60;w=W[i];e=sp[i];a=e['main'];r=B[i,hour];q=prev[d,i,hour]
   b=min(float(w['ue']),float(w['he']),float(w.get('dt') or inf),h+1440)
   def inside(t):return h<t<=b
   airflags=vent(i,h,b) if d=='E' else {}
   o=dict(库=d,id=i,小时=hour,培养=any(t<=b for t in e['cu']),药=any(t<=b for t in e['ab']),已配对=a['paired']<=b,窗内配对=inside(a['anchor']) and a['paired']<=b,跨窗配对=inside(a['anchor']) and b<a['paired']<inf,完整覆盖=inside(a['anchor']) and a['full']<=b and a['paired']<=b,严格=inside(a['anchor']) and a['strict']<=b,宽松=inside(a['anchor']) and a['loose']<=b,宽松既往=a['loose']<=h,治疗表扩展=inside(e['proxy']['anchor']) and e['proxy']['paired']<=b,治疗表宽松=inside(e['proxy']['anchor']) and e['proxy']['loose']<=b,直接=int(x['V初启']),补记=int(x['V追记']),**airflags)
   o.update(风险=int(x['风险']),事件=int(x['事件']))
   det.append(o)
   good=d=='M' or any(h-10080<=t<=s<=h for t,s in lost[i])
   core=good and int(q['肾风险']) and not int(r['死亡异常'])
   norv=core and int(r['升压风险']) and int(x['P风险'])
   risk=norv and int(r['通气风险']) and int(x['V风险'])
   assert int(risk)==int(x['风险'])
   kd=int(q['肾信号']) or int(r['死亡'])
   pp=kd or int(x['P初启']);base=pp or int(x['V初启'])
   assert int(bool(base and risk))==int(x['事件'])
   signals=Z.get((i,h),{})
   ready=all(k in signals for k in ('hr','rr','spo'))
   extra=airflags.get('既往段',False) or airflags.get('首日插管',False)
   for label,eligible,event in [('原四项',risk,base),('通气排疑',risk and not extra,base),('去通气',norv,pp),('去通气严升压',norv,kd or int(x['P双证'])),('去两项支持',core,kd),('四项加严格脓毒症',risk and a['strict']>h,base or o['严格']),('四项加宽松脓毒症',risk and a['loose']>h,base or o['宽松']),('去通气加严格脓毒症',norv and a['strict']>h,pp or o['严格'])]:
    if eligible:model.append(dict(库=d,小时=hour,id=i,方案=label,信号=int(bool(event)),完整=int(ready),裁定=''))
 save(P/'候选.csv',model)
 save(P/'核查.csv',[{k:r.get(k,'') for k in det[-1]} for r in det])
 for d in 'ME':
  for h in ['6','12','24','48','去重']:
   sub=[r for r in det if r['库']==d and h in [r['小时'],'去重']]
   def cnt(k,fn=lambda r:True):return len({r['id'] for r in sub if r[k] and fn(r)})
   sout.append(dict(库=d,小时=h,**{k:cnt(k) for k in '培养 药 已配对 窗内配对 跨窗配对 完整覆盖 严格 宽松 宽松既往 治疗表扩展 治疗表宽松'.split()}))
   if d=='E':aout.append(dict(小时=h,初启=cnt('直接'),补记=cnt('补记'),既往段=cnt('既往段'),跨点=cnt('跨点'),追记既往=cnt('追记既往'),**{k:cnt(k,lambda r:r['直接']) for k in ['气道近时','模式近时','近时双证','气道六小时','当日插管']},初启有既往=cnt('直接',lambda r:r['既往段'] or r['首日插管'])))
 save(G/'通气.csv',aout);save(G/'感染.csv',sout)
if __name__=='__main__':run()
