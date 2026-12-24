from base import *
q('M',"select itemid,label from mimiciv_icu.d_items where itemid in (226732,223835,220052,220181,225312,223900,223901,220739)")
q('E',"select distinct lower(respchartvaluelabel) k from eicu_crd.respiratorycharting where lower(respchartvaluelabel) in ('fio2','fio2 (%)','o2 device','fio2 (%) set','fio2 set')")
