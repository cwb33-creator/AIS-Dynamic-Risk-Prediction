from base import *
z=list(read(P/'窗口核查.csv'))
print(Counter((x['库'],x['状态'],x['跨窗'],x['首项']) for x in z if x['跨窗']=='首发偏移' or x['疑点遮挡']=='1'))
print(Counter((x['库'],x['首项'],y['首项'],float(y['首发'])<float(x['首发']),float(y['首发'])<=float(x['截止']),float(x['肾'])==float(y['肾'])) for x in z if x['跨窗']=='首发偏移' for y in z if y['id']==x['id'] and x['库']==y['库'] and x['小时']!=y['小时'] and y['首项']))
