from base import *
from hashlib import sha256
import json,numpy as np
D=U.parent;S=D/'S06_v01';L=S/'锁定';E=D/'S06_E02';inf=math.inf
def check():
 for f in read(S/'汇总/运行校验.csv'):assert sha256((S/f['文件']).read_bytes()).hexdigest()==f['SHA256']
 for f,v in json.loads((L/'SHA256.json').read_text()).items():assert sha256((L/f).read_bytes()).hexdigest()==v
check()
def key(x):return x['库'],x['id'],x.get('时点',x.get('小时'))
def idx(p):return {key(x):x for x in read(p)}
base=idx(L/'private/候选分析队列.csv');pv=idx(S/'private/预测.csv')
V=idx(D/'review10/private/逐项.csv');Q=idx(D/'review07/private/复核.csv');B=idx(D/'review12/private/候选状态.csv')
X=list(read(E/'private/核对.csv'));assert len(X)==len(set(map(key,X)))==len(pv)==7107
for x in X:
 k=key(x);assert all(x[j]==v for j,v in base[k].items()) and pv[k]['普通四']==x['pred']
def num(v):return float(v or inf)
stats=[];qa=[];budget=[]
for d in 'ME':
 W={x['id']:x for x in read(A/(d+'w.csv'))}
 rows=[x for x in X if x['库']==d];T=defaultdict(list);R=defaultdict(list)
 for x in read(A/(d+'lab.csv')):
  if x['k'] in ('50912','creatinine') and x['u']=='mg/dl' and 0<num(x['v'])<inf:T[x['id']].append((float(x['t']),num(x['st']),float(x['v'])))
 for file in (['Mv'] if d=='M' else ['Ev','En']):
  for r in read(A/(file+'.csv')):
   if d=='M':
    if r['k'] not in ('220052','225312','220181'):continue
    j='nm' if r['k']=='220181' else 'im';v=num(r['v']);s=num(r['st'])
   else:
    j='nm' if file=='En' else 'im';v=num(r[j]);s=float(r['t'])
   if 10<=v<=300:R[r['id']].append((j,float(r['t']),s,v))
 for x in rows:
  k=key(x);i=x['id'];h=int(x['预测截止']);b=float(x['观察截止']);w=W[i]
  bp={}
  for j in ['nm','im']:
   rec=[(t,v,s) for l,t,s,v in R[i] if l==j and h-360<=t<=h and s<=h]
   if rec:
    t,v,s=max(rec)
    if len({u for y,u,a in rec if y==t})==1:bp[j]=t,v,s
  m=bp.get('nm',bp.get('im'))
  assert (m[1] if m else inf)==num(x['map']) and bool(m)==bool(int(x['共同']))
  raw=T[i];pr=max((t,v) for t,s,v in raw if h-10080<=t<=s<=h)
  assert pr==(float(x['肌酐时刻']),float(x['cr']))
  if not m:continue
  v=V.get(k);vp=float(v['起始']) if v and v['持续']=='1' else inf
  death=num(w.get('dt')) if d=='M' else num(w['ue']) if w['us']=='Expired' else inf
  nr=min([u for u in (death,vp) if h<u<=b]+[inf])
  assert int(nr<inf)==int(x['含后续非肾'])
  first=num(x['首发分钟']);renal=x['首项']=='肾'
  assert (nr==first<inf)==bool(int(x['非肾']))
  flag=any(int(Q[k][c]) for c in ['P未决','P再启']) or int(B[k]['弱线索']) or int(B[k]['差异'])
  alt='非肾或无事件';change='不涉及';match=False
  if renal:
   samp=defaultdict(list)
   for t,s,u in raw:
    if t<=b:samp[t].append((s,u))
   r=sorted((t,*max(g)) for t,g in samp.items() if len(set(y for a,y in g))==1)
   def refs(t,v,omit):
    g=[(s,u) for s,a,u in r if t-10080<=s<t and s<=a<=t and (not omit or s!=pr[0])]
    return g,[(s,u) for s,u in g if v+1e-7>=min(u*1.5,u+.3 if t-s<=2880 else inf)]
   e=[(t,refs(t,u,False),refs(t,u,True)) for t,a,u in r if h<t<=b]
   hit=next(a for a in e if a[1][1])
   assert hit[0]==first
   match=pr in hit[1][1]
   assert int(match)==int(x['可同标本'])
   t2=min([t for t,_,(_,f) in e if f]+[inf])
   assert int(t2==inf)==int(x['移除无肾']) and int(t2>first)==int(x['仅同标本'])
   alt='同刻仍达标' if t2==first else '延后' if t2<inf else '可比未再达标' if any(g for t,_,(g,_) in e if t>=first) else '无可比对'
   change='仍肾' if t2<nr else '非肾记录' if nr<inf else '无其他记录'
  bp2={}
  for j in ['nm','im']:
   rec=[(t,v,s) for l,t,s,v in R[i] if l==j and h-360<=t<=s<=h]
   if rec:
    t,v,s=max(rec)
    if len({u for y,u,a in rec if y==t})==1:bp2[j]=(t,v,s)
  m2=bp2.get('nm',bp2.get('im'))
  qa.append(dict(库=d,id=i,时点=x['时点'],折=x['折'],事件=int(x['候选']),首肾=int(renal),非肾=int(x['非肾']),含后续=int(nr<inf),未决=int(x['升压未决']),额外线索=int(flag and nr==inf and not int(x['升压未决'])),同标本=int(match),替代=alt,移除后=change,压时序疑点=int(m[2]<m[0]),有创更新=int(len(bp)==2 and bp['im'][0]>bp['nm'][0]),肌酐时距=h-pr[0],压力时距=h-m[0],倒序分钟=max(0,m[0]-m[2]),替换=int(m2!=m),修订无创=int('nm' in bp2),修订MAP=m2[1] if m2 else '',修订时距=h-m2[0] if m2 else '',线索源=''.join(c for c in ['P未决','P再启'] if int(Q[k][c]))+''.join(c for c in ['弱线索','差异'] if int(B[k][c]))))
 for h in ['6','12','24','48','联合']:
  z=[x for x in qa if x['库']==d and h in ('联合',x['时点'])]
  a=dict(库=d,时点=h,行=len(z),人数=len({x['id'] for x in z}),**{k:sum(x[k] for x in z) for k in '事件 首肾 非肾 含后续 未决 额外线索 同标本 压时序疑点 有创更新'.split()},**{k:sum(x['替代']==k for x in z) for k in ['同刻仍达标','延后','可比未再达标','无可比对']},非肾替代=sum(x['移除后']=='非肾记录' for x in z))
  stats.append(a)
  if h=='联合':print(a,Counter((x['替代'],x['移除后']) for x in z))
save(P/'独立核验.csv',qa);save(G/'核验.csv',stats);check()
