from core import *
from collections import Counter
for f,k in [('Etx','k'),('Mlab','u')]:
 if (P/(f+'.csv')).exists(): print(Counter(r[k] for r in csv.DictReader(open(P/(f+'.csv'))) if f=='Etx' or r['k']=='50912').most_common(9))
