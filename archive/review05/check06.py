from base05 import *
J=V.parent/'review06';J.mkdir(exist_ok=True)
lab=defaultdict(set)
for x in rows(A/'Elab.csv'):
 if x['k']=='creatinine' and x['u']=='mg/dl' and float(x['v'])>0:lab[x['id']].add((float(x['t']),float(x['st'] or 'inf')))
z=[x for x in rows(L/'核验状态.csv') if x['库']=='E']
for x in z:
 h=int(x['小时'])*60
 pre=[(t,s) for t,s in lab[x['id']] if h-10080<=t<=h]
 bad=any(s<t for t,s in pre);ok=any(t<=s<=h for t,s in pre)
 assert bad==int(x['倒序']) and (not ok)==int(x['无可靠基线'])
 x['status']='失去基线' if not ok else '保留其他基线' if bad else '正常'
assert len(z)==4761
def people(a):return len({x['id'] for x in a})
def count(a):return sum(int(x['信号']) for x in a)
def event(a):return people([x for x in a if int(x['信号'])])
res=[];q=[]
for h in ['6','12','24','48','合计']:
 a=[x for x in z if h=='合计' or x['小时']==h]
 for name in ['正常','保留其他基线','失去基线']:
  b=[x for x in a if x['status']==name]
  q.append(dict(时点=h,状态=name,行=len(b),患者=people(b),信号行=count(b),信号患者=event(b),站点=len(set(x['站点'] for x in b)),提前活出率=rate(sum(x['组']=='活出' for x in b),len(b))))
 for k in ['全部','基础','单项','综合']:
  b=[x for x in a if k=='全部' or int(x[k])]
  for label,c in [('原筛查',b),('限有可靠基线',[x for x in b if x['status']!='失去基线']),('排全部倒序',[x for x in b if x['status']=='正常'])]:
   res.append(dict(时点=h,方案=k,口径=label,行=len(c),患者=people(c),信号行=count(c),信号患者=event(c),站点=len(set(x['站点'] for x in c))))
save(J/'基线核验.csv',q);save(J/'外部样本敏感性.csv',res)
def tb(arr):
 return '\n|'+'|'.join(arr[0])+'|\n'+'|---'*len(arr[0])+'|\n'+'\n'.join('|'+'|'.join(map(str,r.values()))+'|' for r in arr)+'\n'
(J/'外部样本复查.md').write_text("""# eICU 预测前肌酐时间核验

沿用[第五轮三种方案](../review05/方案比较.md)。所有数字来自本地快照，按患者时点核对采样和修订先后。基线候选限制为同住院最近7天内有效肌酐且采样≤修订≤预测时点。基线倒序者再区分是否仍有可见的合格标本。正常仅指未见基线时间倒序。不同状态人数可重叠，合计行按患者时点统计。信号未经裁定。提前活出率单位为百分比。
"""+tb(q)+"""
## 跨时点独立外部样本

保留其他基线仅表示技术上有替代标本，不能排除未识别的既往 AKI。失去基线者的非肾事件仍在原清单保留。此处仅测算对分母的影响，未重定义终点或把缺测当阴性。
"""+tb([r for r in res if r['时点']=='合计'])+"""
建议对无可靠基线者单列肾风险未知；有其他基线者经核实既往时间线后再考虑恢复。同步报告原筛查与严格排除结果，避免把预测后是否复测作为入组条件。外部库不参与开发。""",encoding='utf-8-sig')
sites={x['站点'] for x in z if x['status']=='失去基线'}
ss=[]
for h in ['6','12','24','48','合计']:
 for label in [True,False]:
  a=[x for x in z if (x['站点'] in sites)==label and (h=='合计' or x['小时']==h)]
  ss.append(dict(时点=h,组='涉及' if label else '其余',行=len(a),人数=people(a),失去基线=sum(x['status']=='失去基线' for x in a),信号行=count(a),信号人数=event(a),复测率=rate(sum(int(x['复测']) for x in a),len(a))))
save(J/'站点分层.csv',ss)
with open(J/'外部样本复查.md','a',encoding='utf8') as f:f.write('\n\n## 站点集中性\n\n涉及组为至少一条记录失去可靠基线的5家医院，按全样本定义。复测率为有采样记录的比例，不保证时间有效。不能据此推断医院诊疗质量。\n'+tb(ss))
print(tb(ss[-2:]),tb([a for a in res if a['方案']=='全部' and a['口径']=='限有可靠基线']))
