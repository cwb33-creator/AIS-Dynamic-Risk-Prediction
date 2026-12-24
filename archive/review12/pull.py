from base import *
data=[x for x in read(U.parent/'review11/private/标签核对.csv') if x['药待核']=='1']
assert len(data)==111
def ids(d):
 a=','.join(sorted({x['id'] for x in data if x['库']==d}));assert re.fullmatch('[0-9,]+',a);return a
rx='(norepinephrine|noradrenaline|levophed|epinephrine|adrenaline|phenylephrine|neo-synephrine|neosynephrine|vasopressin|pitressin|dopamine)'
m0=f"with w as (select * from mimiciv_icu.icustays where stay_id in ({ids('M')})) "
q('M',m0+"""select w.stay_id id,extract(epoch from starttime-intime)/60 t,extract(epoch from endtime-intime)/60 f,extract(epoch from storetime-intime)/60 st,itemid k,linkorderid link,lower(statusdescription) status,rate v,rateuom unit from w join mimiciv_icu.inputevents i using(hadm_id) where itemid in (221906,221289,221749,222315,221662,229630,229631,229632,229789) and starttime<=least(outtime,intime+interval '72 hours')""",'detail')
q('E',f"""select patientunitstayid id,infusionoffset t,lower(drugname) k,drugrate v,infusionrate rate from eicu_crd.infusiondrug where patientunitstayid in ({ids('E')}) and infusionoffset<=4320 and lower(drugname)~'{rx}'""",'detail')
q('E',f"""select patientunitstayid id,drugorderoffset t,drugstartoffset s,drugstopoffset f,lower(drugname) k,drugordercancelled c,lower(routeadmin) route,frequency freq,prn from eicu_crd.medication where patientunitstayid in ({ids('E')}) and drugorderoffset<=4320 and lower(drugname)~'{rx}'""",'ord')
q('M',m0+f"""select w.stay_id id,extract(epoch from charttime-intime)/60 t,extract(epoch from storetime-intime)/60 st,extract(epoch from scheduletime-intime)/60 plan,lower(medication) k,lower(event_txt) v,lower(route) route,lower(administration_type) act,prior_infusion_rate priorrate,infusion_rate rate,infusion_rate_unit unit,continued_infusion_in_other_location cont from w join mimiciv_hosp.emar using(subject_id,hadm_id) left join mimiciv_hosp.emar_detail using(subject_id,emar_id,emar_seq) where charttime<=least(outtime,intime+interval '72 hours') and lower(medication)~'{rx}'""",'emar')
