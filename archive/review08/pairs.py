from base import *
R=U.parent/'review07/private'
V=U.parent/'review05/private'
def pair(d):
 ab=defaultdict(set);cu=defaultdict(set)
 for x in read(P/(d+'ab.csv')):
  if re.match('iv|intraven|oral|^po|^im$|gastric',x['v']):ab[x['id']].add(float(x['t']))
 for x in read(P/(d+'culture.csv')):
  if re.search('blood|urine|sputum|csf|bronchoalveolar|mini-bal|pleural|peritoneal|wound|tissue',x['k']):cu[x['id']].add(float(x['t']))
 pairs={i:sorted({(min(t,s),max(t,s)) for t in ab[i] for s in cu[i] if -1440<=t-s<=4320}) for i in ab.keys()&cu.keys()}
 return ab,cu,{i:v for i,v in pairs.items() if v}
if __name__=='__main__':
 for d in 'ME':
  ab,cu,pr=pair(d);ids={x['id'] for x in read(R/'复核.csv') if x['库']==d}
  print(d,len(ids),len(ids&ab.keys()),len(ids&cu.keys()),len(ids&pr.keys()),sum(pr[i][0][0]>0 for i in ids&pr.keys()))
 print(Counter(x['k'].split(' (')[-1] for x in read(A/'Evp.csv')).most_common(10))
