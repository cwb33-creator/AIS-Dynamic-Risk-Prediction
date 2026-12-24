from features import *
print(Counter((num(r['s'])>0,num(r['f'])==0,num(r['t'])<num(r['s']),num(r['s'])==num(r['f'])) for r in read('E','vent') if 'ett' in r['k']))
print(Counter((num(r['dt'])==num(r['he']),num(r['dt'])<=num(r['ue']),0<=num(r['ue'])-num(r['dt'])<=360) for r in read('M','w') if r['dt']))
