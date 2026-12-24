from base import *
from math import inf
def pos(x):
 try:return float(x['v'])>0 and 'volume' not in x['k']
 except:return False
p={r['id'] for r in read(P/'Eallprev.csv') if pos(r) and float(r['t'])<=0}
print(len(p),Counter((x['时点'],x['补充'],x['药待核']) for x in read(U.parent/'review11/private/标签核对.csv') if x['库']=='E' and x['id'] in p))
print(Counter((x['k'],pos(x),float(x['t'])>0) for x in read(P/'Eallprev.csv')))
