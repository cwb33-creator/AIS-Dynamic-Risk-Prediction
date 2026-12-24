from base import *
inf=math.inf
def val(s):
 try:return float(s)
 except:return inf
def drug(k):
 for a,b in [('nor','norepinephrine|levophed|noradrenaline'),('phe','phenylephrine|neosynephrine|neo-synephrine'),('epi','epinephrine|adrenaline'),('vas','vasopressin|pitressin'),('dop','dopamine')]:
  if re.search(r'\b(?:'+b+r')\b',k):return a
 return ''
def traces(d):
 M=d=='M';Z=defaultdict(lambda:defaultdict(set))
 def get(n,old=False):
  for r in read((A if old else P)/(d+n+'.csv')):
   yield Z[r['id']],val(r.get('t')),r.get('k',''),r
 for a,t,k,r in get('vp',True):
  v=val(r['v'])
  if M:g={'221906':'nor','221289':'epi','221749':'phe','222315':'vas','221662':'dop','229630':'phe','229631':'phe','229632':'phe'}[k]
  else:g=drug(k)
  if 0<v<inf and g and 'volume' not in k:
   a['P'].add((t,g,val(r.get('f'))))
  elif v==0:a['Pstop'].add((t,g))
  else:a['Pweak'].add(t)
 for a,t,k,r in get('vent',True):
  if M:
   if k=='proc':a['V'].add((t,'v',val(r['f'])))
   else:a['Vweak'].add(t);a['derived'].add(t)
  else:
   s=val(r['s']);f=val(r['f'])
   if k in ('oral ett','nasal ett','tracheostomy'):
    a['Vweak'].add(t);a['air'].add(t)
    if s!=0 and s<=t and (f==0 or f>s):a['ev'].add((s,t,f))
   elif s!=0 and s<=t and s<f<inf:a['Vweak'].add(s)
   if k=='no artificial airway':a['off'].add(t)
 if M:
  for a,t,k,r in get('proc'):
   if k=='224385':a['intub'].add(t);a['Vweak'].add(t)
   elif k in ('227194','225468','225477'):a['Vstop'].add((t,'v'))
   else:a['Vweak'].add(t)
  for a,t,k,r in get('tube'):
   if 'mask' not in r['v']:a['air'].add(t);a['Vweak'].add(t)
  for a,t,k,r in get('emar'):
   g=drug(k);v=r['v'].strip()
   if not g:continue
   if v in ('started','delayed started'):a['start'].add((t,g));a['Pweak'].add(t)
   elif v=='restarted':a['restart'].add((t,g));a['Pweak'].add(t)
   elif v.startswith('stopped'):a['Pstop'].add((t,g))
   elif v in ('confirmed','in other location','started in other location','administered'):a['Pweak'].add(t)
  for a,t,k,r in get('sep'):
   if val(r['sofa_score'])>=2:a['S'].add(t);a['Sok'].add((t,max(t,val(r['st']))))
  for a,t,k,r in get('susp'):
   a['ha'].add(float(r['ha']))
   if t<inf:a['pair'].add((t,val(r['st'])))
  for a,t,k,r in get('icd'):a['code'].add(k)
  for a,t,k,r in get('rad'):
   s=val(r['st']);x=re.sub(r'\s+',' ',r['txt'])
   parts=re.split(r'\b(?:impression|conclusion)s?\s*:',x)
   if len(parts)!=2 or 'addendum' in x:continue
   for y in re.split('[.;!?]',parts[1]):
    if re.search(r'\b(no|not|without|negative|exclude\w*|cannot|possible|possibly|could|may|might|versus|vs|unlikely|suspect\w*|question\w*|concern\w*|history|chronic|previous\w*|old|rule out|prophylaxis|resolved|uncertain|indeterminate)\b',y):continue
    if re.search(r'\bpneumonia\b',y):a['N'].add(t);a['Nr'].add((t,s))
    if re.search(r'\bdvt\b|deep (?:vein|venous) thrombo|(?:femoral|popliteal|iliac|peroneal|tibial) vein.{0,30}thromb',y) and not re.search('superficial|catheter|upper extrem|jugular|subclavian|axillary',y):a['D'].add(t);a['Dr'].add((t,s))
 else:
  for a,t,k,r in get('tx',True):
   if 'mechanical ventilation' in k or '|intubation' in k:a['Vweak'].add(t);a['mv'].add(t)
   if 'reintubation' in k:a['vre'].add(t);a['Vweak'].add(t)
   if 'vasopressor' in k:a['Pweak'].add(t)
  for a,t,k,r in get('tx2'):
   if drug(k):a['Pweak'].add(t);a['tx'].add((t,drug(k)))
   if 'testing for dvt' in k:a['duplex'].add(t)
  for a,t,k,r in get('ord'):
   if r['c']!='No':continue
   g=drug(k)
   if g:a['order'].add((t,g))
   else:a['ab'].add(t)
  for a,t,k,r in get('cult'):a['culture'].add(t)
  for a,t,k,r in get('resp'):
   v=r['v']
   if ('endotracheal' in k or k.startswith('secured at-ett') or k=='o2 device' and v=='ett') and v not in ('','none','no','na','n/a','0'):a['air'].add(t);a['Vweak'].add(t)
   if k=='o2 device' and v=='ventilator' or k=='mechanical ventilator mode':a['mv'].add(t);a['Vweak'].add(t)
   if 'extubation' in k and v in ('yes','extubated'):a['Vstop'].add((t,'v'))
   if k=='o2 device' and v in ('none (room air)','nasal cannula'):a['off'].add(t)
  for a,t,k,r in get('exam'):
   if k.endswith('/not intubated'):a['off'].add(t)
   elif k.endswith(('/intubated','/tracheostomy')):a['air'].add(t);a['Vweak'].add(t);a['exam'].add(t)
   elif k.endswith('/ventilated'):a['mode'].add(t)
  for a,t,k,r in get('dx'):
   if '|pneumonia' in k:
    a['N'].add(t)
    if 'hospital acquired' in k or '|ventilator-associated' in k:a['Nok'].add(t)
   if '|sepsis' in k or '|septic shock' in k:a['S'].add(t)
   if '|dvt' in k and 'suspect' not in k:
    a['D'].add(t)
    if 'radiographically demonstrated' in k:a['Dok'].add(t)
 return Z
