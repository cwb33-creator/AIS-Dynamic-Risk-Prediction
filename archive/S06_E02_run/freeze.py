from base import *
import numpy as np,datetime,shutil,json,hashlib
D=U.parent;S=D/'S06_v01';Q=D/'S06_E02_QA';E=D/'S06_E02';L=U/'锁定'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def guard():
 for x in read(S/'汇总/运行校验.csv'):assert sha(S/x['文件'])==x['SHA256']
 for p,v in json.loads((S/'锁定/SHA256.json').read_text()).items():assert sha(S/'锁定'/p)==v
 if L.exists():
  for p,v in json.loads((L/'SHA256.json').read_text()).items():assert sha(L/p)==v
def key(x):return x['库'],x['id'],x['时点']
def idx(f):return {key(x):x for x in read(f)}
if __name__=='__main__':
 guard();orig=idx(Q/'private/独立核验.csv');r=idx(P/'独立核验.csv');z=idx(E/'private/核对.csv');u=idx(D/'review12/private/候选状态.csv')
 assert r.keys()==orig.keys()
 a=[]
 for k,x in z.items():
  t=r.get(k)
  if t:assert orig[k]=={j:t[j] for j in orig[k]}
  x['配对']=int(bool(t and t['修订MAP']))
  if x['配对']:
   assert 0<=float(t['修订时距'])<=360 and float(x['cr'])>0 and float(x['肌酐时刻'])<=int(x['预测截止'])
  x.update(MAP2=t['修订MAP'] if t else '',无创2=t['修订无创'] if t else '',非肾不明=int(t and (int(t['未决']) or int(t['额外线索']) and u[k]['分类']!='短时未达标') or 0),替代=t['替代'] if t else '',移除后=t['移除后'] if t else '')
  a.append(x)
 for d,n,e,m,y,g in [('M',2576,130,1110,99,2),('E',4480,192,1948,132,4)]:
  q=[x for x in a if x['库']==d and x['配对']]
  assert (len(q),sum(int(x['候选']) for x in q),len({x['id'] for x in q}),len({x['id'] for x in q if int(x['候选'])}),sum(x['非肾不明'] for x in q))==(n,e,m,y,g)
  assert len({(x['id'],x['折']) for x in q})==m
 L.mkdir();(L/'private').mkdir();save(L/'private/研究快照.csv',a)
 for p in [E/'E02_肌酐与MAP扩展分析方案_审议稿.pdf',Q/'E02_锁定前最终审查与修订建议.md',Q/'汇总/修订口径.csv',Q/'汇总/五折.csv',Q/'汇总/规划情景.csv',U/'recheck.py',U/'freeze.py',S/'锁定/SHA256.json']:
  shutil.copyfile(p,L/(p.name if p.suffix!='.json' else 'M0原锁定.json'))
 (L/'正式锁定.md').write_text("""# AIS v0.1 主线 · E02 v1.0 正式锁定
生效时间 """+datetime.datetime.now().astimezone().isoformat()+"""
    
据用户明确确认，现有伦理审批和数据使用许可覆盖 E02，接受肌酐定义重叠、非肾事件稀少和样本量局限，批准修订 MAP 与共同队列并正式启动两项探索分析。此为授权记录，不代签、无新增人工裁定。附原方案 PDF、最终审查及队列快照，优先次序为本记录、最终审查、初稿。历史稿的待审或未启动状态已由本记录取代。M0 及血氧研究不变。
    
主比较用配对标志为 1 的时点，MIMIC 2576，eICU 4480。未配对行仅用于原 M0 重抽样。严格按观察时间≤存储时间≤时点，无创优先，前 6 小时。M1 加 log₂ 最近已返回肌酐，M2 加 MAP/10。分别对共同样本重估全部系数，普通 Logistic，时点等权。主对照 M0 保持原折外及外部预测。M0c 为共同训练参照。主要指标为配对 ΔBrier（扩展减对照），M1 优先、M2 平行，不依据结果筛选模型。保持原患者五折，内部按患者并集重抽 2000 次，原折不变，分别在相应训练样本重拟合；外部固定模型，按患者及医院各重抽 2000 次。95% 百分位区间，报告失败。非肾仅比较排序。首发非肾与无事件对照；另核查全窗任何非肾，排除不明。肌酐参照移除只做定义依赖诊断，未判者不转阴。不对新定义重新训练。敏感性用原模型分数做限制评价，患者等权另作加权训练。按审查稿的停止规则解释。属于事后探索，不作确证或部署推荐。
""",encoding='utf-8-sig')
 (L/'SHA256.json').write_text(json.dumps({str(p.relative_to(L)):sha(p) for p in L.rglob('*') if p.is_file()},indent=2));guard();print('OK',sha(L/'SHA256.json'))
