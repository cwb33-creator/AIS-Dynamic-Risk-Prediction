from pairs import *
print(Counter((float(r['ps'] or 0)>0,float(r['pf'] or 0)>float(r['ps'] or 0),float(r['s'] or 0)>0,r['k'] in ['oral ett','nasal ett','tracheostomy']) for r in read(P/'Ecare.csv') if float(r['ps'] or 0)!=0))
print(Counter((r['intubated'],r['ventday1']) for r in read(P/'Eday.csv')).most_common(10))
print(Counter(x['k'] for x in read(R/'Eresp.csv') if 'extub' in x['k'] or 'intub' in x['k']))
print(Counter(x['t'] for x in read(P/'Mraw.csv')).most_common(5))
