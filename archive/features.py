from core import *
from collections import defaultdict,Counter
import math,pickle
def read(d,f):
 with open(P/(d+f+'.csv'),encoding='utf8') as stream:
  yield from csv.DictReader(stream)
H=[360,720,1440,2880]
def num(s):
 try:return float(s)
 except:return math.inf
def feat(d):
 z=defaultdict(dict); early={};bleed={}
 def put(i,t,st,k,v):
  if not 0<v<=dict(hr=300,rr=80,spo=100,im=300,nm=300,sb=350,db=300,temp=45,g=15)[k] or k=='temp' and v<25 or k=='g' and v<3:return
  for h in H:
   if h-360<=t<=h and st<=h:
    a=z[i,h].setdefault(k,[t,t,0]);a[0]=min(t,a[0]);a[1]=max(t,a[1]);a[2]|=1<<min(5,int((t-h+360)//60))
 if d=='M':
  gc=defaultdict(dict)
  K=dict(zip('220045 220210 224690 220277 220052 220181 225312 220050 220051 220179 220180 223761 223762'.split(),'hr rr rr spo im nm im sb db sb db temp temp'.split()))
  for r in read(d,'v'):
   i=r['id'];t=num(r['t']);st=num(r['st']);k=r['k'];v=num(r['v'])
   if k=='229649':
    a=early if r['txt'].startswith('ischemic') else bleed
    if r['txt']:a[i]=min(a.get(i,math.inf),max(t,st))
   elif k in K:put(i,t,st,K[k],(v-32)/1.8 if k=='223761' else v)
   elif 1<=v<=6:gc[i,t][k]=(st,v)
  for (i,t),a in gc.items():
   if len(a)==3:put(i,t,max(x[0] for x in a.values()),'g',sum(x[1] for x in a.values()))
 else:
  for f in ['v','n','g']:
   for r in read(d,f):
    i=r.pop('id');t=num(r.pop('t'))
    if f=='g':put(i,t,num(r['st']),'g',num(r['v']))
    else:
     for k,v in r.items():
      if v:put(i,t,t,k,num(v))
 with open(P/(d+'.pkl'),'wb') as f:pickle.dump((dict(z),early,bleed),f)
 print(d,len(z),len(early))
if __name__=='__main__':
 for d in 'ME':feat(d)
