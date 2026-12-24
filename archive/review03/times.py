from imaging import *
for d in 'ME':
 print(d,Counter('missing' if not x['st'] else 'normal' if float(x['st'])>=float(x['t']) else 'zero' if float(x['st'])==0 else 'under60' if float(x['t'])-float(x['st'])<=60 else 'over60' for x in rows(A/(d+'lab.csv')) if x['k'] in ('50912','creatinine')))
