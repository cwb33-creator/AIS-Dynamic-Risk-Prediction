from base import *
q("E","""select table_name,string_agg(column_name,',') from information_schema.columns where table_schema='eicu_crd' and table_name in ('apacheapsvar','apachepredvar','intakeoutput','respiratorycare') group by 1""")
q("M","""select table_name,string_agg(column_name,',') from information_schema.columns where table_schema='mimiciv_hosp' and table_name in ('microbiologyevents','prescriptions') group by 1""")
q("E",e+"""select lower(labname),labmeasurenamesystem,count(*) from w join eicu_crd.lab using(patientunitstayid) where lower(labname)~'pao2|biliru|platelet|fio2|creatinine' group by 1,2 order by 3 desc limit 15""")
print('micro sites',len(set(r['id'] for r in read(U.parent/'review07/private/Ecult.csv'))))
