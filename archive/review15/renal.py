from base import *
D=U.parent; inf=math.inf
R=list(read(D/'review14/private/滚动审查.csv'))
T=[x for x in R if x['提前']=='1'];out=[]
for d in 'ME':
 z=[x for x in T if x['库']==d];ids={x['id'] for x in z}
 original={(x['id'],x['时点']):x for x in read(A/(d+'风险集.csv')) if x['id'] in ids}
 def values(rows):return Counter((r['id'],float(r['t']),float(r['st'] or 'inf'),float(r['v']),r['u']) for r in rows)
 raw=values(read(P/(d+'cr.csv')))
 assert raw==values(r for r in read(A/(d+'lab.csv')) if r['id'] in ids and r['k'] in ('50912','creatinine'))
 for x in z:
  i=x['id'];h=int(x['小时'])*60;b=float(x['截止']);o=original[i,x['小时']]
  g=defaultdict(set)
  for j,t,s,v,u in raw:
   if i==j and t<=b and u=='mg/dl' and 0<v<inf:g[t].add((s,v))
  c=sorted((t,max(vs)[0],max(vs)[1]) for t,vs in g.items() if len(set(v for _,v in vs))==1)
  pairs=[(t,k,s,v,a,j,m,int(k-t<=2880 and m-v>=.3-1e-7),int(m>=1.5*v-1e-7)) for t,s,v in c for k,j,m in c if 0<k-t<=10080 and t<=s<=k and h<k<=b for a in [int(k<=j<inf)] if (k-t<=2880 and m-v>=.3-1e-7 or m>=1.5*v-1e-7)]
  k=min(y[1] for y in pairs);assert k==float(x['滚动'])
  chosen=[y for y in pairs if y[1]==k]
  inv=any(s<t or s==inf for t,s,v in c if h-10080<=t<=b)
  fail=[n for n,bad in [('透析',int(o['窗内透析'])),('标本冲突',int(o['肌酐疑点'])),('时序',inv),('结果异常',not all(y[4] for y in chosen))] if bad]
  out.append(dict(库=d,id=i,小时=x['小时'],证据=repr(chosen),时刻=k,后基线=int(all(y[0]>h for y in chosen)),绝对=int(any(y[-2] for y in chosen)),相对=int(any(y[-1] for y in chosen)),晚回=int(chosen[0][5]>b),原状态=x['状态'],复核='、'.join(fail) or '通过',原初筛=x['干净'],裁定=''))
assert len(out)==24
save(P/'肾复核.csv',out)
print(Counter((x['库'],x['后基线'],x['复核'],x['原初筛'],x['晚回']) for x in out))
