import core,csv
from pathlib import Path
core.P=Path('S06_E03/post/private')
for d in 'EM':
 ids=','.join(sorted(set(str(int(r['id'])) for r in csv.DictReader(open('S06_E03/锁定/private/E03.csv',encoding='utf-8-sig')) if r['库']==d)))
 sql=f"""select patientunitstayid id,infusionoffset t,drugrate v,infusionrate r from eicu_crd.infusiondrug where patientunitstayid in ({ids}) and infusionoffset between 0 and 2880 and drugname ~* 'propofol|midazolam|dexmedetomidine|precedex|versed|diprivan'""" if d=='E' else f"""select stay_id id,extract(epoch from starttime-intime)/60 t,extract(epoch from endtime-intime)/60 en,extract(epoch from storetime-intime)/60 st from mimiciv_icu.inputevents join mimiciv_icu.icustays using(stay_id,subject_id,hadm_id) where stay_id in ({ids}) and itemid in(221668,222168,225150,229420) and rate>0 and statusdescription <> 'Rewritten' and starttime between intime and intime+interval '48 hours'"""
 core.q(d,sql,'sed')
