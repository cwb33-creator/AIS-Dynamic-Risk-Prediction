from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
import csv
def read(k):return list(csv.DictReader(open(k+'.csv',encoding='utf-8-sig')))
c=Canvas('E03_figures.pdf',pagesize=(600,760))
def txt(x,y,s,n=10,b=False,col='#19364A'):
 c.setFillColor(HexColor(col));c.setFont('Helvetica-Bold' if b else 'Helvetica',n);c.drawString(x,y,s)
def line(x,y,u,v,col,w=1):
 c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.line(x,y,u,v)
blue='#12449C';red='#C64424';gray='#748592'
for cal in [True,False]:
 txt(36,721,'E03    /    POST HOC ANALYSIS                                          '+('01' if cal else '02'),10,True,blue)
 txt(36,686,'Calibration by risk group' if cal else 'Decision curves by prediction strategy',22,True)
 for j,(label,col) in enumerate([('Reference',blue),('GCS strategy',red),('Ideal' if cal else 'Flag all',gray),('' if cal else 'Flag none','#182F3A')]):
  if label:line(40+j*132,659,56+j*132,659,col,2);txt(61+j*132,656,label)
 for i,(d,tag) in enumerate([('M','共同'),('E','共同'),('M','回退'),('E','回退')]):
  x=66+268*(i%2);y=393-273*(i//2);w=205;h=190
  txt(x,y+211,('MIMIC-IV' if d=='M' else 'eICU')+('  /  GCS available' if i<2 else '  /  Full cohort'),12,True)
  lo,hi=(0,16) if cal else (-1,6)
  X=lambda t:x+w*t/(16 if cal else 20)
  Y=lambda t:y+h*(t-lo)/(hi-lo)
  for t in (range(0,17,4) if cal else [-1,0,1,2,3,4,5,6]):
   line(x,Y(t),x+w,Y(t),'#DCE4EB',.6);txt(x-20,Y(t)-3,str(t),9)
  for t in (range(0,17,4) if cal else range(0,21,5)):txt(X(t)-4,y-13,str(t),9)
  txt(x+50,y-30,'Predicted risk (%)' if cal else 'Risk threshold (%)',10)
  c.saveState();c.translate(x-31,y+38);c.rotate(90);txt(0,0,'Observed events (%)' if cal else 'Net benefit per 100',10);c.restoreState()
  c.saveState();path=c.beginPath();path.rect(x,y,w,h);c.clipPath(path,stroke=0)
  if cal:line(x,y,x+w,y+h,gray)
  else:line(x,Y(0),x+w,Y(0),'#182F3A')
  rows=[r for r in read('校准' if cal else 'DCA') if r['库']==d and r['人群']==tag]
  for k,col in ([('Ref',blue),('M3',red)] if cal else [('全部',gray),('参照',blue),('扩展',red)]):
   pts=[(X(100*float(r['预测' if cal else '阈值'])),Y(100*float(r['观察' if cal else k]))) for r in rows if not cal or r['模型']==k]
   for (a,b),(u,v) in zip(pts,pts[1:]):line(a,b,u,v,col,1.6)
   if cal:
    c.setFillColor(HexColor(col))
    for a,b in pts:c.circle(a,b,2.8,fill=1,stroke=0)
  c.restoreState()
 txt(35,55,'Available GCS: paired refit vs M3. Full cohort: locked M0 vs M3 with M0 fallback.',10)
 txt(35,38,'Eight equal-count groups per model. Points represent prediction windows.' if cal else 'Exploratory thresholds 0.1-20%. Curves below -1 per 100 are clipped. No action threshold was selected.',9)
 c.showPage()
c.save()
from pathlib import Path
Path('E03补充分析.md').write_text("""# E03 补充分析｜固定预测，事后评价

## 外部表现差异

共同样本 M3 的 eICU 与 MIMIC AUROC 相差 0.0715。独立按患者整组重抽 2000 次，差的 95% 百分位区间为 −0.007 至 0.147。开发端使用折外分数，外部端使用全开发集系数。两者的样本构成和预测来源都有差异，固定预测区间未包括重新训练变异。

GCS ≤8 的时点占比为 MIMIC 7.1%、eICU 10.2%，较高分组事件率分别为 4.17%、2.83%。较高分组内 M3 的 AUROC 分别为 0.614 和 0.657。外部低分与高分之间的风险梯度、非肾首发的区分能力都可能影响总体排序。尚不能确定原因。仅比较同一家医院内的事件与无事件时点，43 家有两类记录的医院按正负时点对数加权，参照与 M3 分别为 0.632 和 0.759。增益不能全部归因于医院间差异。

## 缺失及干预线索

全队列回退策略按 eICU 医院在分析时点的评分覆盖率事后分层。30 家无评分医院表现不变。42 家有记录但覆盖不足 80% 的医院 AUROC 从 0.606 升至 0.676，Brier 差约 +0.0002。62 家覆盖至少 80% 的医院从 0.588 升至 0.721，Brier 差约 −0.0024。80% 只作描述。缺评分时点事件率 4.68%，有评分时点 4.12%。不能假设完全随机缺失。

以 GCS 之前 6 小时内丙泊酚、咪达唑仑或右美托咪定正速率输注线索核查镇静。MIMIC 用相交的输注区间且记录在预测前，eICU 用输注记录时点，无独立录入时间。气管线索分别用 MIMIC 当次插管语言项和 eICU 近期气管导管护理条目，后者只标出 12 个时点，敏感性有限。排除任一线索后，MIMIC 保留 2338 时点，参照与扩展 AUROC 为 0.559 和 0.627，eICU 保留 2939 时点，分别为 0.601 和 0.723。排除改变了病例组合，其他药物、单次给药和漏记仍可能影响评分。不可据此认定 GCS 反映纯神经损伤。

## 校准与决策曲线

外部全队列平均预测 5.63%，实际 4.29%。即使排序改善，平均风险仍高估。图 1 按各模型预测值各分为八个等量组，图 2 假设每个时点可独立触发一次进一步评估。净获益为真阳性比例减去假阳性比例乘以阈值赔率。下表为每千预测时点相对全程 M0 的净获益差，按医院重抽 2000 次，区间逐点计算，未校正多重比较。

|探索阈值|净获益差|95% 区间|
|---|---:|---:|
|2%|0.19|−0.06 至 0.75|
|5%|7.04|3.38 至 10.52|
|10%|3.86|0.82 至 7.49|
|15%|2.42|−0.26 至 5.30|

5% 和 10% 时策略的净获益点估计均高于全部标记和全部不标记。2% 时全标记更高。阈值为事后示例。未指定干预成本，未模拟重复警报、实际治疗或患者获益，不据此选择临床阈值。诊断表中无评分医院和缺失行采用回退预测。样本极少的 MIMIC 缺失层不可解释。

## Manuscript insert

In the external cohort, the discrimination gain persisted in within-hospital comparisons weighted by the number of event–nonevent pairs (AUROC 0.632 vs 0.759 across 43 hospitals). After excluding landmarks with recorded sedation or airway proxies, the external AUROC increased from 0.601 to 0.723. Exposure ascertainment differed between databases. At illustrative thresholds of 5% and 10%, the fallback strategy yielded incremental net benefits of 7.04 and 3.86 per 1,000 external prediction windows relative to the locked reference. Average risk remained overestimated. These post hoc comparisons do not establish a treatment threshold or patient-level benefit.
""",encoding='utf-8-sig')
import zipfile
with zipfile.ZipFile('E03_supplement.zip','w',8) as z:
 for k in ['E03_figures.pdf','E03补充分析.md','校准.csv','DCA.csv','净获益差.csv','医院覆盖.csv','诊断.csv','院内比较.csv','跨库差.csv']:z.write(k)
with zipfile.ZipFile('E03_supplement.zip') as z:assert z.testzip()==None
print(Path('E03_figures.pdf').stat().st_size)
