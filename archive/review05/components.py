from base05 import *
J=V.parent/'review06'
out=[];other=[]
for d in 'ME':
 b={(r['id'],r['时点']):r for r in rows(A/(d+'风险集.csv'))}
 x={(r['id'],r['小时']):r for r in rows(Q/'联核.csv') if r['库']==d and r['本轮']=='1'}
 for h in ['6','12','24','48','去重']:
  def pick(r):return h=='去重' or r['小时']==h
  def n(s):return len({r['id'] for r in s})
  z=[r for r in x.values() if pick(r)]
  def v(r,k):return int(b[r['id'],r['小时']][k])
  a=dict(库=d,时点=h,AIS=n(z))
  for k in '通气风险 通气直接 通气近时旁证 升压风险 升压阳速 升压持续线索 死亡'.split():a[k]=n([r for r in z if v(r,k)])
  a['死亡分母']=n([r for r in z if not v(r,'死亡异常')])
  other.append(a)
  for strict in [0,1]:
   t=[r for r in rows(L/'核验状态.csv') if r['库']==d and pick(r) and not(strict and int(r['无可靠基线']))]
   def flags(r):return [int(x[r['id'],r['小时']]['肾信号']),v(r,'通气直接'),v(r,'升压阳速'),v(r,'死亡')]
   assert all(any(flags(r))==bool(int(r['信号'])) for r in t)
   a=dict(库=d,时点=h,限可靠基线=strict,风险=n(t))
   for j,k in enumerate(['AKI','通气','升压','死亡']):a[k]=n([r for r in t if flags(r)[j]])
   a.update(非肾=n([r for r in t if any(flags(r)[1:])]),多项同窗=n([r for r in t if sum(flags(r))>1]),复合=n([r for r in t if any(flags(r))]))
   out.append(a)
   if strict:print(*a.values())
save(J/'复合组分.csv',out);save(J/'单项风险集.csv',other)
for r in other:
 if r['时点']=='去重':print(r)
