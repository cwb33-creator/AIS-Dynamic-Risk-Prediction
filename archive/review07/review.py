from sources import *
def assess(a,k,h,b,M):
 raw=sorted(a[k]);weak=set(a[k+'weak']);stop=set(a[k+'stop'])
 if not M and k=='V':
  for t,s,f in a['ev']:
   if s<=b:
    raw.append((t,'v',f if f>t else inf))
    if t<f<=b:stop.add((f,'v'))
  raw.sort()
  # Backdated records are flagged for audit, not treated as prospectively known.
 late=not M and k=='V' and any(t<=h<s<=b for t,s,f in a['ev'])
 raw.sort()
 near=not M and k=='V' and any(h-360<=t<=h for t in a['air']) and any(h<t<=min(h+360,b) for t in a['air']) and not any(h-120<=t<=min(h+120,b) for t in a['off']) and any(h-360<=t<=min(h+360,b) for t in a['mv']|a['mode'])
 post=[x for x in raw if h<x[0]<=b];prev=[x for x in raw if x[0]<=h]
 prevweak=any(t<=h for t in weak) or any(t<=h for t,g in stop)
 weakpost=any(h<t<=b for t in weak)
 extra=False
 if k=='V':
  add=a['intub'] if M else a['air']
  for t in sorted(add):
   if not h<t<=b:continue
   if not any(h<s<=b and abs(s-t)<=120 for s in (a['air']|a['derived'] if M else a['mv'])):continue
   if not M and not any(h-360<=s<=h for s in a['off']):continue
   if not post:post=[(t,'v',inf)];extra=True
   break
 restart=False;cont=False;unc=False;strong=False;new=False
 if post:
  t,g,f=post[0]
  r=any(h<s<=b and abs(s-t)<=120 and j==g for s,j in a['restart']) if k=='P' else any(h<s<=b and abs(s-t)<=120 for s in a['vre'])
  priorstop=any(h<s<t and j==g for s,j in stop)
  if k=='V':
   strong=any(h<s<=b and abs(s-t)<=120 for s in (a['air']|a['derived']|a['intub'] if M else a['air'])) and (M or any(h<s<=b and abs(s-t)<=120 for s in a['mv'])) and (f==inf or f-t>=30)
  elif M:
   strong=f-t>=30 and any(h<s<=b and abs(s-t)<=120 and g==j for s,j in a['start'])
  else:
   strong=any(30<=s-t<=360 and j==g and s<=b for s,j,_ in post) and (any(t-1440<=s<=min(t+120,b) and j==g for s,j in a['order']) or any(h<s<=b and abs(s-t)<=120 and j==g for s,j in a['tx']))
  ended=any(j==g and u<s<t and t-s>=30 and not any(s<w<t and l==g for w,l,_ in raw) and (not M or f0<=s+30) for u,l0,f0 in prev if l0==g for s,j in stop)
  active=any(u<=h and (f0>h and f0<inf or not M and h-u<=60 and not any(u<s<=h and j==l for s,j in stop)) for u,l,f0 in prev)
  if r or ended:restart=True
  elif active or near:cont=True
  elif priorstop or prev or prevweak or late or any(h<s<t-120 for s in weak):unc=True
  else:new=True
 elif near:cont=True
 elif prev:
  cont=any(f0<inf and f0>h for u,l,f0 in prev)
  unc=not cont
 elif prevweak or weakpost:unc=True
 risk=not(prev or prevweak or late)
 return dict(风险=int(risk),初启=int(new),补源=int(new and extra),双证=int(new and strong),延续=int(cont),再启=int(restart),未决=int(unc),追记=int(late))
def run():
 detail=[];metrics=[];infout=[];comb=[]
 for d in 'ME':
  M=d=='M';Z=traces(d)
  W={r['id']:r for r in read(A/(d+'w.csv'))}
  B={(r['id'],r['时点']):r for r in read(A/(d+'风险集.csv'))}
  lost={(x['id'],x['小时']) for x in read(U.parent/'review05/private/核验状态.csv') if x['库']==d and int(x['无可靠基线'])}
  for x in read(U.parent/'review03/private/联核.csv'):
   if x['库']!=d or x['本轮']!='1':continue
   i=x['id'];hour=x['小时'];h=int(hour)*60;w=W[i];a=Z[i];r=B[i,hour]
   b=min(h+1440,val(w['ue']),val(w['he']),val(w.get('dt')))
   assert b>h
   z=dict(库=d,id=i,小时=hour)
   for k in ['V','P']:
    z.update({k+j:v for j,v in assess(a,k,h,b,M).items()})
   old=int(x['复合风险']) and (i,hour) not in lost

   # retain restarts flagged during follow-up separately, avoid selecting risk by future event
   eligible=old and z['V风险'] and z['P风险']
   fixed=int(x['肾信号']) or int(r['死亡'])
   z.update(原风险=int(old),原事件=int(old and int(x['信号'])),风险=int(eligible),事件=int(eligible and (fixed or z['V初启'] or z['P初启'])),较严=int(eligible and (fixed or z['V双证'] or z['P双证'])),仅肾=int(eligible and int(x['肾信号']) and not(int(r['死亡']) or z['V初启'] or z['P初启'])),待核=int(eligible and (z['V未决'] or z['P未决'] or z['V再启'] or z['P再启'])),死亡=int(eligible and int(r['死亡'])),AKI=int(eligible and int(x['肾信号'])),通气=int(eligible and z['V初启']),升压=int(eligible and z['P初启']),裁定='')
   for k in 'NSD':
    t=min(a[k],default=inf);incident=h<t<=b
    if M:
     corr=any(h<=s<=b and u==t and u<=s for u,s in a[k+'r']) if k!='S' else any(u==t and h<s<=b for u,s in a['Sok'])
     if k=='N':corr=corr and t-min(a['ha'],default=inf)>=2880 and any(abs(u-t)<=1440 and st<=b for u,st in a['pair'])
    else:
     corr=any(h<s<=b for s in a[k+'ok']) if k!='S' else any(-1440<=u-v<=4320 and max(u,v)<=b and abs(min(u,v)-t)<=1440 for u in a['culture'] for v in a['ab'])
     if k=='N':corr=corr and t-val(w['ha'])>=2880
    z[k+'早']=int(t<=h);z[k+'新增']=int(incident);z[k+'补证']=int(incident and corr)
    z[k+'编码']=int(('P' if k=='N' else k) in a['code']) if M else 0
   z['V区间']=int(not M and z['V风险'] and not z['V初启'] and not z['V再启'] and any(h<=u<t<=b and t-u<=720 for u in a['off'] for t in a['air'] if any(h<s<=b and abs(s-t)<=120 for s in a['mv']|a['mode'])))
   z['间接增量']=int(eligible and z['V区间'] and not z['事件'])
   detail.append(z)
 save(P/'复核.csv',detail)
 for d in 'ME':
  for h in ['6','12','24','48','去重']:
   s=[x for x in detail if x['库']==d and h in (x['小时'],'去重')]
   def n(k):return len({r['id'] for r in s if r[k]})
   key=dict(库=d,小时=h)
   for k in 'VP':metrics.append(dict(**key,类别=k,AIS=n('id'),**{j:n(k+j) for j in ['风险','初启','补源','双证','延续','再启','未决','追记']}))
   for k in 'NSD':infout.append(dict(**key,类别=k,AIS=n('id'),**{j:n(k+j) for j in ['早','新增','补证']},住院编码=n(k+'编码') if d=='M' else ''))
   comb.append(dict(**key,**{j:n(j) for j in ['原风险','原事件','风险','AKI','死亡','通气','升压','事件','较严','仅肾','待核','间接增量']}))
 save(G/'支持.csv',metrics);save(G/'扩展.csv',infout);save(G/'复合.csv',comb)
if __name__=='__main__':run()
