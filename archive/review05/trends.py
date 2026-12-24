from base05 import *
def build(d):
 risk={(x['id'],int(x['小时'])*60):x for x in rows(F/'联合设计.csv') if x['库']==d}
 by=defaultdict(list)
 for i,h in risk:by[i].append(h)
 Z=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
 mm={'220045':'hr','220210':'rr','224690':'rr','220277':'spo'}
 for r in rows(A/(d+'v.csv')):
  i=r['id']
  if i not in by:continue
  t=float(r['t']);s=float(r.get('st','inf') or 'inf') if d=='M' else t
  for h in by[i]:
   if h-360<=t<=h and s<=h:
    a=Z[i,h]
    for k,v in ([(mm.get(r['k']),r['v'])] if d=='M' else [(k,r[k]) for k in K]):
     if k and v and 0<float(v)<={'hr':300,'rr':80,'spo':100}[k]:a[k][t].append(float(v))
 out=[]
 for (i,h),x in risk.items():
  a=Z[i,h];sl=[];new=[]
  for k in K:
   time=sorted(a[k])
   new.append(med(a[k][time[-1]]) if time else None)
   bins=defaultdict(list)
   for t in time:bins[min(5,int((t-h+360)//60))].append(med(a[k][t]))
   b=sorted((j,med(v)) for j,v in bins.items())
   sl.append(med([(n-p)/(u-l) for l,p in b for u,n in b if u>l]) if len(b)>=3 and time[-1]-time[0]>=120 else None)
  ok=all(v is not None for v in new)
  out.append(dict(**x,基础=int(ok),单项=int(ok and sl[1]!=None),综合=int(None not in sl),**dict(zip(K,sl)),**dict(zip([k+'最新' for k in K],new))))
 return out
if __name__=='__main__':
 data=build('M')+build('E')
 # scale estimated without outcomes on M only
 scales={k:float(np.median([abs(a[k]) for a in data if a['库']=='M' and a['综合'] and a[k]!=0])) for k in K}
 assert min(scales.values())>0
 for a in data:a['动态幅度']=sum(abs(a[k])/scales[k] for k in K)/3 if a['综合'] else None
 save(L/'趋势核对.csv',data);save(O/'尺度.csv',[scales]);print(scales)
