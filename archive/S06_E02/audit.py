from base import *
import json,hashlib,numpy as np
D=U.parent;S=D/'S06_v01';L=S/'锁定'
def check():
 for f in read(S/'汇总/运行校验.csv'):assert hashlib.sha256((S/f['文件']).read_bytes()).hexdigest()==f['SHA256']
 for f,v in json.loads((L/'SHA256.json').read_text()).items():assert hashlib.sha256((L/f).read_bytes()).hexdigest()==v
check()
def key(x):return x['库'],x['id'],x.get('时点',x.get('小时'))
ref={key(r):r for r in read(D/'review14/private/滚动审查.csv')}
z={key(r):r for r in read(L/'private/候选分析队列.csv') if r['基础']=='1'}
X=list(read(D/'S06_d01/private/复核.csv'))
assert len(z)==len(X)==len(set(map(key,X)))==7107
for r in X:assert all(r[k]==v for k,v in z[key(r)].items())
def cross(a,b):return 0<b[0]-a[0]<=10080 and (b[1]+1e-7>=1.5*a[1] or b[0]-a[0]<=2880 and b[1]-a[1]>=.3-1e-7)
inf=math.inf
stats=[];fold=[];details=[]
for d in 'ME':
 C=defaultdict(lambda:defaultdict(set))
 for r in read(A/(d+'lab.csv')):
  if r['k'] in ('50912','creatinine') and r['u']=='mg/dl' and 0<float(r['v'])<inf:C[r['id']][float(r['t'])].add((float(r['v']),float(r['st'] or 'inf')))
 for x in X:
  if x['库']!=d:continue
  h=int(x['预测截止']);b=float(x['观察截止']);u=ref[key(x)]
  a=sorted((t,min(V)[0],max(s for v,s in V)) for t,V in C[x['id']].items() if len({v for v,s in V})==1 and t<=b)
  cr=max(j for j in a if h-10080<=j[0]<=j[2]<=h)
  assert abs(cr[1]-float(x['cr']))<1e-6
  nr=min(float(u['死']),float(u['药']))
  assert nr==inf or h<nr<=b
  ev=x['首项']=='肾';t=float(x['首发分钟'] or inf);same=unique=lost=shift=0
  if ev:
   q=[(j,k) for j in a for k in a if j[0]<=j[2]<=k[0] and h<k[0]<=b and cross(j,k)]
   at=[j for j,k in q if k[0]==t];assert at
   same=int(cr in at);unique=int(same and len(at)==1)
   no=min((k[0] for j,k in q if j!=cr),default=inf)
   lost=int(unique and no==inf);shift=int(unique and no<inf and no>t)
   assert lost+shift==unique
  x.update(共同=int(bool(x['map'])),肌酐时刻=cr[0],首肾=int(ev),非肾=int(x['首项'] in ('药','死')),含后续非肾=int(nr<inf),可同标本=same,仅同标本=unique,移除无肾=lost,移除延后=shift,无替代且无非肾=int(lost and nr==inf),回退=int(not x['nm'] and bool(x['im'])))
  assert not x['非肾'] or nr==t
 for subset in ['全','共同','仅无创']:
  for h in ['6','12','24','48','联合']:
   g=[r for r in X if r['库']==d and h in ['联合',r['时点']] and (subset=='全' or (r['共同'] if subset=='共同' else r['nm']))]
   def num(k):return sum(int(r[k]) for r in g)
   def people(k):return len({r['id'] for r in g if int(r[k])})
   row=dict(库=d,资料=subset,小时=h,人=len({r['id'] for r in g}),行=len(g),事件人=people('候选'),事件=num('候选'),肾人=people('首肾'),非肾人=people('非肾'),药=sum(x['首项']=='药' for x in g),死=sum(x['首项']=='死' for x in g),**{k:num(k) for k in '首肾 非肾 含后续非肾 可同标本 仅同标本 移除延后 移除无肾 无替代且无非肾 升压未决 回退'.split()})
   stats.append(row)
   if h=='联合' or subset=='共同':print(*row.values())
   if subset!='共同' or h!='联合' or d=='E':continue
   for j in range(1,6):
    for use in ['训练','验证']:
     a0=[r for r in g if (r['折']==str(j))==(use=='验证')]
     fold.append(dict(折=j,用途=use,人=len(set(x['id'] for x in a0)),事件人=len(set(x['id'] for x in a0 if int(x['候选']))),非肾人=len(set(x['id'] for x in a0 if x['非肾']))))
   for label in ['候选','非肾']:
    mat=defaultdict(lambda:[0,0])
    for x in g:
     m=mat[x['id']];m[0]+=1;m[1]+=int(x[label])
    n=len(mat);pat,freq=np.unique(np.array(list(mat.values())),axis=0,return_counts=True)
    b=np.random.default_rng(81217).multinomial(n,freq/n,size=4000);m,e=pat.T
    N=b@m;p=(b@e)/N
    mx=1-np.exp(2*(p*np.log(p)+(1-p)*np.log(1-p)))
    for rho in [.25,.5,1]:
     eff=N*N/(N+rho*(b@(m*m)-N))
     for k in [4,5,6]:
      for r2 in [.05,.10,.15]:
       req=np.ceil(np.maximum.reduce([k/((s-1)*np.log(1-r2*mx/s)) for s in [.9,r2/(r2+.05)]]+[1.96**2*p*(1-p)/.05**2]))
       details.append(dict(标签=label,参数=k,相关=rho,R2=r2,折算=round(np.median(eff)),需求=round(np.median(req)),达标率=round(100*np.mean(eff>=req),2),情景人数90=math.ceil(n*np.quantile(req/eff,.9))))
save(P/'核对.csv',X);save(G/'配对与重叠.csv',stats);save(G/'五折.csv',fold);save(G/'样本量.csv',details)
for r in details:
 if r['相关']==.5 and r['R2']==.1:print(*r.values())
check()
