from summarize import *
from hashlib import sha256
audit=[]
for d in 'ME':
 for h in [6,12,24,48]:
  data=[x for x in R if x['库']==d and x['时点']==h and x['新时序']]
  for k,p in [('全部',lambda x:True),('去冲突',lambda x:not x['待核冲突']),('去冲突并有复测或非肾事件',lambda x:not x['待核冲突'] and not x['复合缺复测']),('去冲突且有复测',lambda x:not x['待核冲突'] and x['复测']),('去冲突且三项趋势齐',lambda x:not x['待核冲突'] and x['三项跨小时'])]:
   z=[x for x in data if x['复合风险'] and p(x)]
   n=len(z);e=total(z,'复合信号')
   audit.append(dict(库=d,小时=h,情景=k,复合风险=n,复合信号=e,较严信号=total(z,'复合较严信号'),仅肌酐=total(z,'复合仅肌酐'),需三参数=need(e/n,3,.10) if d=='M' else '',需六参数=need(e/n,6,.10) if d=='M' else ''))
save(G/'复合敏感性.csv',audit)
old=list(rows(D.parent/'汇总'/'人数.csv'))
for a in old:
 if a['范围']!='时序':continue
 z=[x for x in R if x['库']==a['库'] and x['时点']==int(a['时点']) and x['时序AIS']]
 assert len(z)==int(a['N'])
 for k in '复测 AKI 死亡 通气直接 升压阳速 复合风险 复合信号'.split():assert total(z,k)==int(a[k])
for x in R:
 assert x['复合较严信号']<=x['复合信号']<=x['复合风险']
 assert not (x['新增'] and x['转出'])
 if x['库']=='M' and x['新增']:assert x['印象支持'] and not x['影像否定交错'] and not x['入组出血疑点']
import json
manifest=json.loads((D.parent/'本地校验.json').read_text(encoding='utf8'))
for file in ['private/M风险集.csv','private/E风险集.csv','private/M.pkl','private/Eadm.csv','audit.py','core.py']:
 assert sha256((D.parent/file).read_bytes()).hexdigest()==manifest[str(Path(file))]
print('baseline and time checks passed')
