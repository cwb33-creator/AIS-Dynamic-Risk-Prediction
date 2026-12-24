import sys,csv
from pathlib import Path
u=Path(__file__).resolve().parent
sys.path.insert(0,str(u.parent))
import core
core.P=u/'private';core.P.mkdir(exist_ok=True)
for d in 'EM':
 ids=','.join(str(int(x['id'])) for x in csv.DictReader(open('S06_d01/private/复核.csv',encoding='utf-8-sig')) if x['库']==d and x['时点']=='6')
 ids=','.join(set(str(int(x['id'])) for x in csv.DictReader(open('S06_d01/private/复核.csv',encoding='utf-8-sig')) if x['库']==d))
 sql=f"""select patientunitstayid id,nursingchartoffset t,nursingchartentryoffset st,nursingchartcelltypevalname k,lower(trim(nursingchartvalue)) v from eicu_crd.nursecharting where patientunitstayid in ({ids}) and nursingchartoffset between 0 and 2880 and nursingchartcelltypevallabel='Glasgow coma score'""" if d=='E' else f"""select stay_id id,extract(epoch from charttime-intime)/60 t,extract(epoch from storetime-intime)/60 st,itemid k,valuenum v,lower(value) txt from mimiciv_icu.chartevents join mimiciv_icu.icustays using(stay_id,subject_id,hadm_id) where stay_id in ({ids}) and itemid in (223900,223901,220739) and coalesce(warning,0)=0 and charttime between intime and least(outtime,intime+interval '48 hour')"""
 core.q(d,sql,'gc')
