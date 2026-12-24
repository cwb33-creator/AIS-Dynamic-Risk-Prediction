from imaging import *
from renal import renal
def run():
 with open(A/'M.pkl','rb') as f:_,ncp,_=pickle.load(f)
 negtime=defaultdict(list)
 for r in rows(P/'Mrad.csv'):
  s=float(r['st'] or 'inf');t=float(r['t'])
  if t<=s<=2880 and 'neg' in grade(r['text']):negtime[r['id']].append(s)
 raw={(a['id'],int(a['时点'])):a for a in rows(A/'M风险集.csv')}
 rec=[]
 for h in [6,12,24,48]:
  sub=[r for r in rows(Q/'影像分流.csv') if r['库']=='M' and int(r['小时'])==h and r['顺序']=='仅否定无阳性印象' and r['上轮']=='1' and r['出血'] in ('转化线索','无出血提示') and max(x for x in negtime[r['id']] if x<=h*60)<ncp.get(r['id'],math.inf)<=h*60]
  rec.append(dict(小时=h,仅早期阴性后结构支持=len(sub),可追加风险=sum(int(raw[x['id'],h]['复合风险']) for x in sub),可追加信号=sum(int(raw[x['id'],h]['复合信号']) for x in sub)))
 save(G/'早期阴性后护理支持.csv',rec)
 W={r['id']:r for r in rows(A/'Ew.csv')};vals=defaultdict(lambda:defaultdict(set))
 for r in rows(A/'Elab.csv'):
  if r['k']=='creatinine' and r['u']=='mg/dl' and 0<float(r['v'])<math.inf:vals[r['id']][float(r['t'])].add((float(r['v']),float(r['st'] or 'inf')))
 w=[]
 for h in [6,12,24,48]:
  orig=clean=hold=ab=basefail=afterfail=n=0
  for r in rows(Q/'联核.csv'):
   if r['库']!='E' or int(r['小时'])!=h or r['本轮']!='1' or r['复合风险']!='1':continue
   n+=1;i=r['id'];u=h*60;b=min(float(W[i]['ue']),float(W[i]['he']),u+1440)
   orig+=int(r['原信号']);hold+=int(r['信号'])
   if not any(t<=b and any(s<t for v,s in l) for t,l in vals[i].items()):
    clean+=int(r['信号']);continue
   ab+=1
   good=[(t,v) for t,l in vals[i].items() if len({m for m,s in l})==1 for v,s in l if t<=s<math.inf and t<=b and (t>u or s<=u)]
   base=[x for x in good if u-10080<=x[0]<=u];after=[x for x in good if x[0]>u]
   basefail+=int(not base);afterfail+=int(bool(base) and not after)
   clean+=int(int(r['信号']) or any(cross(a,c) for a in base for c in after) and rawE[i,h]['窗内透析']=='0' and rawE[i,h]['肌酐疑点']=='0')
  assert hold<=clean<=orig
  w.append(dict(小时=h,风险=n,涉及倒序=ab,旧信号=orig,整段暂挂肾信号=hold,仅去异常标本信号=clean,剔除后无基线=basefail,仍有基线但无复测=afterfail))
 save(G/'eICU时间倒序.csv',w)
rawE={(a['id'],int(a['时点'])):a for a in rows(A/'E风险集.csv')}
if __name__=='__main__':run()
