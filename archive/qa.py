from audit import *
def qa():
 assert cross((0,1),(2880,1.3)) and not cross((0,1),(2881,1.3))
 assert cross((0,1),(10080,1.5)) and not cross((0,1),(10081,1.5)) and not cross((0,1),(0,3))
 rows=[]
 for d in 'ME':
  w={r['id']:r for r in read(d,'w')}
  data=list(csv.DictReader(open(P/(d+'风险集.csv'),encoding='utf-8-sig')))
  for r in data:
   for k in r:
    if k not in ('库','id'):r[k]=int(r[k])
   assert r['AKI']<=r['复测']<=r['肾风险'] and r['通气近时旁证']<=r['通气直接']<=r['通气风险'] and r['升压持续线索']<=r['升压阳速']<=r['升压风险']
   assert r['复合较严信号']<=r['复合信号']<=r['复合风险'] and r['三项跨小时']<=r['三项双点']<=r['三项']
   rr=w[r['id']];h=r['时点']*60
   assert min(num(rr['ue']),num(rr['he']),num(rr.get('dt')))>h
   if r['死亡']:assert h<num(rr.get('dt',rr['ue']))<=h+1440 and not r['死亡异常']
  for h in [6,12,24,48,0]:
   a=[r for r in data if r['时序AIS'] and (not h or r['时点']==h)]
   def n(fn):return len({r['id'] for r in a if fn(r)})
   def sites(fn):return len({w[r['id']].get('site','M') for r in a if fn(r)})
   rows.append(dict(库=d,时点=h or '跨时点去重',人数=n(lambda r:1),站点=sites(lambda r:1),有输注表站点=sites(lambda r:r['输注表可见']) if d=='E' else '',有升压信号站点=sites(lambda r:r['升压阳速']),有通气信号站点=sites(lambda r:r['通气直接']),有AKI站点=sites(lambda r:r['AKI']),有死亡站点=sites(lambda r:r['死亡']),重复基线且复测=n(lambda r:r['重复基线复测']),重复基线AKI=n(lambda r:r['重复基线达标']),排疑AKI=n(lambda r:r['AKI'] and not(r['肌酐疑点'] or r['窗内透析'] or r['死亡异常'])),严格复合=n(lambda r:r['复合较严信号'] and not(r['肌酐疑点'] or r['窗内透析'])),复合仅AKI时点涉及人数=n(lambda r:r['复合仅肌酐']),无复测且无其他直接信号=n(lambda r:r['复合缺复测'])))
 save(OUT/'敏感性与站点.csv',rows)
 print('checks passed')
qa()
