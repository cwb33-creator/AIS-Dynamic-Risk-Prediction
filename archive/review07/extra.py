from base import *
for k in ['o2 device','endotracheal tube placement']:
 print(Counter(x['v'] for x in read(P/'Eresp.csv') if x['k']==k).most_common(12))
print(Counter(x['k'] for x in read(P/'Edx.csv') if re.search('deep v|dvt',x['k'])).most_common(5))
print(Counter(x['k'].split(' (')[0] for x in read(A/'Evp.csv')).most_common(15))
print(Counter(x['v'] for x in read(P/'Mtube.csv')).most_common(6) if (P/'Mtube.csv').exists() else 'wait')
