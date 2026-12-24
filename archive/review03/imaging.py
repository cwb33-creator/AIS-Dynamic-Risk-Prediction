import sys,os
from pathlib import Path
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B.parent/'early02'))
from identify import *
from audit import cross
os.chdir(B)
Q=B/'private';G=B/'汇总'
for p in (Q,G):p.mkdir(exist_ok=True)
def grade(text):
 k=classify(text)
 x=re.sub(r'\s+',' ',text.lower())
 parts=re.split(r'\b(?:impression|conclusion)s?\s*:',x)
 body=re.split(r'\bfindings?\s*:',parts[0])[-1] if re.search(r'\bfindings?\s*:',parts[0]) else ''
 if len(parts)>2 or hit('addendum|addenda',x):
  k.discard('neg')
  if 'blood' in k:k.add('amb')
  return k
 for seg in [body,*parts[1:]]:
  for s in re.split(r'[.;!]',seg):
   if not hit(r'hemorrhag\w*|ha?ematoma\w*|bleed\w*|ich|sah|blood products',s):continue
   if hit(r'no|not|without|negative|no evidence|absen\w*|lack\w*|resolved|rule[ds]? out|free of|remote|old|chronic|prior|history|microhemorrhag\w*',s):continue
   if hit(neg,s) or '?' in s:
    if hit(r'intracranial|parenchymal|intraparenchymal|subarachnoid|conversion|transformation|intracerebral',s):k.add('amb')
    continue
   if hit(r'ha?emorrhagic (?:transformation|conversion|infarct\w*)|petechial (?:ha?emorrhage\w*|blood products)',s) and (hit(r'infarct\w*|isch\w*|conversion|transformation',s)):
    k.add('ht')
   elif hit(r'(?:primary|spontaneous|hypertensive) (?:acute )?(?:intracerebral|intraparenchymal|intracranial|parenchymal) (?:hemorrhag\w*|ha?ematoma)|(?:intraparenchymal|intracerebral|parenchymal) (?:hemorrhage|ha?ematoma)|subarachnoid hemorrhage',s):
    k.add('ich')
 return k
def order(notes):
 pos=[(t,s) for t,s,k in notes if 'imp' in k]
 negs=[(t,s) for t,s,k in notes if 'neg' in k]
 if not negs:return '无明确否定'
 if not pos:return '仅否定无阳性印象'
 if all(t<u and s<v for t,s in negs for u,v in pos):return '先否后支持'
 if all(t>u and s>v for t,s in negs for u,v in pos):return '先支持后否'
 return '同次或顺序交错'
assert order([(0,5,{'neg'}),(10,11,{'imp'})])=='先否后支持'
assert order([(0,15,{'neg'}),(10,11,{'imp'})])=='同次或顺序交错'
assert 'ht' in grade('Impression: Hemorrhagic transformation of left MCA infarction.')
assert 'ht' not in grade('Impression: No hemorrhagic transformation of acute left MCA infarct.')
assert 'ich' in grade('Impression: Large intraparenchymal hematoma.')
def review():
 rad=defaultdict(list);ht=defaultdict(lambda:math.inf);hem=defaultdict(lambda:math.inf)
 for r in rows(P/'Mrad.csv'):
  t=float(r['t']);s=float(r['st'] or 'inf')
  if t<=s<=2880:rad[r['id']].append((t,s,grade(r['text'])))
 for r in rows(A/'Mv.csv'):
  if r['k']=='229649' and r['txt'] in ('hemorrhagic','ischemic with hemorrhagic conversion'):
   a=hem if r['txt']=='hemorrhagic' else ht
   a[r['id']]=min(a[r['id']],max(float(r['t']),float(r['st'] or 'inf')))
 z=[]
 for d in 'ME':
  for r in sorted(rows(P/(d+'证据.csv')),key=lambda a:int(a['时点'])!=24):
   h=int(r['时点'])*60;i=r['id'];old=int(r['新时序'])
   o='未复判';b='未复判';focus=0;new=old
   if d=='M':
    seen=[j for j in rad[i] if j[1]<=h]
    tags=set().union(*(j[2] for j in seen))
    o=order(seen)
    conv='ht' in tags or ht[i]<=h
    strong='ich' in tags or hem[i]<=h
    blood='blood' in tags or int(r['急诊出血']) or 'amb' in tags
    ambiguous='amb' in tags or int(r['急诊出血']) or any('blood' in k and 'ht' not in k for t,s,k in seen)
    b=('转化与其他出血并存' if conv and (strong or ambiguous) else '转化线索' if conv else '原发出血待排' if strong else '出血未定' if blood else '无出血提示')
    prior=int(r['时序AIS'])
    img='imp' in tags and o in ('无明确否定','先否后支持')
    new=int((prior or img) and o in ('无明确否定','先否后支持') and b in ('无出血提示','转化线索'))
    focus=int(bool(any(int(r[k]) for k in ['待核冲突','影像否定交错','仅所见','补遗疑点','入组出血疑点','转出','延迟或倒序仅有']) or conv or strong or old!=new))
   z.append(dict(库=d,id=i,小时=h//60,上轮=old,本轮=new,重点=focus,顺序=o,出血=b,新增=int(new>old),暂挂=int(new<old),正式裁定=''))
 save(Q/'影像分流.csv',z)
 def bucket(sub,key):
  return [dict(小时=24,范围=key,类别=c,人数=len(t),上轮=sum(a['上轮'] for a in t),本轮=sum(a['本轮'] for a in t),新增=sum(a['新增'] for a in t),暂挂=sum(a['暂挂'] for a in t)) for c in sorted(set(a[key] for a in sub)) for t in [[a for a in sub if a[key]==c]]]
 s=[a for a in z if a['库']=='M' and a['小时']==24 and a['重点']]
 save(G/'24小时重点.csv',bucket(s,'顺序')+bucket(s,'出血'))
if __name__=='__main__':review()
