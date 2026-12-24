from scores import *
for x in read(G/'验证.csv'):
 if x['方法']!='医院' and ((x['范围']=='联合' and (x['模型'] in ['M0','M1','M2'] and x['指标'] in ['AUROC','Brier','校准截距','校准斜率','平均预测'] or x['模型'] in ['M1−M0','M2−M0','M1−M0c','M2−M0c'] and x['指标'] in ['Brier','AUROC'])) or (x['范围'] in ['非肾首发','全窗非肾','去唯一依赖'] and x['模型'] in ['M1−M0','M2−M0'] and x['指标']==('Brier' if x['范围']=='去唯一依赖' else 'AUROC'))) or x['方法']=='医院' and x['范围']=='联合' and x['模型'] in ['M1−M0','M2−M0'] and x['指标']=='Brier':
  print(x['方法'],x['范围'],x['模型'],x['指标'],*[round(float(x[j]),6) for j in ['估计','下限','上限']])
for r in read(G/'贡献.csv'):
 if r['方法']!='医院':print(r['方法'],r['模型'],r['分量'],round(float(r['估计']),6))
