from source import *
import re,math,pickle
from collections import defaultdict, Counter
from audit import need,save
A=D.parent/'private'
def rows(p):
 with open(p,encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def hit(p,x):return bool(re.search(r'\b(?:'+p+r')\b',x))
loc=r'brain|cerebr\w*|cerebell\w*|basal ganglia|mca|aca|pca|thalam\w*|pons|pontine|midbrain|medulla\w*|pariet\w*|occipit\w*|frontal|temporal|insul\w*|corona radiata|internal capsule|caudate|putamen|lentiform|hemispher\w*|supratentorial|infratentorial|hippocamp\w*|centrum semiovale|precentral|postcentral|parenchyma of the brain|brainstem|watershed|basilar|callos\w*'
neg=r'no|not|without|negative|absen\w*|exclud\w*|cannot|unlikely|possibl\w*|probabl\w*|suspec\w*|may|might|could|versus|vs|uncertain|equivocal|indeterminate|artifact\w*|unclear|suspicious|likely|differential|doubt\w*|potential\w*|question\w*|lack\w*|free of|normal study|resolution|resolved|concern\w*|suggest\w*|rule[ds]? out|history|evaluate|if|prior|old|remote|chronic|subacute|encephalomalacia|sequela\w*|age[- ]indeterminate|previous\w*'
target=r'infarct(?:s|ion|ions)?|isch[a]?emic stroke'
acute=r'(?:acute|hyperacute|recent)[a-z ,()/\-]{0,65}?\b(?:'+target+r')'
def classify(txt):
 x=re.sub(r'\s+',' ',txt.lower())
 if not hit(loc+r'|intracranial|head|neuro',x):return set()
 imp=re.split(r'\b(?:impression|conclusion)s?\s*:',x)
 body=re.split(r'\bfindings?\s*:',imp[0])[-1] if re.search(r'\bfindings?\s*:',imp[0]) else ''
 tags=set()
 for part,s in [('find',body),('imp',' '.join(imp[1:]))]:
  for y in re.split(r'[.;!\n]+',s):
   if hit(r'(?:no|negative for|without)[^.;]{0,45}\bacute[^.;]{0,36}\b(?:infarct\w*|isch[a]?emia)',y) and not hit(r'new|additional|other',y):tags.add('neg')
   if hit(r'(?:intraparenchymal|intracranial|subarachnoid|intracerebral|acute|parenchymal|intraventricular) (?:hemorrhag\w*|haematoma|hematoma|bleed\w*)',y) and not hit(r'no|not|without|negative|absen\w*|resolved|exclude\w*|remote|old|chronic|petechial|conversion|transformation',y):tags.add('blood')
   if not hit(acute,y):continue
   if hit(neg+r'|myocard\w*|splen\w*|renal|kidney|pulmonary|hepatic|bowel|spinal|mesenteric|non[- ]acute|sub[- ]acute',y) or '?' in y or not hit(loc,y):tags.add('weak');continue
   tags.add(part)
 if 'addendum' in x or 'addenda' in x or len(imp)>2:
  if tags&{'find','imp'}:tags.add('add')
  tags-={'find','imp'}
 return tags
assert 'imp' in classify('CT head. Impression: Acute right MCA infarct.')
for y in ['No acute right MCA infarct','Possible acute left pontine infarct','Acute myocardial infarction','Old and acute left MCA infarcts','Subacute right MCA infarct','Acute renal infarct']:
 assert 'imp' not in classify('CT head. Impression: '+y)
assert 'imp' not in classify('Addendum. Impression: Acute left MCA infarct')
assert 'imp' not in classify('History: acute left MCA infarct. Impression: no acute intracranial abnormality.')
def main():
 with open(A/'M.pkl','rb') as f:_,ncp,bleed=pickle.load(f)
 L=defaultdict(list);ed=defaultdict(list);group={};dx=defaultdict(list);adm=defaultdict(list)
 for r in rows(P/'Mrad.csv'):
  t=float(r['t']);s=float(r['st'] or 'inf');tags=classify(r['text'])
  L[r['id']].append((t,s,tags))
 for r in rows(P/'Med.csv'):
  i=r['id'];group[i]=r['grp']
  if r['ed']:ed[i].append((float(r['ed']),r['ais']=='t',r['bleed']=='t'))
 for r in rows(P/'Edx.csv'):dx[r['id']].append((float(r['t']),r['k']))
 for r in rows(A/'Eadm.csv'):
  if 'intracranial' in r['k'] or 'subarachnoid' in r['k']:adm[r['id']].append(float(r['t']))
 allrows=[];snap=[]
 for d in 'ME':
  for r in rows(A/(d+'风险集.csv')):
   h=int(r['时点'])*60;i=r['id'];old=int(r['时序AIS']);f={}
   if d=='M':
    assert i in group and old==int(ncp.get(i,math.inf)<=h<bleed.get(i,math.inf))
    tags=set().union(*(k for t,s,k in L[i] if t<=s<=h))
    pos='imp' in tags
    hold=bleed.get(i,math.inf)<=h or 'blood' in tags
    delay=any(t<=h and (s>h or s<t) and 'imp' in k for t,s,k in L[i])
    code=any(t<=h and a and not b for t,a,b in ed[i])
    edb=any(t<=h and b for t,a,b in ed[i])
    img=pos and 'neg' not in tags
    new=(old or img) and not hold
    proxy=(new or code) and not (hold or edb)
    f=dict(锚组=group[i],影像可见=any(t<=s<=h for t,s,k in L[i]),印象支持=pos,影像增量=new and not old,影像与结构重合=new and old and img,延迟或倒序仅有=delay and not pos,影像否定交错=pos and 'neg' in tags,仅所见='find' in tags and not pos,补遗疑点='add' in tags,急诊支持=code,急诊出血=edb,急诊独增=proxy and not new,入组出血疑点=hold,双源=new and ((old and img) or (code and not edb)),待核冲突=new and ('neg' in tags or edb))
   else:
    hold=any(t<=h and k=='bleed' for t,k in dx[i]) or any(t<=h for t in adm[i])
    new=any(t<=h and k=='ais' for t,k in dx[i]) and not hold
    proxy=new
    f=dict(入组出血疑点=hold,双源=new and int(r['入院卒中记录']),待核冲突=False)
   a={k:int(v) for k,v in r.items() if k not in ('库','id')}
   a.update(库=d,id=i,新时序=int(new),代理口径=int(proxy),转出=int(old and not new),新增=int(new and not old),**{k:int(v) if k!='锚组' else v for k,v in f.items()})
   allrows.append(a)
   snap.append({k:a[k] for k in ['库','id','时点','时序AIS','新时序','代理口径','转出','新增',*f]})
  ss=[x for x in snap if x['库']==d]
  assert len(ss)==len({(x['id'],x['时点']) for x in ss})
  save(P/(d+'证据.csv'),ss)
 return allrows
