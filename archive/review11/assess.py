from base import *
import numpy as np
D=U.parent
data=list(read(D/'review10/private/合并.csv'))
q={(x['库'],x['id'],x['小时']):x for x in read(D/'review07/private/复核.csv')}
raw={(d,x['id'],x['时点']):x for d in 'ME' for x in read(A/(d+'风险集.csv'))}
for a in data:
 k=a['库'],a['id'],a['时点'];r=q[k];b=raw[k]
 def f(s):return int(a[s])
 pos=f('补充');ak=f('AKI') or f('死亡')
 drug=len({f('升压'),f('严升压'),f('持续')})>1
 weak=any(int(x) for x in (r['P未决'],r['P再启'],a['弱线索']))
 rr=f('肾疑点') or int(b['窗内另起基线'])
 assert pos==max(ak,f('持续'))
 unk=not ak and (drug or weak)
 a.update(差异=int(drug),药待核=int(unk),肾待核=int(rr),未测=int(not f('复测')),药敏感=int(drug and not ak),不受药影响=int(ak or min(f('严升压'),f('持续'))))
 state=('肾或死亡' if ak else '药三口径一致' if pos and not unk else '药待核有信号' if pos else '药待核无信号' if unk else '肾证据疑点' if rr else ('活出已测' if f('复测') else '活出未测') if f('早退') else '留满未测' if not f('复测') else '留满仅早测' if not f('末段') else '留满末段测')
 a['分流']=state
 a['仅无测']=int(not pos and not f('复测'))
 a['主不明']=int(state in ('药待核有信号','药待核无信号','肾证据疑点','活出未测','留满未测'))
 a['严不明']=int(a['主不明'] or state=='留满仅早测')
assert len(data)==len({(x['库'],x['id'],x['时点']) for x in data})==sum(int(r['人数']) for r in read(D/'review10/汇总/三口径.csv') if r['时点']!='去重')
save(P/'标签核对.csv',data)
def n(z,k):return sum(int(a[k]) for a in z)
def pct(z,k):return round(n(z,k)*100/len(z),3)
states=[];impact=[];sens=[];time=[];diagn=[]
for d in 'ME':
 a=[x for x in data if x['库']==d]
 for h in ['6','12','24','48','合并']:
  z=[x for x in a if h in (x['时点'],'合并')];c=Counter(x['分流'] for x in z)
  key=dict(库=d,时点=h,总行=len(z))
  states.append(dict(**key,**{k:c[k] for k in '肾或死亡 药三口径一致 药待核有信号 药待核无信号 肾证据疑点 活出已测 活出未测 留满未测 留满仅早测 留满末段测'.split()}))
  assert sum(list(states[-1].values())[3:])==len(z)
  impact.append(dict(**key,**{k:n(z,k) for k in '早退 未测 仅无测 差异 药敏感 药待核 信号 补充 严格 主不明 严不明'.split()},活出未测合计=sum(int(x['早退']) and int(x['未测']) for x in z),留满未测合计=sum(not int(x['早退']) and not int(x['死亡']) and int(x['未测']) for x in z),死亡未测=sum(int(x['死亡']) and int(x['未测']) for x in z)))
  for tag,cond in [('全部',lambda r:True),('仅基础完整',lambda r:int(r['基础'])),('排提前活出',lambda r:not int(r['早退'])),('仅复测',lambda r:int(r['复测'])),('暂挂药待核',lambda r:not int(r['药待核'])),('暂挂主要不明',lambda r:not r['主不明']),('暂挂含末段不足',lambda r:not r['严不明'])]:
   zz=[x for x in z if cond(x)]
   sens.append(dict(**key,情景=tag,保留=len(zz),信号=n(zz,'补充'),移除信号=n(z,'补充')-n(zz,'补充'),比例=pct(zz,'补充')))
  for extra in [0,.01,.03,.05]:
   late=sum(int(x['仅无测']) and not int(x['早退']) for x in z)
   time.append(dict(**key,假设漏检百分比=100*extra,仅留满未测补入=round(100*(n(z,'补充')+extra*late)/len(z),3),全部未测补入=round(100*(n(z,'补充')+extra*n(z,'仅无测'))/len(z),3)))
 for name,fn,y in [('基础补充',lambda r:int(r['基础']),'补充'),('基础常规',lambda r:int(r['基础']),'信号'),('基础严格',lambda r:int(r['基础']),'严格'),('全组补充',lambda r:True,'补充'),('趋势齐',lambda r:int(r['单项']),'补充'),('基础排药待核',lambda r:int(r['基础']) and not r['药待核'],'补充'),('基础仅复测',lambda r:int(r['基础']) and int(r['复测']),'补充'),('原时点',lambda r:int(r['原']) and int(r['基础']),'补充'),('医院重抽',lambda r:int(r['基础']),'补充')]:
  if name=='医院重抽' and d=='M':continue
  z=[x for x in a if fn(x)];ids={i:j for j,i in enumerate(sorted({x['id'] for x in z}))};mat=np.zeros((len(ids),8))
  for x in z:
   j=['6','12','24','48'].index(x['时点']);i=ids[x['id']];mat[i,j]=1;mat[i,j+4]=int(x[y])
  if name=='医院重抽':
   sites={k:j for j,k in enumerate(sorted(set(x['站点'] for x in z)))}
   sitescores=np.zeros((len(sites),8))
   for x in z:
    j=['6','12','24','48'].index(x['时点']);i=sites[x['站点']];sitescores[i,j]+=1;sitescores[i,j+4]+=int(x[y])
   mat=sitescores
  pats,cnt=np.unique(mat,axis=0,return_counts=True);N=len(mat)
  r=np.vstack([mat.sum(0),np.random.default_rng(1117).multinomial(N,cnt/N,size=5000)@pats])
  p=r[:,4:]/r[:,:4]
  for scale,w in [('小时',[6,12,24,48]),('倍增',[0,1,2,3])]:
   for j in (1,2):
    t=(w[j]-w[0])/(w[3]-w[0]);logits=np.log((r[:,4:]+.5)/(r[:,:4]-r[:,4:]+.5))
    logits=np.log(np.clip(p,1e-9,1-1e-9)/np.clip(1-p,1e-9,1-1e-9))
    expect=1/(1+np.exp(-((1-t)*logits[:,0]+t*logits[:,3])))
    delta=100*(p[:,j]-expect)
    lo,hi=np.quantile(delta[1:],[.025,.975])
    diagn.append(dict(库=d,范围=name,时间尺度=scale,**{'率'+str(h):round(p[0,k]*100,3) for k,h in enumerate([6,12,24,48])},中间点=[6,12,24,48][j],参考百分比=round(expect[0]*100,3),偏差百分点=round(delta[0],3),下界=round(lo,3),上界=round(hi,3)))
for file,arr in [('互斥分流',states),('标签影响',impact),('删除敏感性',sens),('漏检情景',time),('时间偏差',diagn)]:save(G/(file+'.csv'),arr)
