from base import *
import ast
a=list(read(P/'证据.csv'))
for c in ('新启动候选','无直接正速','持续未决'):
 print(c,Counter((x['启动'],x['同药医嘱'],x['给药链']) for x in a if x['库']=='M' and x['分类']==c))
 print(Counter((p[2],bool(p[4]),p[3]) for x in a if x['库']=='M' and x['分类']==c for p in ast.literal_eval(x['给药'])))
for d in 'ME':
 z=[x for x in read(P/'候选状态.csv') if x['库']==d]
 print(d,len(set(x['id'] for x in z if x['候选']=='1')),len(set(x['id'] for x in z if x['可观察']=='1')),sum(x['候选']==x['早退']=='1' for x in z),sum(x['候选']==x['未测']=='1' for x in z))
 print(Counter((x['分类'],x['药待核']) for x in z if x['暂排']=='1'))
