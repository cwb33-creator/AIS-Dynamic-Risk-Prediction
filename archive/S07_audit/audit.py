from pathlib import Path
import csv,json,hashlib
import numpy as np
D=Path('..');S=D/'S06_v01';E=D/'S06_E02_run';G=Path('tables');G.mkdir(exist_ok=True)
def read(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(name,r):
 with (G/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=r[0].keys());w.writeheader();w.writerows(r)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for s,tab in [(S,'运行'),(E,'执行')]:
 for r in read(s/f'汇总/{tab}校验.csv'):assert sha(s/r['文件'])==r['SHA256']
 for k,v in json.loads((s/'锁定/SHA256.json').read_text()).items():assert sha(s/'锁定'/k)==v
key=lambda r:(r['库'],r['id'],r['时点'])
def idx(p):
 a=read(p);z={key(x):x for x in a};assert len(z)==len(a);return z
base=idx(S/'private/预测.csv');ext=idx(E/'private/预测.csv');snap=idx(E/'锁定/private/研究快照.csv')
assert len(base)==7107 and len(ext)==7056 and set(ext)=={i for i,r in snap.items() if r['配对']=='1'}
for k,x in ext.items():
 assert abs(float(x['M0'])-float(base[k]['普通四']))<1e-10 and x['事件']==base[k]['事件']==snap[k]['候选']
def curve(y,p):
 i=np.argsort(-p);n=np.cumsum(y[i]);keep=np.r_[np.diff(p[i])!=0,True];t=n[keep];m=np.arange(1,len(y)+1)[keep]
 return np.r_[0,(m-t)/(len(y)-y.sum())],np.r_[0,t/y.sum()]
def auc(y,p):return np.trapezoid(*curve(y,p)[::-1])
def arr(rows,col):return np.array([float(x[col]) for x in rows])
def summ(d,tag,a,pp,ix):
 y=arr(a,'事件')[ix];p=pp[ix]
 return dict(库=d,情景=tag,时点=len(y),患者=len(set(np.array([r['id'] for r in a])[ix])),阳性=int(sum(y)),M0_AUC=auc(y,p[:,0]),M1_AUC=auc(y,p[:,1]),AUC差=auc(y,p[:,1])-auc(y,p[:,0]),Brier差=np.mean((p[:,1]-y)**2-(p[:,0]-y)**2),M1平均预测=p[:,1].mean(),实际=y.mean())
res=[];infl=[];data={};summary=[];pa=[]
tr=[float(snap[k]['cr']) for k in ext if k[0]=='M']
lo,hi=np.quantile(tr,[.01,.99])
for d,g in [('M','内部'),('E','外部')]:
 a=[x for k,x in ext.items() if k[0]==d];q=[snap[key(r)] for r in a]
 pp=np.column_stack([arr(a,k) for k in ['M0','M1']]);cr=arr(q,'cr');y=arr(a,'事件');top=cr>hi
 for label,ix in [('全部',cr>0),('剔除开发集上1%以外',~top),('保留开发集P1至P99',(cr>=lo)&(cr<=hi)),('肌酐低于1.5',cr<1.5),('肌酐低于2',cr<2),('肌酐至少1.5',cr>=1.5),('每人首个可用时点',np.array([int(r['时点'])==min(int(t['时点']) for t in a if t['id']==r['id']) for r in a]))]:
  res.append(summ(d,label,a,pp,ix))
 for unit in (['id','站点'] if d=='E' else ['id']):
  ix=np.unique([x[unit] for x in q],return_inverse=True)[1];delta=(pp[:,1]-y)**2-(pp[:,0]-y)**2
  diff=(delta.sum()-np.bincount(ix,weights=delta))/(len(y)-np.bincount(ix))
  # exact pair contribution by cluster, add back within-cluster pairs
  def leave(p):
   pos=y==1;gap=p[pos,None]-p[~pos];c=(gap>0)+0.5*(gap==0);ii=ix[pos];jj=ix[~pos];n=ix.max()+1
   u=np.bincount(ii,weights=c.sum(1),minlength=n);v=np.bincount(jj,weights=c.sum(0),minlength=n);w=np.bincount(ii,weights=(c*(ii[:,None]==jj)).sum(1),minlength=n)
   return (c.sum()-u-v+w)/((len(ii)-np.bincount(ii,minlength=n))*(len(jj)-np.bincount(jj,minlength=n)))
  au=leave(pp[:,1])-leave(pp[:,0])
  infl.append(dict(库=d,单位='患者' if unit=='id' else '医院',组数=len(diff),Brier最低=min(diff),Brier最高=max(diff),AUC最低=min(au),AUC最高=max(au)))
 for subset,src,cols in [('Full',base,['普通四']),('Trend',base,['岭四','岭五']),('E02',ext,['M0','M1','M2','M0c'])]:
  z=[x for k,x in src.items() if k[0]==d and x[cols[0]]!='']
  for col in cols:
   p=arr(z,col);t=arr(z,'事件')
   model={'普通四':'M0','岭四':'R4','岭五':'R5'}.get(col,col)
   data[d,subset,model]=(t,p)
   if subset=='E02':tab=[r for r in read(E/'汇总/验证.csv') if r['方法']==g and r['模型']==col and r['范围']=='联合']
   else:tab=[r for r in read(S/f'汇总/{g}.csv') if r['模型']==dict(普通四='普通四参数',岭四='岭四参数',岭五='岭五参数')[col] and r['时点']=='联合']
   u={x['指标']:x for x in tab}
   assert abs(float(u['AUROC']['估计'])-auc(t,p))<1e-9 and abs(float(u['Brier']['估计'])-np.mean((p-t)**2))<1e-10
   summary.append(dict(库=d,人群=subset,模型=model,患者=len(set(x['id'] for x in z)),事件患者=len(set(x['id'] for x in z if int(x['事件']))),时点=len(z),事件时点=int(sum(t)),**{k+'_'+j:v[j] for k,v in u.items() for j in ['估计','下限','上限']}))
 for j,m in [('Trend','岭五减四'),('E02','M1−M0'),('E02','M2−M0')]:
  if j=='Trend':z=[r for r in read(S/f'汇总/{g}.csv') if r['模型']==m and r['时点']=='联合']
  else:z=[r for r in read(E/'汇总/验证.csv') if r['方法']==g and r['模型']==m and r['范围']=='联合']
  for r in z:
   if r['指标'] in ['Brier','AUROC']:pa.append(dict(库=d,比较='R5 - R4' if j=='Trend' else m.replace('−',' - '),指标=r['指标'],**{x:float(r[x]) for x in ['估计','下限','上限']}))
save('模型表现',summary);save('配对增量',pa);save('逐组剔除',infl);save('极端值核查',res)
if __name__=='__main__':
 print('P1 P99',lo,hi)
 for x in res:print(x['库'],x['情景'],x['时点'],x['阳性'],round(x['AUC差'],4),round(x['Brier差'],6))
 print(infl)
