import numpy as np
def route(base,expanded,available):
 assert base.shape==expanded.shape==available.shape and available.dtype==bool
 p=np.where(available,expanded,base)
 assert np.isfinite(p).all() and ((p>0)&(p<1)).all()
 assert np.array_equal(p[~available],base[~available])
 return p
if __name__=='__main__':
 import csv,os
 from pathlib import Path
 os.chdir(Path(__file__).resolve().parent)
 X=list(csv.DictReader(open('private/E03.csv',encoding='utf-8-sig')))
 for n in (0,5):
  for v in (True,False):
   mask=np.full(n,v)
   assert (route(np.full(n,.1),np.full(n,.2),mask)==(.2 if v else .1)).all()
 for d in 'ME':
  a=[x for x in X if x['库']==d]
  mask=np.array([bool(x['总分12']) for x in a])
  old=np.array([float(x['pred']) for x in a])
  mock=np.where(mask,.777,np.nan)
  p=route(old,mock,mask)
  assert (p[mask]==.777).all()
  print(d,len(p),sum(~mask))
  for f in range(1,6) if d=='M' else []:
   for isval in (True,False):
    z=[x for x in a if x['总分12'] and (x['折']==str(f))==isval]
    assert set(x['候选'] for x in z)=={'0','1'}
 print('PASS')
