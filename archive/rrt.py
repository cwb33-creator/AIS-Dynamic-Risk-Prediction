from core import *
def run(n,s):q('M',m+s,n)
run('rrt',"""select w.stay_id id,extract(epoch from v.starttime-intime)/60 t from w join mimiciv_icu.procedureevents v using(stay_id) where itemid in (225441,225802,225803,225805,225809,225955) and starttime<=least(outtime,intime+interval '72 hours')""")
run('ckd',"""select distinct stay_id id from w join mimiciv_hosp.diagnoses_icd using(subject_id,hadm_id) where icd_code in ('5856','V4511','N186','Z992')""")
