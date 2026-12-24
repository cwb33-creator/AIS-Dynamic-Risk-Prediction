from base import *
sys.path.append(str(U.parent/'review07'))
from sources import drug,val
D=U.parent;Q=D/'review07/private'
data=list(read(D/'review11/private/标签核对.csv'))
Mmap=dict(zip('221906 221289 221749 222315 221662 229630 229631 229632'.split(),'nor epi phe vas dop phe phe phe'.split()))
out=[]
for d in 'ME':
 M=d=='M';w={x['id']:x for x in read(A/(d+'w.csv'))}
 groups=defaultdict(lambda:defaultdict(list))
 for f,k in [(P/(d+'detail.csv'),'rate')]+([(P/'Memar.csv','act'),(P/'Mord.csv','ord')] if M else [(P/'Eprev.csv','prev'),(P/'Eord.csv','ord'),(A/'Etx.csv','tx'),(Q/'Etx2.csv','tx')]):
  for r in read(f):
   g=Mmap[r['k']] if M and k=='rate' else drug(r['k'])
   if g or k=='tx' and 'vasopressor' in r['k']:groups[r['id']][k].append((float(r['t']),g,r))
 for x in data:
  if x['药待核']!='1' or x['库']!=d:continue
  i=x['id'];u=w[i];h=int(x['时点'])*60;b=min(h+1440,float(u['ue']),float(u['he']),val(u.get('dt')))
  a=groups[i];pos=[];zero=[];weak=[];conf=[];prev=[]
  for t,g,r in a['rate']+a['prev']:
   if t>b or r.get('status')=='rewritten' or 'volume' in r['k']:continue
   v=val(r['v']);f=val(r.get('f'));alt=val(r.get('rate'))
   if not M and (v==0 and 0<alt<math.inf or 0<v<math.inf and alt==0):conf.append(t)
   if 0<v<math.inf and f>t:pos.append((t,g,f,r.get('link'),r.get('status'),val(r.get('st'))))
   elif v==0:zero.append((t,g))
   else:weak.append(t)
  pos.sort();pre=[p for p in pos if p[0]<=h];post=[p for p in pos if p[0]>h]
  act={(s,j,r['v'].strip(),r['cont'],r['rate'],r['priorrate'],r['st'],r['plan']) for s,j,r in a['act'] if s<=b}
  for s,j,v,c,*_ in act:
   if v.startswith('stopped'):zero.append((s,j))
  spans=[]
  for t,g,f,l,status,st in post:
   end=min(f,b) if M else t;pause=status in ('paused','stopped')
   for y,j,z,m,o,st2 in post:
    if j!=g or y<=t:continue
    if M:
     if l!=m or not l or pause or y>end+1 or z<=end:continue
     end=min(b,z);pause=o in ('paused','stopped')
    else:
     if y>t+360 or y>end+120 or any(j==gg and t<=yy<=y for yy,gg in zero):break
     end=y
   spans.append((t,g,end-t))
  t,g,dur=spans[0] if spans else (math.inf,'',0)
  starts=[s for s,j,v,*_ in act if j==g and v in ('started','delayed started') and h<s<=b and abs(s-t)<=120]
  re=any(v=='restarted' and (not g or j==g and s<=t+120) for s,j,v,*_ in act)
  cont=any((c=='Y' or v in ('confirmed','in other location','started in other location')) and (not g or s<=t+30 and j==g) for s,j,v,c,*_ in act)
  stop=any(h<s<=t and j==g for s,j in zero)
  before=any(s<=h and v in ('started','confirmed','in other location','restarted','delayed started') for s,j,v,*_ in act)
  prior=any(h<s<t-120 and v in ('started','confirmed','in other location','restarted','delayed started') for s,j,v,*_ in act) if M else (any(h<s<t-120 for s,j,r in a['tx']) or any(h<s<t-120 for s in weak))
  ords=[(s,j,r.get('s',s),r['f']) for s,j,r in a['ord'] if s<=b and r.get('c','No')=='No' and ('iv' in r['route'] or 'intravenous' in r['route']) and (j==g or not g and (not M or any(p[1]==j for p in act)))]
  tx=any(j==g and h<s<=b and abs(s-t)<=120 for s,j,r in a['tx'])
  active=any((M and f>h) or (not M and h-s<=60 and not any(s<y<=h and j==jj for y,jj in zero)) for s,j,f,*_ in pre)
  ended=any((M and f<=h or any(s<y<=h and j==jj for y,jj in zero)) for s,j,f,*_ in pre)
  conflict=any(h<=s<=min(b,t+30) for s in conf) or any(j==g and t<=s<t+30 for s,j in zero) if post else bool(conf)
  short=M and post and max(v for s,j,v in spans)<30 and all(z<=b and o in ('paused','stopped','finishedrunning') for _,_,z,l,o,_ in post)
  emspan=any(h<s<=b and v in ('started','delayed started') and 0<val(rate)<math.inf and any(z==j and s+30<=y<=b and (action.startswith('stopped') or action=='confirmed' and 0<val(ra)<math.inf) and not any(z1==j and s<y1<y and (ac.startswith('stopped') or ac in ('started','restarted','delayed started')) for y1,z1,ac,*_ in act) for y,z,action,_,ra,*_ in act) for s,j,v,c,rate,*_ in act)
  if active:cat='延续'
  elif pre and ended and post or re and not starts:cat='重启线索'
  elif before or pre:cat='既往未决'
  elif not post:cat='仅给药链支持' if emspan else '无直接正速'
  elif prior or stop or conflict or cont and not starts or re:cat='时序未决'
  elif dur>=30:cat='新启动候选'
  elif short:cat='短时未达标'
  else:cat='持续未决'
  out.append(dict(库=d,id=i,时点=x['时点'],分类=cat,原=x['持续'],历史=len(pre),基线动作=int(before),启动=int(bool(starts)),延续动作=int(cont),重启=int(re),早线索=int(prior),先停=int(stop),冲突=int(conflict),同药医嘱=int(bool(ords)),治疗=int(tx),给药链=int(emspan),正速=len(post),零速或停止=len(zero),无速=len(weak),晚录=int(M and bool(post) and post[0][-1]>b),截止=b,跨度=dur,链=repr(spans),给药=repr(sorted(act)),医嘱=repr(ords),停止=repr(zero),治疗记录=repr([(s,j) for s,j,r in a['tx'] if s<=b]),正式裁定=''))
assert len(out)==len({(r['库'],r['id'],r['时点']) for r in out})==111
save(P/'证据.csv',out)
for d in 'ME':
 print(d,Counter((r['分类'],r['原']) for r in out if r['库']==d))
 for cat in sorted(set(r['分类'] for r in out if r['库']==d)):
  print(cat,{k:sum(int(x[k]) for x in out if x['库']==d and x['分类']==cat) for k in list(out[0])[5:19]})
