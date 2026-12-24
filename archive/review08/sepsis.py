from pairs import *
from math import inf
def num(x):return float(x) if x else 0
def scores(d,keys):
 Z=defaultdict(lambda:defaultdict(list))
 if d=='M':
  for r in read(P/'Mraw.csv'):
   if r['id'] not in keys:continue
   z=Z[r['id']];t=float(r['t'])
   for k in ['p','l','g','k','bp','u','ep','ne','dop','dob']:
    if r[k]:z[k].append((t,float(r[k])))
   if r['pf']:z['pf'].append((t,(float(r['pf']),int(r['vent']))))
 else:
  for f in ['lab','gcs','map','urine']:
   for r in read(P/('E'+f+'.csv')):
    if r['id'] not in keys:continue
    z=Z[r['id']]
    t=float(r['h'])*60 if f=='map' else float(r['t'])
    if f=='gcs':
     if not r['v'].isdigit() or not 3<=float(r['v'])<=15:continue
     k='g'
    elif f=='map':k='bp'
    elif f=='urine':k='u'
    else:k={'platelets x 1000':'p','total bilirubin':'l','creatinine':'k','pao2':'pa','fio2':'fi'}[r['k']]
    if r['v']:z[k].append((t,float(r['v'])))
  for r in read(A/'Evp.csv'):
   if r['id'] not in keys or not re.fullmatch('[0-9.]+',r['v']) or float(r['v'])<=0:continue
   k=r['k'];v=float(r['v'])
   if not 'mcg/kg/min' in k:Z[r['id']]['unknown'].append((float(r['t']),1));continue
   for drug,name in [('norepinephrine','ne'),('epinephrine','ep'),('dopamine','dop')]:
    if k.startswith(drug):Z[r['id']][name].append((float(r['t']),v))
  for r in read(P/'Ecare.csv'):
   if r['id'] in keys and r['k'] in ('oral ett','nasal ett','tracheostomy'):Z[r['id']]['vent'].append((float(r['t']),1))
  for z in Z.values():
   for t,p in z['pa']:
    fi=min([(t-s,f) for s,f in z['fi'] if 0<=t-s<=60 and 21<=f<=100],default=None)
    if fi and p>0:z['pf'].append((t,(p*100/fi[1],any(0<=t-s<=360 for s,_ in z['vent']))))
 return Z
def score(z,t,M):
 def win(k):return [v for u,v in z[k] if max(0,t-1440)<u<=t or u==0 and t<1440]
 p,l,g,k,bp,u=[win(j) for j in ['p','l','g','k','bp','u']]
 ep=max(win('ep')+win('ne')+[0]);dop=max(win('dop')+[0]);dob=max(win('dob')+[0])
 c=4 if ep>.1 or dop>15 else 3 if ep>0 or dop>5 else 2 if dop>0 or dob>0 else int(min(bp)<70) if bp else None
 if not M and win('unknown'):c=None
 r=max((4 if v and pf<100 else 3 if v and pf<200 else 2 if pf<300 else int(pf<400) for pf,v in win('pf')),default=None)
 renal=sum(max(k)>=a for a in [1.2,2,3.5,5]) if k else None
 if M and t>=1440 and any(0<=t-s<60 for s,_ in z["u"]):
  low=max((s,v) for s,v in z["u"] if 0<=t-s<60)[1]
  if low<500:renal=max(renal or 0,4 if low<200 else 3)
 if not M and u and t>=1440 and len({int(s//60) for s,v in z['u'] if t-1440<s<=t})>=18 and sum(u)<500:renal=max(renal or 0,4 if sum(u)<200 else 3)
 a=[r,sum(min(p)<a for a in [150,100,50,20]) if p else None,sum(max(l)>=a for a in [1.2,2,6,12]) if l else None,c,sum(min(g)<a for a in [15,13,10,6]) if g else None,renal]
 return sum(v or 0 for v in a),sum(v!=None for v in a)
def get(d):
 ab,cu,pr=pair(d);proxy={}
 if d=='E':
  tc=defaultdict(set)
  for r in read(P/'Etreat.csv'):
   if '|cultures|' in r['k']:tc[r['id']].add(float(r['t']))
  for i in tc.keys()&ab.keys():
   v=sorted((min(t,s),max(t,s)) for t in ab[i] for s in tc[i]|cu[i] if -1440<=t-s<=4320)
   if v:proxy[i]=v
 Z=scores(d,set(pr)|set(proxy))
 W={x['id']:x for x in read(A/(d+'w.csv'))}
 result={}
 for i,w in W.items():
  end=min(float(w['ue']),float(w['he']),float(w.get('dt') or inf),4320)
  out=dict(ab=sorted(ab[i]),cu=sorted(cu[i]))
  for name,pairs in [('main',pr),('proxy',{**pr,**proxy})]:
   t,s=min(((t,s) for t,s in pairs.get(i,[]) if s<=end),key=lambda x:(x[1],x[0]),default=(inf,inf))
   o={'anchor':t,'paired':s,'base':False,'full':inf,'strict':inf,'loose':inf,'back':inf}
   if 0<t<inf:
    v=[(u,*score(Z[i],u,d=='M')) for u in range(60,int(min(end,t+1440))+1,60) if t-2880<=u]
    for key,minimum in [('strict',6),('loose',3)]:
     pre=[n for u,n,c in v if u<t and c>=minimum];post=[(u,n) for u,n,c in v if u>=t and c>=minimum]
     if pre and post:
      o['full' if minimum==6 else 'base']=post[0][0]
      u=next((u for u,n in post if n-min(pre)>=2),inf)
      o[key]=max(u,s)
      if key=='loose':o['back']=u
   out[name]=o
  result[i]=out
 return result
if __name__=='__main__':
 import pickle
 for d in 'ME':
  x=get(d)
  with open(P/(d+'.pkl'),'wb') as f:pickle.dump(x,f)
  print(d,[(k,sum(a['main'][k]<inf for a in x.values())) for k in ['strict','loose']])
