from lock import *
import csv,math,bisect
guard()
def read(p):return list(csv.DictReader(open(p,encoding='utf-8-sig')))
data=read(L/'private/E03.csv')
co={(r['分析'],r['参数数'],r['留出折']):r for r in read('系数.csv')}
assert len(co)==36
n=0
for r in read('表现.csv'):
 k=r['分析']
 if k not in ['总分12','总分6','运动12','回退']:continue
 pos=[];neg=[];loss=[]
 for x in data:
  if x['库']!=r['库']:continue
  var='总分12' if k=='回退' else k
  if not x[var] and k!='回退':continue
  p=float(x['pred'])
  if x[var] and (r['模型']=='扩展' or (r['模型']=='参照' and k!='回退')):
   c=co[var,'5' if r['模型']=='扩展' else '4',x['折'] or '0']
   z=float(c['截距'])+sum(float(x[j])*float(c[j if j!='时点' else '小时']) for j in ['hr','rr','spo','时点'])+float(c['评分'] or 0)*float(x[var])
   p=1/(1+math.exp(-z))
  y=int(x['候选']);(pos if y else neg).append(p);loss.append((p-y)**2)
 neg.sort()
 auc=sum(bisect.bisect_left(neg,p)+bisect.bisect_right(neg,p) for p in pos)/2/len(pos)/len(neg)
 assert abs(auc-float(r['AUROC']))<1e-8 and abs(sum(loss)/len(loss)-float(r['Brier']))<1e-10
 n+=1
assert n==24
print(n)
Path('结果核验.json').write_text(json.dumps({p:sha(p) for p in ['run.py','verify.py','系数.csv','表现.csv','差值.csv','锁定/manifest.json']},ensure_ascii=False,indent=2),encoding='utf8')
Path('E03结果.md').write_text("""# E03 v1.0 神经功能增量研究

E03 已按研究者授权锁定。沿用四个预测时点及未来 24 小时三项复合结局。以原四项加最近 12 小时连续 GCS 总分为 M3。MIMIC 以患者五折折外预测，eICU 使用全开发集系数，无外部更新。共同样本参照为同样本重估的四参数模型。回退策略与原 M0 配对比较。未改动既往模型。

|评价|患者及事件患者|参照 AUROC → 扩展|参照 Brier → 扩展|Brier 差及患者重抽样 95% 区间|
|---|---|---|---|---|
|MIMIC 共同样本|1112 / 100|0.589 → 0.666|0.04760 → 0.04688|−0.00072 [−0.00173, 0.00021]|
|eICU 共同样本|1408 / 90|0.599 → 0.737|0.03972 → 0.03814|−0.00158 [−0.00283, −0.00052]|
|MIMIC 回退|1113 / 100|0.593 → 0.668|0.04783 → 0.04712|−0.00072 [−0.00175, 0.00022]|
|eICU 回退|1952 / 134|0.589 → 0.685|0.04132 → 0.04019|−0.00113 [−0.00198, −0.00036]|

主要结果为外部共同样本 Brier 差。按医院整组重抽 2000 次仍为负，区间 [−0.00294, −0.00039]。患者配对 AUROC 差 +0.139 [0.081, 0.202]。所有区间固定预测，不含重新拟合的不确定性。内部 Brier 增益仍不确定。外部共同样本平均预测 5.62%，观察 4.12%，校准斜率 1.19。全队列策略平均预测 5.63%，观察 4.29%，斜率 1.03。不能以斜率接近 1 代替平均风险校准。

## 适用范围

- 外部低分组平均预测从 6.47% 升至 15.74%，观察 15.51%。组均值接近不代表组内能准确区分个体。
- 30 家无可用评分医院的 661 个时点全部回退，表现不变。缺失影响推广，不能将 0.737 用于描述整个外部队列。
- 6 小时总分和 12 小时运动分项的外部 AUROC 增量分别为 0.138、0.124，运动分项按医院重抽的 Brier 差区间含零。MIMIC 主分析 221 个时点采用明确插管的语言项评分。eICU 无对等标记，镇静影响未排除。
- 外部共同样本非肾首发与无事件的排序从 0.535 升至 0.828，仅 29 名非肾首发患者。肾首发从 0.624 升至 0.702。均使用原复合风险分数，排除其他首发分量，不作单独结局概率解释。
- 本轮已使用两库汇总设计扩展，按探索性报告。保留原主分析，避免同 E02 不同人群直接排名。建议下一步核查医院异质性、校准曲线及观察机会差异，暂不增加变量或据此部署。

## 文件说明

表现.csv 含四时点、各分量和校准指标。差值.csv 为配对扩展减参照，平均预测差与校准参数差不等同改善幅度。系数.csv 中折 0 用于外部评价。24 行核心表现已按原始尺度系数、事件与非事件成对排序及平方误差独立复算。""",encoding='utf-8-sig')
