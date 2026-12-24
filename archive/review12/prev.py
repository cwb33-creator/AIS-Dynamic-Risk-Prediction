from base import *
exec((U/'pull.py').read_text(encoding='utf-8-sig').split("m0=")[0])
q('E',f"""select p.patientunitstayid id, i.infusionoffset+p.hospitaladmitoffset-o.hospitaladmitoffset t,lower(drugname) k,drugrate v,infusionrate rate from eicu_crd.patient p join eicu_crd.patient o using(patienthealthsystemstayid) join eicu_crd.infusiondrug i on i.patientunitstayid=o.patientunitstayid where p.patientunitstayid in ({ids('E')}) and o.hospitaladmitoffset>p.hospitaladmitoffset and lower(drugname)~'{rx}'""",'prev')
