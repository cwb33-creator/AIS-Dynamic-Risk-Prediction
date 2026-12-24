from base import *
z=list(read(G/'情景.csv'))
t={(r['时点'],r['模型'],r['相关'],r['R2']):r for r in read(U.parent/'review12/汇总/重抽情景.csv') if r['口径']=='可观察'}
n=0
for r in z:
 if r['处置']=='暂挂' and r['资料'] in ('基础','单项') and r['R2'] in ('0.05','0.1','0.15'):
  a=t[r['时点'],'基础' if r['资料']=='基础' else '趋势' if r['参数']=='5' else '配对基础',r['相关'],r['R2']]
  assert all(a[k]==r[k] for k in ['人数','事件人数' if '事件人数' in a else '行','折算','需求','达标率'])
  n+=1
assert all(not r['正式裁定'] for r in read(P/'趋势核对.csv'))
print(n,len(z))
