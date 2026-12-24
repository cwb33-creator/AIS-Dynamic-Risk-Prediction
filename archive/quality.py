from core import *
q('E',"""select count(distinct patientunitstayid),count(distinct patientunitstayid) filter(where upper(icd9code)~'(^|[, ]+)(I63|43[34][.]?[0-9]1)'),count(distinct patientunitstayid) filter(where diagnosisstring ilike '%|ischemic stroke%') from eicu_crd.diagnosis where icd9code like '%I63%'""")
q('E',"""select nursingchartcelltypevallabel,nursingchartcelltypevalname,count(*) from eicu_crd.nursecharting tablesample system(0.2) where nursingchartcelltypevallabel ilike '%glasgow%' group by 1,2 order by 3 desc limit 6""")
