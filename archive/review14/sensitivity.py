from base import *
X=list(read(P/'窗口核查.csv'));src={(r['库'],r['id'],r['时点']):r for r in read(U.parent/'review12/private/候选状态.csv')}
for r in X:
 u=src[r['库'],r['id'],r['小时']]
 r['提前']=int(float(r['滚动'])<float(r['首发']))
 r['干净']=int(u['肾疑点']=='0')
 r['试算']=int(r['提前'] and r['干净'])
print(Counter((x['库'],x['状态'],x['干净']) for x in X if x['提前']))
for d in 'ME':
 z=[r for r in X if r['库']==d]
 print(d,Counter((x['小时'],x['状态']) for x in z if x['试算']))
 print('post',sum(any(r['id']==x['id'] and float(r['滚动'])<=int(x['小时'])*60 and r['试算'] for r in z) for x in z))
a=[]
for d in 'ME':
 for h in ['6','12','24','48','合并']:
  z=[x for x in X if x['库']==d and h in [x['小时'],'合并']]
  t=[x for x in z if x['试算'] and not x['首项']]
  v=[x for x in z if x['首项']]
  a.append(dict(库=d,小时=h,滚动更早=sum(x['提前'] for x in z),通过初筛=sum(x['试算'] for x in z),增加候选=len(t),原信号=len(v),情景信号=len(t+v),情景人数=len({x['id'] for x in t+v}),原人数=len({x['id'] for x in v})))
save(G/'滚动基线敏感性.csv',a);save(P/'滚动审查.csv',X)
print(a[4],a[-1])
