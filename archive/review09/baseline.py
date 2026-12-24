from base import *
pull('M',"""select w.stay_id id,least(90,p.anchor_age+extract(year from w.admittime)-p.anchor_year) age,p.gender sex from w join mimiciv_hosp.patients p using(subject_id)""",'demo')
pull('E',"""select patientunitstayid id,case when trim(p.age) in ('> 89','>89') then 90 else least(90,trim(p.age)::int) end age,gender sex from w join eicu_crd.patient p using(patientunitstayid)""",'demo')
pull('E',"""select distinct patientunitstayid id,nursingchartoffset t,nursingchartentryoffset st,nursingchartvalue v from w join eicu_crd.nursecharting using(patientunitstayid) where nursingchartoffset between 0 and least(ue,2880) and nursingchartcelltypevallabel='Glasgow coma score' and nursingchartcelltypevalname='Motor'""",'motor')
