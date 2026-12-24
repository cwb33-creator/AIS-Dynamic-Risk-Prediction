from base import *
for f,k in [('Eresp','k'),('Edx','k'),('Eord','c'),('Memar','v'),('Mtube','v')]:
 if (P/(f+'.csv')).exists():print(f,Counter(x[k] for x in read(P/(f+'.csv'))).most_common(14))
for f in ['Evp','Mvp','Event','Mvent','Etx']:
 print(f,list(next(read(A/(f+'.csv')))))
print(Counter(x['k'] for x in read(A/'Etx.csv') if 'intubat' in x['k']).most_common(8))
