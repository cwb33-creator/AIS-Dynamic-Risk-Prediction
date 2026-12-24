from base import *
q('E',"""select physicalexampath,count(*) from eicu_crd.physicalexam where lower(physicalexampath)~'intubat|ventilat|airway|tracheost' group by 1 order by 2 desc limit 9""")
q('E',"""select nursingchartcelltypevallabel,nursingchartcelltypevalname,count(*) from eicu_crd.nursecharting tablesample system(0.5) where lower(nursingchartcelltypevallabel||nursingchartcelltypevalname)~'intubat|extubat|ventilat|airway|tracheost|endotracheal|ett ' group by 1,2 order by 3 desc limit 9""")
