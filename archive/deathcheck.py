from features import *
print(Counter((r['flag'],bool(r['dt']),num(r['he'])<num(r['ue']),num(r['dt'])<=num(r['ue']),num(r['dt'])>num(r['he'])) for r in read('M','w')))
print(Counter((r['us'],r['hs'],num(r['he'])<num(r['ue'])) for r in read('E','w')))
