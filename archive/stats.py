from features import *
for d in 'ME':
 print(d,Counter((r['u'],r.get('ui')) for r in read(d,'lab') if r['k'] in ('50912','creatinine')).most_common(8),Counter(r['k'] for r in read(d,'vent')).most_common(8),len(set(r['id'] for r in read(d,'w'))))
print(Counter((bool(r['s']),r['s']=='0',bool(r['f'])) for r in read('E','vent') if 'ett' in r['k']))
