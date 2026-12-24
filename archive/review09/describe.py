from base import *
import numpy as np
data=list(read(P/'核查.csv'))
def rate(n,d):return round(100*n/d,2) if d else ''
def n(a,k):return sum(int(x[k]) for x in a)
def uniq(a):
 return list({x['id']:x for x in sorted(a,key=lambda r:-int(r['时点']))}.values())
def freq(a,k):return rate(n(a,k),len(a))
def vv(a,k):return [float(x[k]) for x in a if x[k]!='']
def med(a,k):return round(np.median(vv(a,k)),1) if vv(a,k) else ''
def smd(a,b):
 sd=((np.var(a)+np.var(b))/2)**.5
 return round((np.mean(b)-np.mean(a))/sd,3) if sd else ''
def groups(a,h):
 return [uniq([x for x in a if x['原']=='1']),uniq([x for x in a if x['原人']=='0'])] if h=='首次' else [[x for x in a if x['时点']==h and x['原']==k] for k in '10']
def desc(d,h,label,a):
 return dict(库=d,时点=h,分组=label,N=len(a),直接记录=n(a,'直接'),追记=n(a,'迟记'),年龄=med(a,'年龄'),GCS人数=len(vv(a,'GCS')),GCS=med(a,'GCS'),GCS低率=rate(sum(v<=8 for v in vv(a,'GCS')),len(vv(a,'GCS'))),运动人数=len(vv(a,'运动')),运动=med(a,'运动'),运动低率=rate(sum(v<=4 for v in vv(a,'运动')),len(vv(a,'运动'))),MAP=med(a,'MAP'),低压率=rate(sum(vv(a,'低压')),len(vv(a,'低压'))),总呼吸率记录占比=freq(a,'RR来源') if d=='M' else '',复测率=freq(a,'复测'),早退率=freq(a,'早退'),信号率=freq(a,'信号'),严格率=freq(a,'严格'),肾信号率=freq(a,'AKI'),升压率=freq(a,'升压'),死亡率=freq(a,'死亡'),单项完整=freq(a,'单项'))
sev=[];bal=[];comp=[];adj=[];add=[]
for d in 'ME':
 a=[x for x in data if x['库']==d]
 for h in ('首次','6','12','24','48'):
  old,new=groups(a,h)
  sev.extend([desc(d,h,'原',old),desc(d,h,'新增',new)])
  for k in ('年龄','GCS','运动','MAP','低压','复测','早退','单项','信号','严格'):
   u=vv(old,k);v=vv(new,k)
   bal.append(dict(库=d,时点=h,指标=k,原有效=len(u),新增有效=len(v),原均值=round(np.mean(u),3),新增均值=round(np.mean(v),3),标准化差=smd(u,v)))
  if h=='首次':
   for key in ['复测','早退','信号','严格','AKI','升压','死亡']:
    buckets=defaultdict(lambda:[[],[]])
    for j,sub in enumerate([old,new]):
     for x in sub:buckets[x['站点'],x['时点']][j].append(int(x[key]))
    den=0;delta=0
    for aa,bb in buckets.values():
     if aa and bb:
      den+=len(bb);delta+=len(bb)*(np.mean(bb)-np.mean(aa))
    adj.append(dict(库=d,指标=key,原始差=round(freq(new,key)-freq(old,key),2),重叠新增人数=den,新增总数=len(new),同院同时点差=round(100*delta/den,2)))
 for h in ('6','12','24','48','去重'):
  for label,fn in [('全部',lambda x:True),('原时点',lambda x:x['原']=='1'),('新增患者',lambda x:x['原人']=='0'),('原人新增时点',lambda x:x['原人']=='1' and x['原']=='0')]:
   s=[x for x in a if (h=='去重' or h==x['时点']) and fn(x)]
   if not s:continue
   for k in ['升压','严升压']:
    ps=defaultdict(set)
    for x in s:
     ps[x['id']].update(l for j,l in [('AKI','肾'),(k,'压'),('死亡','死')] if int(x[j]))
    z=Counter(''.join(sorted(v)) for v in ps.values())
    e=sum(bool(v) for v in ps.values())
    assert e==len(set(x['id'] for x in s if int(x['信号' if k=='升压' else '严格'])))
    comp.append(dict(库=d,时点=h,分层=label,定义=k,N=len(ps),复合=e,肾=sum('肾' in v for v in ps.values()),压=sum('压' in v for v in ps.values()),死=sum('死' in v for v in ps.values()),仅肾=z['肾'],仅压=z['压'],仅死=z['死'],肾压=z['压肾'],肾死=z['死肾'],压死=z['压死'],三项=z['压死肾'],多项=sum(len(v)>1 for v in ps.values())))
 for tag,subset in [('原患者全部', [x for x in a if int(x['原人'])]),('纯新增',[x for x in a if not int(x['原人'])])]:
  add.append(dict(库=d,类别=tag,N=len(uniq(subset)),信号=len({x['id'] for x in subset if int(x['信号'])}),严格=len({x['id'] for x in subset if int(x['严格'])}),直接=len({x['id'] for x in subset if int(x['直接'])})))
for f,z in [('病情',sev),('平衡',bal),('组成',comp),('标准化',adj),('人群',add)]:save(G/(f+'.csv'),z)
