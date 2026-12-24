from base import *
q('E',"""select table_name,string_agg(column_name,',') from information_schema.columns where table_schema='eicu_crd' and table_name in ('customlab','labcustom','respiratorycare') group by 1""")
q('E',e+"""select lower(labname),count(*) from w join eicu_crd.lab using(patientunitstayid) where lower(labname)~'culture|cult |blood cx|urine cx|sputum cx' group by 1 order by 2 desc limit 10""")
q('E',e+"""select treatmentstring,count(*) from w join eicu_crd.treatment using(patientunitstayid) where lower(treatmentstring)~'culture|intubation|invasive ventilation' group by 1 order by 2 desc limit 10""")
