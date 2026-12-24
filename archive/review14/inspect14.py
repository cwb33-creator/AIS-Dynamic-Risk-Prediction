from base import *
import ast
x=list(read(P/'窗口核查.csv'))
for d in 'ME':
 a=[r for r in x if r['库']==d and float(r['滚动'])<float(r['首发'])]
 print(d,len({r['id'] for r in a}),Counter((r['小时'],r['状态']) for r in a))
 print(Counter((r['小时'],r['状态']) for r in x if r['库']==d and r['疑点遮挡']=='1'))
print(Counter((r['分类'],any(s==float(y['最早']) for s,j,v in ast.literal_eval(r['链'])),any(s==float(y['最早']) and v>=30 for s,j,v in ast.literal_eval(r['链'])),r['早线索'],r['先停']) for y in x if y['疑点遮挡']=='1' and y['来源']=='药' for r in read(U.parent/'review12/private/证据.csv') if y['id']==r['id'] and y['小时']==r['时点']))
print(Counter((r['库'],r['状态']) for r in x if r['首项']=='药' and float(r['滚动'])<float(r['首发'])))
