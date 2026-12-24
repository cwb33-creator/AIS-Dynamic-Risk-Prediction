from imaging import *
import numpy as np
def run():
 rng=np.random.default_rng(20261216)
 arr=[];sing=[];pairs=[]
 for d in 'ME':
  data=[x for x in rows(Q/'联核.csv') if x['库']==d and x['复合风险']=='1']
  assert len(data)==len(set((x['id'],x['小时']) for x in data))
  z=[x for x in data if x['本轮']=='1']
  for h in [6,12,24,48]:
   t=[x for x in z if int(x['小时'])==h];p=sum(int(x['信号']) for x in t)/len(t)
   sing.append(dict(库=d,小时=h,人数=len(t),信号=sum(int(x['信号']) for x in t),三参数=need(p,3,.10) if d=='M' else '',六参数=need(p,6,.1) if d=='M' else ''))
   for j in [6,12,24,48]:
    if j<=h:continue
    a={x['id'] for x in t};b={x['id'] for x in z if int(x['小时'])==j}
    c={x['id'] for x in t if int(x['信号'])};e={x['id'] for x in z if int(x['小时'])==j and int(x['信号'])}
    pairs.append(dict(库=d,预测点1=h,预测点2=j,理论重叠小时=max(0,24+h-j),共同患者=len(a&b),双时点信号人数=len(c&e)))
  for name,sub,key in [('上轮',[x for x in data if int(x['上轮'])],'原信号'),('本轮',z,'信号'),('仅改入组',z,'原信号'),('首值',z,'首值'),('最近值',z,'最近值'),('双基线',[x for x in z if int(x['基线重复'])],'信号'),('较严支持',z,'较严支持'),('三项趋势',[x for x in z if int(x['完整趋势'])],'信号'),('有信号或已复测',[x for x in z if x['组别'] in ['有信号','早退已复测','满窗仅早复测','满窗末段复测']],'信号'),('有信号或满窗末段复测',[x for x in z if int(x['信号']) or (x['组别']=='满窗末段复测' and not int(x['弱支持']))],'信号')]:
   agg=defaultdict(lambda:[0,0])
   for x in sub:agg[x['id']][0]+=1;agg[x['id']][1]+=int(x[key])
   mat=np.array(list(agg.values()));n,e=mat.sum(axis=0);p=e/n;nsub=len(agg)
   pos=sum(mat[:,1]>0);dup=sum(mat[:,1]>1)
   bt=np.vstack([mat[rng.integers(0,nsub,(100,nsub))].sum(axis=1) for i in range(20)])
   lo,hi=np.quantile(bt[:,1]/bt[:,0],[.025,.975])
   a=dict(库=d,情景=name,记录=n,患者=nsub,信号行=e,有信号人数=pos,重复信号人数=dup,记录信号百分比=round(100*p,2),下界=round(lo*100,2),上界=round(hi*100,2))
   for rho in (.25,.5,.75,1):a['折算'+str(rho)]=math.floor(n/(1+rho*((mat[:,0]**2).sum()/n-1)))
   for k in (4,6,9):
    for r in (.05,.10,.15):a['需'+str(k)+'参数R'+str(r)]=need(p,k,r) if d=='M' else ''
   arr.append(a)
 save(G/'联合情景.csv',arr);save(G/'成对重叠.csv',pairs);save(G/'单时点.csv',sing)
if __name__=='__main__':run()
