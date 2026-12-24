from identify import *
R=main()
G=D/'汇总';G.mkdir(exist_ok=True)
def total(sub,k):return len({a['id'] for a in sub if a[k]})
def count(sub):return len({a['id'] for a in sub})
def summary():
 out=[];audit=[];sizes=[];ages=[]
 for d in 'ME':
  for h in [6,12,24,48,0]:
   z=[x for x in R if x['库']==d and (not h or x['时点']==h)]
   base=dict(库=d,小时=h or '去重')
   for k in ('时序AIS','新时序','代理口径','双源','新增','转出'):
    if d=='E' and k=='代理口径':continue
    sub=[x for x in z if x[k]]
    row=dict(**base,口径=k,候选=count(sub))
    for v in '肾风险 复测 AKI 死亡异常 死亡 通气风险 通气直接 通气近时旁证 升压风险 升压阳速 升压持续线索 复合风险 复合信号 复合较严信号 复合仅肌酐 复合缺复测 三项跨小时 加MAP跨小时'.split():row[v]=total(sub,v)
    out.append(row)
    if h and k in ('新时序','代理口径','时序AIS'):
     for den,e in [('复测','AKI'),('','死亡'),('通气风险','通气直接'),('升压风险','升压阳速'),('复合风险','复合信号')]:
      n=row[den] if den else row['候选']-row['死亡异常'];p=row[e]/n
      a=dict(**base,口径=k,事件=e,分母=n,信号=row[e],百分比=round(100*p,2))
      for npar in (3,6,10):
       for rr in (.05,.10,.15):a[f'需{npar}参数R{rr}']=need(p,npar,rr) if 0<p<1 and d=='M' else ''
      sizes.append(a)
   if d=='M':
    for grp in sorted(set(a['锚组'] for a in z)):
     t=[a for a in z if a['锚组']==grp]
     ages.append(dict(**base,锚组=grp,N=count(t),**{v:total(t,v) for v in '影像可见 时序AIS 新时序 新增 急诊独增'.split()}))
   audit.append(dict(**base,N=count(z),**{v:total(z,v) if v in z[0] else '' for v in '时序AIS 新增 转出 新时序 影像可见 印象支持 影像与结构重合 延迟或倒序仅有 影像否定交错 仅所见 补遗疑点 急诊支持 急诊出血 急诊独增 入组出血疑点 待核冲突 双源'.split()}))
   if h:assert total(z,'时序AIS')+total(z,'新增')-total(z,'转出')==total(z,'新时序')
 for f,a in [('候选与事件',out),('来源核对',audit),('样本量',sizes),('锚定年份',ages)]:save(G/(f+'.csv'),a)
summary()
