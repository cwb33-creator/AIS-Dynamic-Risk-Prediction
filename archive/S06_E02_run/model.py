from freeze import *
guard()
Z=list(read(L/'private/研究快照.csv'))
def sig(z):return 1/(1+np.exp(-np.clip(z,-500,500)))
class Data:
 def __init__(self,d):
  self.rows=a=[x for x in Z if x['库']==d]
  def num(k):return np.array([float(x[k] or 0) for x in a])
  self.id=np.unique([x['id'] for x in a],return_inverse=True)[1]
  self.n=max(self.id)+1
  self.x=np.column_stack([num('hr'),num('rr'),num('spo'),num('时点'),np.log2(num('cr')),num('MAP2')/10])
  self.f=num('折');self.y=num('候选');self.ok=num('配对')==1;self.pred=num('pred')
  self.z=[self.x[:,:4],self.x[:,:5],self.x[:,[0,1,2,3,5]],self.x[:,:4]]
M=Data('M');E=Data('E')
names=['M0','M1','M2','M0c']
def fit(x,y,w):
 m=w@x/w.sum();s=np.sqrt(w@((x-m)**2)/w.sum());a=np.column_stack([np.ones(len(x)),(x-m)/s])
 p=w@y/w.sum()
 if not 0<p<1:raise ArithmeticError()
 b=np.zeros(a.shape[1]);b[0]=np.log(p/(1-p))
 for j in range(70):
  p=sig(a@b);delta=np.linalg.solve(a.T@((w*p*(1-p))[:,None]*a),a.T@(w*(y-p)))
  b+=delta/max(1,max(abs(delta)))
  if max(abs(delta))<1e-8:break
 else:raise ArithmeticError()
 b[1:]/=s;b[0]-=m@b[1:]
 return b
def train(w,full=False):
 result=np.zeros((len(M.y),4));co=[]
 for f in ([0,1,2,3,4,5] if full else range(1,6)):
  te=M.f==f
  for k,x in enumerate(M.z):
   tr=(~te)&(w>0)
   if k:tr&=M.ok
   b=fit(x[tr],M.y[tr],w[tr]);co.append(b)
   result[te,k]=b[0]+x[te]@b[1:]
 if full:return result,np.column_stack([b[0]+E.z[j]@b[1:] for j,b in enumerate(co[:4])]),co
 return result[M.ok]
def main():
 m,e,coef=train(np.ones(len(M.y)),True)
 out=[];cs=[]
 for j,b in enumerate(coef):
  cs.append(dict(留出折=j//4,模型=names[j%4],截距=b[0],心率=b[1],呼吸频率=b[2],SpO2=b[3],小时=b[4],log2肌酐=b[5] if j%4==1 else '',MAP每10=b[5] if j%4==2 else ''))
 for x,p in [(M,m),(E,e)]:
  assert abs(sig(p[:,0])-x.pred).max()<1e-9
  p[:,0]=np.log(x.pred/(1-x.pred))
  for r,u in zip(np.array(x.rows)[x.ok],sig(p[x.ok])):
   out.append(dict(库=r['库'],id=r['id'],时点=r['时点'],折=r['折'],事件=r['候选'],**dict(zip(names,u))))
 save(P/'预测.csv',out);save(G/'系数.csv',cs);np.savez(P/'logits.npz',M=m[M.ok],E=e[E.ok])
 print('M0 verified',len(out))
def boot(i):
 w=np.bincount(np.random.default_rng(829000+i).integers(M.n,size=M.n),minlength=M.n)[M.id].astype(float)
 try:np.save(P/'boot'/str(i),np.column_stack([w[M.ok],train(w)]))
 except (ArithmeticError,np.linalg.LinAlgError):print('failed',i)
if __name__=='__main__':
 from multiprocessing import Pool
 main();(P/'boot').mkdir(exist_ok=True)
 with Pool(8) as pool:pool.map(boot,range(1,2001),chunksize=8)
 print('complete')
