from base import *
pull('E',"""select distinct patientunitstayid id,treatmentoffset t,lower(treatmentstring) k from w join eicu_crd.treatment using(patientunitstayid) where treatmentoffset between 0 and least(4320,ue) and (lower(treatmentstring) like '%|cultures|%' or lower(treatmentstring) like '%antibiotic%')""",'treat')
pull('E',"""select distinct patientunitstayid id,labotheroffset t,lower(labothername) k from w join eicu_crd.customlab using(patientunitstayid) where labotheroffset between 0 and least(4320,ue) and lower(labothername)~'culture|blood cx|urine cx|sputum cx'""",'custom')
print(Counter(r['k'] for r in read(P/'Ecustom.csv')).most_common(4))
print(Counter(r['k'] for r in read(P/'Etreat.csv') if 'antibiotic' in r['k']).most_common(4))
