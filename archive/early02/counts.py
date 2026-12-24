from source import *
from collections import Counter
import re
a=Counter()
for r in csv.DictReader(open(P/'Mrad.csv',encoding='utf8')):
 x=r['text'].lower()
 a['all']+=1;a['impression']+='impression:' in x;a['add']+='addendum' in x;a['store']+=bool(r['st']);a['reversed']+=bool(r['st']) and float(r['st'])<float(r['t'])
print(a)
