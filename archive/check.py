from core import *
q('E',"""select table_name,string_agg(column_name,',') from information_schema.columns where table_schema='eicu_crd' and table_name in ('respiratorycare','lab','admissiondx','diagnosis','infusiondrug') group by 1""")
q('E',"""select diagnosisstring,icd9code,count(*) from eicu_crd.diagnosis where icd9code like '%I63%' group by 1,2 order by 3 desc limit 8""")
q('M',"select itemid,label from mimiciv_icu.d_items where itemid=229649 or lower(label) like '%phenylephrine%'")
