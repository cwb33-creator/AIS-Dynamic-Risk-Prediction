from pathlib import Path
import hashlib,csv,json,datetime,shutil
L=Path('锁定');P=Path('private');G=Path('汇总')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def rows(f):
 with open(f,encoding='utf-8-sig',newline='') as s:return list(csv.DictReader(s))
def check():
 for p,v in json.loads((L/'SHA256.json').read_text()).items():assert sha(L/p)==v
if __name__=='__main__':
 D=Path('../review15')
 for a in rows(D/'汇总/文件校验.csv'):assert sha(D/a['文件'])==a['SHA256']
 z=rows(D/'private/候选分析队列.csv')
 assert len(z)==len({(x['库'],x['id'],x['时点']) for x in z})==7637
 for d,k,n,e,m,v in [('M','基础',1113,100,2589,131),('M','单项',1051,92,2285,121),('E','基础',1952,134,4518,194),('E','单项',1945,132,4485,192)]:
  a=[x for x in z if x['库']==d and int(x[k])]
  assert (len(set(x['id'] for x in a)),len(set(x['id'] for x in a if int(x['候选']))),len(a),sum(int(x['候选']) for x in a))==(n,e,m,v)
  if d=='M':assert len(set((x['id'],x['折']) for x in a))==n and set(x['折'] for x in a)==set('12345')
  else:assert all(not x['折'] for x in a)
 for x in z:
  h=60*int(x['时点']);assert h==int(x['预测截止']) and h<float(x['观察截止'])<=h+1440
  assert not x['正式裁定'] and (not int(x['候选']) or h<float(x['首发分钟'])<=float(x['观察截止']))
 L.mkdir();P.mkdir();G.mkdir();(L/'private').mkdir()
 for f in ['最终候选研究方案.docx','统计分析计划.docx','研究组锁定决策表.xlsx']:shutil.copyfile(Path('../review14')/f,L/f)
 for f in ['候选分析队列.csv','升压处置.csv','肾复核.csv','纳排.csv']:shutil.copyfile(D/'private'/f,L/'private'/f)
 for f in ['五折.csv','样本分布.csv','文件校验.csv']:shutil.copyfile(D/'汇总'/f,L/f)
 for f in ['cohort.py','renal.py']:shutil.copyfile(D/f,L/f)
 (L/'正式锁定记录.md').write_text("""# AIS v0.1 · 研究方案、统计分析计划和分析队列正式锁定
生效时间 """+datetime.datetime.now().astimezone().isoformat()+"""

依据本次用户明确确认，现有审批及数据使用许可覆盖修订范围，接受样本量和外部验证限制，授权主分析与探索分析。此处记录用户授权，不代签、不生成临床裁定。SHA256 清单列明锁定文件。随附第十四轮方案及统计分析计划原文留作版本依据，原稿中的待审状态、试算分母与未定事项按本记录和第十五轮实际队列替代。原决定表仅为历史依据。任何后续变更单列。

## 生效方案
沿用第十五轮首个合格住次与可见性筛选。预测 ICU 6、12、24、48 小时后各 24 小时内首次记录的肌酐型 AKI、持续升压药新启动或 ICU 死亡。在本次 ICU 内截至存活出科、住院结束或窗口结束。先活出为竞争事件，固定窗编码无已记录事件。未测不能解释为排除生理 AKI。正式采用滚动基线及第十五轮未决处理。首次采样达标时间用于标签，预测后证据不得入预测变量。24 项中 18 项通过，6 项暂挂。66 项药物未决中 1 项独立肾阳性，其余暂挂。候选列为规则定义的分析结局，无人工金标准。MIMIC 2705 与 eICU 4932 个时点，患者级明细只在本机。
## 生效统计计划
四参数主模型为普通 Logistic，截距、最近心率、呼吸频率、SpO₂、线性小时。时点等权，基础完整病例。MIMIC 固定患者五折，折外合并与各时点报告。全开发集重拟合后原样应用于 eICU。既往已查看 eICU 汇总，禁止据此调参。探索比较限同一趋势完整人群，四项岭与增加呼吸频率斜率的五项岭。截距不惩罚，训练折内按总体标准差标准化。平均负对数似然加 λ/2 乘斜率平方和，25 档从 10⁻⁵ 至 10¹。外层训练患者按有无事件分层确定性内五折，共用分配，以合并内层折外平均对数损失最小选择，平局选强惩罚。全样本最终调参用原五折。主增量指标为 Brier 五减四。
    
内部患者整组重抽 2000 次，沿用固定分折，同一患者所有副本同折，每次重做训练、标准化与内层选择。外部固定模型，按患者与医院分别整组重抽 2000 次。百分位 95% 区间。AUPRC 用平均精确率，校准截距固定斜率为 1，校准斜率自由截距。无双类或不收敛标记失败。报告边界和不稳定。患病率基准仅来自开发训练集。附录敏感性按原计划分列，不用来改主模型。禁止临床部署解释。
""",encoding='utf-8-sig')
 (L/'SHA256.json').write_text(json.dumps({str(f.relative_to(L)):sha(f) for f in L.rglob('*') if f.is_file()},indent=2))
 check();print('lock OK',sha(L/'SHA256.json'))
