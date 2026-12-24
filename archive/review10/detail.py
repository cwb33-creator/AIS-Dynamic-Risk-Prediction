from base import *
ids={d:','.join(sorted({x['id'] for x in read(U.parent/'review09/private/核查.csv') if x['库']==d and x['升压']=='1'})) for d in 'ME'}
assert all(re.fullmatch('[0-9,]+',s) for s in ids.values())
q('M',f"""select stay_id id,extract(epoch from starttime-intime)/60 t,extract(epoch from endtime-intime)/60 f,extract(epoch from storetime-intime)/60 st,itemid k,linkorderid link,lower(statusdescription) status,rate v,rateuom unit from mimiciv_icu.inputevents join mimiciv_icu.icustays using(stay_id) where stay_id in ({ids['M']}) and itemid in (221906,221289,221749,222315,221662,229630,229631,229632,229789) and starttime<=least(outtime,intime+interval '72 hours')""",'detail')
q('E',f"""select patientunitstayid id,infusionoffset t,lower(drugname) k,drugrate v,infusionrate rate,drugamount amt,volumeoffluid vol from eicu_crd.infusiondrug where patientunitstayid in ({ids['E']}) and infusionoffset<=4320""",'detail')
print(Counter((x['status'],x['unit']) for x in read(P/'Mdetail.csv')).most_common(8))
