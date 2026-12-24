from base import *
pull("E","""select distinct patientunitstayid id,physicalexamoffset t,lower(physicalexampath) k from w join eicu_crd.physicalexam using(patientunitstayid) where physicalexamoffset<=least(ue,4320) and (physicalexampath like '%/Airway/%' or physicalexampath like '%/Resp Mode/ventilated')""","exam")
print(Counter(x['k'].split('/')[-1] for x in read(P/'Eexam.csv')))
