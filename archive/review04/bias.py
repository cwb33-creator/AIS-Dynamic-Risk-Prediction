from setup04 import *
import numpy as np
def pct(a,b):return round(100*a/b,2) if b else ''
def obtain():
 out=[];impact=[]
 for d in 'ME':
  w={x['id']:x for x in rows(A/(d+'w.csv'))}
  prev={(x['id'],x['时点']):x for x in rows(A/(d+'风险集.csv'))}
  for x in rows(Q/'联核.csv'):
   if x['库']!=d or x['复合风险']!='1' or x['本轮']!='1':continue
   i=x['id'];a=prev[i,x['小时']];h=int(x['小时']);u=w[i]
   end=min(float(u['ue']),float(u['he']))
   group='死亡' if int(a['死亡']) else '活出' if end<h*60+1440 else '留满'
   out.append(dict(库=d,id=i,小时=h,组=group,复测=int(x['复测']),信号=int(x['信号']),双基线=int(x['基线重复']),趋势=int(x['完整趋势']),仅肾=int(x['仅肾']),严=int(x['较严支持']),最近=int(x['最近值']),非肾=int(x['信号'])-int(x['仅肾']),GCS=int(a['g']),末段=int(a['末段复测']),可评=int(x['组别'] in ('有信号','早退已复测','满窗仅早复测','满窗末段复测')),疑点=int(x['肾疑点']),站点=u.get('site','M')))
  if d=='M':
   target=list(rows(F/'证据复查.csv'))
   for k,sub in [('先阴后护理',[x for x in target if x['分组']=='先阴后护理']),('其中急诊一致',[x for x in target if x['分组']=='先阴后护理' and int(x['急诊支持'])]),('转化并存',[x for x in target if x['分组']=='转化并存']),('其中转化同句仍疑',[x for x in target if x['类别']=='转化与梗死同句仍有疑点'])]:
    r=[prev[x['id'],'24'] for x in sub]
    impact.append(dict(范围=k,N=len(r),风险上界=sum(int(x['复合风险']) for x in r),信号上界=sum(int(x['复合信号']) for x in r)))
 save(T/'补入上界.csv',impact)
 return out
def bias(data):
 tab=[];ret=[]
 for d in 'ME':
  for h in [6,12,24,48,0]:
   a=[r for r in data if r['库']==d and (not h or r['小时']==h)]
   key=dict(库=d,小时=h or '合并行')
   s=lambda k,z:sum(x[k] for x in z)
   p=lambda k,z:pct(s(k,z),len(z))
   y=[r for r in a if r['组']=='活出'];z=[r for r in a if r['组']=='留满'];dd=[r for r in a if r['组']=='死亡']
   assert len(y)+len(z)+len(dd)==len(a)
   # Standardize within overlapping observed strata only
   strata=defaultdict(lambda:[[],[]])
   for r in y+z:strata[r['站点'],r['小时'],r['双基线'],r['趋势']][int(r['组']=='留满')].append(r['复测'])
   num=den=0
   for e,f in strata.values():
    if e and f:
     num+=(len(e)+len(f))*(np.mean(f)-np.mean(e));den+=len(e)+len(f)
   b=[x for x in a if x['复测']];c=[x for x in a if not x['复测']]
   tab.append(dict(**key,风险=len(a),提前活出=len(y),活出复测=s('复测',y),活出率=p('复测',y),留满=len(z),留满复测=s('复测',z),留满率=p('复测',z),复测差=round(p('复测',z)-p('复测',y),2),同层比较行=den,同层差=round(num*100/den,2),窗内死亡=len(dd),死亡复测=s('复测',dd),留满末段=s('末段',z)))
   ret.append(dict(**key,全行=len(a),复测=len(b),未复测=len(c),全信号=s('信号',a),复测信号=s('信号',b),漏非肾=s('非肾',c),全信号率=p('信号',a),复测信号率=p('信号',b),全非肾率=p('非肾',a),复测非肾率=p('非肾',b),全早退=pct(len(y),len(a)),复测早退=pct(s('复测',y),len(b)),全双基线=p('双基线',a),复测双基线=p('双基线',b),全趋势=p('趋势',a),复测趋势=p('趋势',b)))
 save(T/'复测与出科.csv',tab);save(T/'选择偏倚.csv',ret)
if __name__=='__main__':
 data=obtain();save(F/'联合设计.csv',data);bias(data)
