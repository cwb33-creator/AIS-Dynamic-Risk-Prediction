from base import *
from itertools import combinations
D=U.parent;inf=math.inf
X=list(read(D/'review12/private/候选状态.csv'))
def key(x):return (x['库'],x['id'],x['时点'])
assert len(X)==len(set(map(key,X)))==7809
V={key(r):r for r in read(D/'review10/private/逐项.csv')}
def cross(x,y):
 return 0<y[0]-x[0]<=10080 and (y[1]+1e-7>=1.5*x[1] or (y[0]-x[0]<=2880 and y[1]-x[1]>=.3-1e-7))
B=defaultdict(list);L=[];pairs=[];agg=[];other=[]
for d in 'ME':
 W={x['id']:x for x in read(A/(d+'w.csv'))}
 C=defaultdict(lambda:defaultdict(set))
 for r in read(A/(d+'lab.csv')):
  if r['k'] in ('50912','creatinine') and r['u']=='mg/dl' and 0<float(r['v'])<inf:C[r['id']][float(r['t'])].add((float(r['v']),float(r['st'] or 'inf')))
 for x in X:
  if x['库']!=d:continue
  i=x['id'];w=W[i];h=int(x['时点'])*60
  ue=float(w['ue']);he=float(w['he']);dt=float(w.get('dt') or 'inf') if d=='M' else ue if w['us']=='Expired' else inf
  b=min(ue,he,dt,h+1440)
  assert b>h
  cr=[(t,min(vals)[0],max(s for v,s in vals)) for t,vals in sorted(C[i].items()) if len({v for v,s in vals})==1]
  base=[y for y in cr if h-10080<=y[0]<=h and y[2]<=h]
  aki=min((y[0] for y in cr if h<y[0]<=b and any(cross(z,y) for z in base)),default=inf)
  roll=min((y[0] for y in cr if h<y[0]<=b and any(cross(z,y) and z[0]<=z[2]<=y[0] for z in cr)),default=inf)
  prev=any(cross(z,y) for z in base for y in base)
  if x['肾疑点']=='1':aki=inf
  assert (aki<inf)==bool(int(x['AKI']))
  death=dt if h<dt<=b else inf
  assert (death<inf)==bool(int(x['死亡']))
  v=V.get(key(x));p=float(v['起始']) if v and v['持续']=='1' else inf
  if p<inf:assert h<p<=b-30 and float(v['持续跨度'])>=30
  ev={'肾':aki,'药':p,'死':death};t=min(ev.values())
  assert (t<inf)==bool(int(x['补充']))
  if x['暂排']=='1':continue
  assert (t<inf)==bool(int(x['候选']))
  r=dict(库=d,id=i,小时=h//60,截止=b,可用=int(x['可观察']),状态=x['状态'],肾=aki,药=p,死=death,首发=t,滚动=roll,首项=''.join(k for k,a in ev.items() if a==t and t<inf),既往肾=int(prev),边界=int(t<inf and t==b),基础=x['基础'],单项=x['单项'],裁定='')
  B[d,i].append(r);L.append(r)
for (d,i),z in B.items():
 z.sort(key=lambda r:r['小时']);t=min(x['首发'] for x in z)
 for x in z:
  h=x['小时']*60
  status='已发生' if t<=h else '无可用标签' if not x['可用'] else '同一首发' if t==x['首发']<inf else '首发偏移' if t<=x['截止'] and x['首发']<inf else '窗内未标' if t<=x['截止'] else '窗外或无'
  origin=next((w for w in z if w['首发']==t),None)
  x.update(来源=origin['首项'],滚动吻合=int(t<inf and t==x['滚动']),核实时长足=int(x['截止']-t>=30),跨窗=status,疑点遮挡=int(not x['可用'] and h<t<=x['截止']),最早=t)
 for x,y in combinations(z,2):
  h=y['小时']*60;u=x['首发'];v=y['首发'];b=x['截止'];a=int(x['可用'] and y['可用'])
  cat='后点已发生' if u<=h else '不可配对' if not a else '同一首发' if u==v<inf else '两次不同' if u<inf and v<inf else '后窗漏标' if u<inf else '前窗未标' if v<=b else '仅后窗新增' if v<inf else '均无信号'
  pairs.append(dict(库=d,id=i,配对=str(x['小时'])+'-'+str(y['小时']),重叠=int(b>h),可用=a,分类=cat,同刻异项=int(cat=='同一首发' and x['首项']!=y['首项']),前窗状态=x['状态'],后窗状态=y['状态'],裁定=''))
for d in 'ME':
 for h in [6,12,24,48,'合并']:
  z=[x for x in L if x['库']==d and h in ('合并',x['小时'])]
  v=[x for x in z if x['首发']<inf];c=Counter(r['跨窗'] for r in z)
  r=dict(库=d,小时=h,保留=len(z),可用=sum(x['可用'] for x in z),信号=len(v),人数=len(set(x['id'] for x in v)),肾=sum(x['首项']=='肾' for x in v),药=sum(x['首项']=='药' for x in v),死=sum(x['首项']=='死' for x in v),并列=sum(len(x['首项'])>1 for x in v),既往肾=sum(x['既往肾'] for x in z),已发生=c['已发生'],首发偏移=c['首发偏移'],窗内未标=c['窗内未标'],遮挡=sum(x['疑点遮挡'] for x in z),截止同刻非死=sum(x['边界'] and '死' not in x['首项'] for x in v))
  agg.append(r);print(*r.values())
 for p in sorted(set(x['配对'] for x in pairs)):
  z=[x for x in pairs if x['库']==d and x['配对']==p];c=Counter(x['分类'] for x in z)
  r=dict(库=d,配对=p,总对=len(z),重叠=sum(x['重叠'] for x in z),可配=sum(x['可用'] for x in z),**{k:c[k] for k in '同一首发 仅后窗新增 均无信号 两次不同 前窗未标 后窗漏标 后点已发生 不可配对'.split()},同刻异项=sum(x['同刻异项'] for x in z));other.append(r);print(*r.values())
 print(Counter((len(z),len({x['首发'] for x in z})) for (a,i),g in B.items() if a==d and (z:=[x for x in g if x['首发']<inf])))
save(P/'窗口核查.csv',L);save(P/'配对.csv',pairs);save(G/'首发.csv',agg);save(G/'配对.csv',other)
