from pairs import *
z=list(read(P/'候选.csv'));old={(x['库'],x['id'],x['小时']) for x in z if x['方案']=='原四项'}
t=[]
for d in 'ME':
 for h in ['6','12','24','48','去重']:
  for label in ['原四项','去通气','去通气严升压','去两项支持']:
   a=[x for x in z if x['库']==d and h in [x['小时'],'去重'] and x['方案']==label and (d,x['id'],x['小时']) in old]
   n=len(set(x['id'] for x in a));e=len(set(x['id'] for x in a if int(x['信号'])))
   assert len(a)==sum(1 for u,i,s in old if u==d and h in [s,'去重'])
   t.append(dict(库=d,时点=h,方案=label,人数=n,信号=e))
save(G/'固定分母.csv',t)
for x in t:
 if x['时点']=='去重':print(*x.values())
