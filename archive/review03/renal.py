from imaging import *
def renal():
 out=[];roll=[]
 for d in 'ME':
  W={r['id']:r for r in rows(A/(d+'w.csv'))}
  E={(r['id'],int(r['小时'])):r for r in rows(Q/'影像分流.csv') if r['库']==d}
  assert len(E)==sum(1 for r in rows(A/(d+'风险集.csv')))
  L=defaultdict(lambda:defaultdict(set))
  for r in rows(A/(d+'lab.csv')):
   if r['k'] in ('50912','creatinine') and r['u']=='mg/dl' and 0<float(r['v'])<math.inf:L[r['id']][float(r['t'])].add((float(r['v']),float(r['st'] or 'inf')))
  for r in rows(A/(d+'风险集.csv')):
   i=r['id'];h=int(r['时点'])*60;a=E[i,h//60];w=W[i]
   end=min(float(w['ue']),float(w['he']),float(w.get('dt') or 'inf'),h+1440)
   cr=[(t,min(vals)[0],max(s for v,s in vals)) for t,vals in sorted(L[i].items()) if len({v for v,s in vals})==1]
   base=[x for x in cr if h-10080<=x[0]<=h and x[2]<=h]
   after=[x for x in cr if h<x[0]<=end]
   def flag(k):return int(r[k])
   risk=flag('复合风险');prev=flag('上轮') if '上轮' in r else int(a['上轮'])
   if not (prev or int(a['本轮'])):continue
   renalrisk=flag('肾风险')
   def event(seq):return int(renalrisk and any(cross(j,k) for j in seq for k in after))
   assert event(base)==flag('AKI') and int(renalrisk and bool(after))==flag('复测')
   rr=flag('窗内透析') or flag('肌酐疑点') or any(x[2]<x[0] for x in base+after)
   other=flag('死亡') or flag('通气直接') or flag('升压阳速')
   aki=event(base) and not rr
   positive=int(risk and (other or aki))
   assert positive<=flag('复合信号')
   if not risk:state='不在复合风险'
   elif positive:state='有信号'
   elif rr or flag('窗内另起基线'):state='肾证据疑点'
   elif not after:state='早退无复测' if end<h+1440 else '满窗无复测'
   elif end<h+1440:state='早退已复测'
   elif after[-1][0]<h+1080:state='满窗仅早复测'
   else:state='满窗末段复测'
   def composite(seq):return int(risk and (other or (event(seq) and not rr)))
   out.append(dict(库=d,id=i,小时=h//60,上轮=prev,本轮=int(a['本轮']),新增=int(a['新增']),暂挂=int(a['暂挂']),复合风险=risk,原信号=flag('复合信号'),信号=positive,基线重复=int(len(base)>=2),首值=composite(base[:1]),最近值=composite(base[-1:]),仅肾=int(positive and not other),肾风险=renalrisk,复测=flag('复测'),肾信号=int(aki),首值肾=int(not rr and event(base[:1])),最近肾=int(not rr and event(base[-1:])),无基线=flag('无可用基线'),既往达标=flag('既往肌酐达标'),延迟=flag('基线延迟'),肾疑点=int(bool(rr) and renalrisk),透析或终末期=flag('肾替代或终末期'),组别=state,较严支持=int(risk and (aki or flag('死亡') or flag('通气近时旁证') or flag('升压持续线索'))),弱支持=int(flag('通气仅弱') or flag('升压仅弱')),完整趋势=flag('三项跨小时'),正式裁定=''))
 save(Q/'联核.csv',out)
 for d in 'ME':
  for h in (6,12,24,48):
   s=[x for x in out if x['库']==d and x['小时']==h]
   old=[x for x in s if x['上轮']];z=[x for x in s if x['本轮']];y=[x for x in z if x['复合风险']]
   def n(k,sub=z):return sum(x[k] for x in sub)
   assert len(z)==len(old)+n('新增',s)-n('暂挂',s)
   states=Counter(x['组别'] for x in y)
   a=dict(库=d,小时=h,原候选=len(old),新增=n('新增',s),暂挂=n('暂挂',s),新候选=len(z),原风险=n('复合风险',old),原事件=n('原信号',old),复合风险=len(y),仅改入组=n('原信号'),复合事件=n('信号'),仅肾=n('仅肾'),较严支持=n('较严支持'),首值事件=n('首值'),最近事件=n('最近值'),双基线风险=n('基线重复',y),双基线事件=sum(x['信号']*x['基线重复'] for x in y))
   a.update({k:n(k) for k in '无基线 既往达标 延迟 透析或终末期 肾风险 复测 肾信号 首值肾 最近肾 肾疑点'.split()})
   a.update({k:states[k] for k in '肾证据疑点 早退无复测 满窗无复测 早退已复测 满窗仅早复测 满窗末段复测'.split()})
   assert sum(states.values())==len(y) and states['有信号']==n('信号')
   roll.append(a)
 save(G/'四时点.csv',roll)
if __name__=='__main__':renal()
