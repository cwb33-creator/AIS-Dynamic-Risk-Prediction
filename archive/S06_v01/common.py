from lock import *
import numpy as np
check()
def save(f,a):
 with open(f,'w',encoding='utf-8-sig',newline='') as s:
  w=csv.DictWriter(s,fieldnames=list(a[0]));w.writeheader();w.writerows(a)
def predictors(d):
 a=np.loadtxt(P/(d+'.txt'))
 return a,np.column_stack([np.ones(len(a)),(a[:,4:9]-[80,20,97,20,0])/[20,5,3,15,1]])
M,X=predictors('M');E,Z=predictors('E')
def rep(i):
 a=np.fromfile(P/'boot'/f'{i}.bin');return a[:-126].reshape(-1,4),a[-126:].reshape(6,3,7)
O,B=rep(0)
def sig(z):return 1/(1+np.exp(-np.clip(z,-500,500)))
V=Z@B[0,:,1:].T
names=['普通四参数','岭四参数','岭五参数']
def src(d):return [x for x in rows(L/'private/候选分析队列.csv') if x['库']==d and int(x['基础'])]
