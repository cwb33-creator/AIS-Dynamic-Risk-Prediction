from base import *
z=list(read(P/'窗口核查.csv'))
print(Counter((x['库'],x['状态'],x['来源'],x['滚动吻合'],x['核实时长足']) for x in z if x['跨窗']=='首发偏移' or x['疑点遮挡']=='1'))
print(Counter((x['库'],x['状态'],x['首项']) for x in z if float(x['滚动'])<float(x['首发'])))
print(Counter((x['库'],x['状态'],x['首项']) for x in z if x['首项']=='肾' and float(x['滚动'])>float(x['首发'])))
print(Counter((x['库'],x['状态'],x['来源']) for x in z if float(x['滚动'])<float(x['最早'])))
