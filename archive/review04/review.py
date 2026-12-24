from setup04 import *
def detail(x):
 a=grade(x);t=re.sub(r'\s+',' ',x.lower())
 imp=re.split(r'\b(?:impression|conclusion)s?\s*:',t)
 if len(imp)>2 or hit('addendum|addenda',t):return a|{'supplement'}
 text=(re.split(r'\bfindings?\s*:',imp[0])[-1] if re.search(r'\bfindings?\s*:',imp[0]) else '')+'. '+' '.join(imp[1:])
 for y in re.split(r'[.;!]',text):
  if hit(neg+r'|non[- ]acute|myocard\w*|renal|splen\w*|pulmonary|spinal|bowel|hepatic|postoperative',y) or '?' in y:continue
  if hit(loc,y) and hit(target,y) and hit(r'(?:restricted diffusion|diffusion restriction|low adc|reduced diffusion|acute|hyperacute|recent)',y):a.add('lesion')
  if hit(r'hemorrhagic (?:conversion|transformation)|petechial (?:ha?emorrhage\w*|blood products)',y) and hit(r'infarct\w*|isch[a]?emi\w*',y):a.add('linked')
  if hit(r'primary|hypertensive|spontaneous',y) and hit(r'intracerebral|intraparenchymal|parenchymal',y) and hit(r'hemorrhage|ha?ematoma',y):a.add('primary')
 return a
def check():
 ed={x['id']:x for x in rows(P/'M证据.csv') if x['时点']=='24'}
 with open(A/'M.pkl','rb') as f:_,ncp,hem=pickle.load(f)
 z=[x for x in rows(Q/'影像分流.csv') if x['库']=='M' and x['小时']=='24' and (x['出血']=='转化与其他出血并存' or (x['顺序']=='仅否定无阳性印象' and x['上轮']=='1' and x['出血'] in ('转化线索','无出血提示')))]
 ids={x['id'] for x in z};rad=defaultdict(list);care=defaultdict(set)
 for r in rows(P/'Mrad.csv'):
  if r['id'] not in ids:continue
  t=float(r['t']);s=float(r['st'] or 'inf')
  if t<=s<=1440:rad[r['id']].append((t,s,detail(r['text'])))
 for r in rows(A/'Mv.csv'):
  if r['id'] in ids and r['k']=='229649' and r['txt'].startswith('ischemic') and max(float(r['t']),float(r['st'] or 'inf'))<=1440:care[r['id']].add(float(r['t']))
 out=[]
 for x in z:
  i=x['id'];t=rad[i];g=set().union(*(a for _,_,a in t));m=x['出血']=='转化与其他出血并存'
  negs=[(a,b) for a,b,k in t if 'neg' in k]
  if not m and not max(b for a,b in negs)<ncp.get(i,math.inf)<=1440:continue
  lesion=any('lesion' in k and all(a<c and b<d for a,b in negs) for c,d,k in t)
  eda=int(ed[i]['急诊支持']);edb=int(ed[i]['急诊出血']);rep=len(care[i])>1
  if not m:
   cat='后续定位影像补强' if lesion else '急诊与护理一致' if eda else '护理重复记录' if rep else '单次护理支持'
  elif 'primary' in g:cat='明确原发措辞待核'
  elif 'ich' in g or hem.get(i,math.inf)<=1440:cat='实质血肿等或出血型护理并存'
  elif edb:cat='急诊出血码并存'
  elif 'linked' in g:cat='转化与梗死同句仍有疑点'
  else:cat='其他出血语境未决'
  out.append(dict(id=i,分组='转化并存' if m else '先阴后护理',类别=cat,定位补强=int(lesion),同句转化=int('linked' in g),重复护理=int(rep),急诊支持=eda,急诊出血=edb,结构时间=ncp.get(i,''),检查与存储及标签=' | '.join(str((a,b,sorted(k))) for a,b,k in sorted(t,key=lambda y:y[1])),正式裁定=''))
 assert Counter(x['分组'] for x in out)=={'先阴后护理':38,'转化并存':63} and len(set(x['id'] for x in out))==101
 save(F/'证据复查.csv',out)
 ans=[]
 for grp in ['先阴后护理','转化并存']:
  for cat in ['合计']+sorted({x['类别'] for x in out if x['分组']==grp}):
   sub=[x for x in out if x['分组']==grp and cat in ['合计',x['类别']]]
   ans.append(dict(分组=grp,类别=cat,人数=len(sub),**{k:sum(a[k] for a in sub) for k in ('定位补强','同句转化','重复护理','急诊支持','急诊出血')}))
 save(T/'影像复核.csv',ans)
if __name__=='__main__':check()
