from base import *
x=[r for r in read(P/'肾复核.csv') if r['复核']=='透析'];z=list(read(A/'Etx.csv'))
print(Counter((any('catheter' not in r['k'] and float(r['t'])<=float(a['时刻']) for r in z if a['id']==r['id'] and re.search('dialysis|renal replacement|cvvh',r['k'])), any('catheter' not in r['k'] and float(r['t'])<=int(a['小时'])*60+1440 for r in z if a['id']==r['id'] and re.search('dialysis|renal replacement|cvvh',r['k']))) for a in x))
