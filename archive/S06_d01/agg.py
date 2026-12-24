from base import *
import numpy as np
X=list(read(P/'复核.csv'));stats=[];exp=[];effects=[]
def rate(z,k):return round(100*np.mean([float(x[k]) for x in z]),3)
for d in 'ME':
 a=[r for r in X if r['库']==d]
 for x in a:
  x['G级']='缺' if not x['gcs'] else '低' if float(x['gcs'])<=8 else '其他'
  x['设备']='缺' if not x['device'] else '空气' if x['device']=='空气' else '有支持'
  x['顶格']=int(float(x['spo'])==100)
  x['人均首点']=0
  x['复合非肾']=int(x['首项'] in ('药','死'))
  x['肾首发']=int(x['首项']=='肾')
  x['风险段']=str(min(4,int(float(x['pred'])*50)))
  x['肌酐档']='缺' if not x['cr'] else '≥1.5' if float(x['cr'])>=1.5 else '<1.5'
  x['设备或FiO2']=x['fio2'] or x['device']
  x['血压档']='缺' if not x['map'] else '<65' if float(x['map'])<65 else '≥65'
  x['双项']=int(bool(x['gcs'] and x['cr'])) or ''
  x['三项']=int(bool(x['双项'] and x['map'])) or ''
 by=defaultdict(list)
 for x in a:by[x['id']].append(x)
 for l in by.values():min(l,key=lambda x:int(x['时点']))['人均首点']=1
 def group(tag,name,z):
  if not z:return
  r=dict(库=d,分层=tag,组=name,时点=len(z),人=len({x['id'] for x in z}),事件人=len({x['id'] for x in z if int(x['候选'])}),事件=sum(int(x['候选']) for x in z),肾=sum(x['首项']=='肾' for x in z),药=sum(x['首项']=='药' for x in z),死=sum(x['首项']=='死' for x in z),观察=rate(z,'候选'),预测=rate(z,'pred'),差=round(rate(z,'pred')-rate(z,'候选'),3),顶格=rate(z,'顶格'),未测=rate(z,'未测'),早出=rate(z,'早退'),有支持=round(100*sum(x['设备']=='有支持' for x in z)/len(z),2))
  stats.append(r)
  if tag in ['band','设备','未测','时点','全部','设备顶格','首点顶格','风险段']:print(d,tag,name,r['时点'],r['事件'],r['肾'],r['观察'],r['预测'],r['顶格'],r['有支持'])
 group('全部','全',a)
 for k in ['band','设备','时点','风险段','未测','早退','血压档','G级','肌酐档','首项','support','顶格']:
  for j in sorted({str(x[k]) for x in a}):group(k,j or '无',[x for x in a if str(x[k])==j])
 for k in ['设备','时点','人均首点','G级','未测']:
  for j in sorted({str(x[k]) for x in a}):
   for v in [0,1]:group(k+'顶格',j+'/'+str(v),[x for x in a if str(x[k])==j and x['顶格']==v])
 for k in ['gcs','im','nm','map','cr','device','fio2','设备或FiO2','双项','三项','完整上限']:
  z=[x for x in a if k=='完整上限' or x[k]]
  if not z:continue
  ids=defaultdict(lambda:[0,0])
  for x in z:ids[x['id']][0]+=1;ids[x['id']][1]+=int(x['候选'])
  n=len(ids);k0={'双项':6,'三项':7}.get(k,5)
  r=dict(库=d,变量=k,参数=k0,覆盖=round(100*len(z)/len(a),2),行=len(z),人=n,事件人=sum(y>0 for m,y in ids.values()),事件行=sum(int(x['候选']) for x in z),折算='',需求='',达标率='')
  if d=='M':
   pat,freq=np.unique(np.array(list(ids.values())),axis=0,return_counts=True)
   b=np.random.default_rng(81217).multinomial(n,freq/n,size=4000);m,e=pat.T;N=b@m;p=(b@e)/N
   eff=N*N/(N+.5*(b@(m*m)-N))
   with np.errstate(all='ignore'):
    mx=1-np.exp(2*(p*np.log(p)+(1-p)*np.log(1-p)))
    req=np.ceil(np.maximum.reduce([k0/((s-1)*np.log(1-.1*mx/s)) for s in [.9,.1/.15]]+[1.96**2*p*(1-p)/.05**2]))
   r.update(折算=round(np.median(eff)),需求=round(np.nanmedian(req)),达标率=round(100*np.mean(eff>=req),2))
  exp.append(r);print(*r.values())
save(G/'分层.csv',stats);save(G/'扩展.csv',exp)
