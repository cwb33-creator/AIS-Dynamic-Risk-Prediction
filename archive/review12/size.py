from base import *
import numpy as np
D=U.parent
X=list(read(D/'review11/private/标签核对.csv'))
key=lambda x:(x['库'],x['id'],x['时点'])
Z={key(x):x for x in read(P/'证据.csv')}
assert {key(x) for x in X if x['药待核']=='1'}==set(Z) and len(Z)==111
def pos(x):
 try:return 0<float(x['v'])<math.inf and 'volume' not in x['k']
 except:return False
prev={(d,r['id']) for d in 'ME' for r in read(P/(d+'prior.csv')) if pos(r) and float(r['t'])<=0}
for d in 'ME':
 w={x['id']:x.get('subject_id') or x.get('uniquepid') for x in read(A/(d+'w.csv'))}
 assert len({w[x['id']] for x in X if x['库']==d})==len({x['id'] for x in X if x['库']==d})
for x in X:
 k=key(x);c=Z[k]['分类'] if k in Z else '其余';pre=k[:2] in prev
 assert not x['正式裁定']
 if c=='既往未决':assert pre
 yes=c=='新启动候选' or c=='其余' and x['补充']=='1'
 unk=c not in ('新启动候选','短时未达标','其余')
 renal=not yes and x['肾待核']=='1'
 no=x['未测']=='1'
 exit=x['早退']=='1'
 label='既往支持暂排' if pre else '候选事件' if yes else '升压未决' if unk else '肾疑点' if renal else '出科未测' if no and exit else '满窗未测' if no else '竞争出科' if exit else '已测无信号'
 x.update(分类=c,状态=label,暂排=int(pre),候选=int(yes and not pre),可观察=int(not pre and not unk and not renal),复测限制=int(not pre and not unk and not renal and (yes or not no)),末段限制=int(not pre and not unk and not renal and (yes or not no and (exit or x['末段']=='1'))))
 x['强旁证']=int(x['可观察'] and (c!='新启动候选' or int(Z[k]['启动']) or int(Z[k]['治疗'])))
save(P/'候选状态.csv',X)
res=[];size=[];sim=[]
def calc(z,info,k):
 n=len({x['id'] for x in z})
 mat=defaultdict(lambda:[0,0])
 for x in z:mat[x['id']][0]+=1;mat[x['id']][1]+=x['候选']
 m,e=np.array(list(mat.values())).T
 r=dict(**info,人数=n,信号人数=int(sum(e>0)),行=int(m.sum()),信号行=int(e.sum()))
 size.append(r)
 if info['库']=='E':return
 pat,freq=np.unique(np.stack([m,e],1),axis=0,return_counts=True)
 B=np.random.default_rng(81217).multinomial(n,freq/n,size=4000)
 m,e=pat.T;N=B@m;p=(B@e)/N
 assert np.all((p>0)&(p<1))
 mx=1-np.exp(2*(p*np.log(p)+(1-p)*np.log(1-p)))
 for rho in [.25,.5,1]:
  eff=N*N/(N+rho*(B@(m*m)-N))
  for r2 in [.05,.1,.15]:
   req=np.ceil(np.maximum.reduce([k/((s-1)*np.log(1-r2*mx/s)) for s in [.9,r2/(r2+.05)]]+[1.96**2*p*(1-p)/.05**2]))
   sim.append(dict(**r,相关=rho,R2=r2,折算=round(np.median(eff)),需求=round(np.median(req)),达标率=round(np.mean(eff>=req)*100,2),情景人数90=math.ceil(n*np.quantile(req/eff,.9))))
for d in 'ME':
 for h in ['6','12','24','48','合并']:
  z=[x for x in X if x['库']==d and h in ('合并',x['时点'])]
  a=Counter(x['分类'] for x in z);b=Counter(x['状态'] for x in z)
  n=lambda k:sum(int(x[k]) for x in z)
  row=dict(库=d,时点=h,待核=n('药待核'),新启=a['新启动候选'],延续=a['延续'],重启=a['重启线索'],过短=a['短时未达标'],既往=a['既往未决'],未决=b['升压未决'],原行=len(z),暂排=n('暂排'),原信号=n('补充'),信号=n('候选'),可观察=n('可观察'),肾疑点=b['肾疑点'],出科未测=b['出科未测'],满窗未测=b['满窗未测'],竞争出科=b['竞争出科'],复测限制=n('复测限制'))
  assert row['待核']==sum(list(row.values())[3:9])
  assert n('可观察')==n('复测限制')+b['出科未测']+b['满窗未测']
  res.append(row);print(*row.values())
  for mode in ['可观察','复测限制','末段限制','强旁证']:
   for name,col,k in [('基础','基础',4),('趋势','单项',5),('配对基础','单项',4)]:
    calc([x for x in z if x[mode] and int(x[col])],dict(库=d,时点=h,口径=mode,模型=name,参数=k),k)
save(G/'复核分流.csv',res);save(G/'可用样本.csv',size);save(G/'重抽情景.csv',sim)
