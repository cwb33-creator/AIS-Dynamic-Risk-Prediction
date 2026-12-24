from base import *
ids=','.join(sorted({x['id'] for x in read(P/'复核.csv') if x['库']=='E'}));assert re.fullmatch('[0-9,]+',ids)
q('E',f"""select patientunitstayid id,nursingchartoffset t,nursingchartentryoffset st,lower(nursingchartcelltypevallabel) k,lower(nursingchartcelltypevalname) j,lower(trim(nursingchartvalue)) v from eicu_crd.nursecharting where patientunitstayid in ({ids}) and nursingchartoffset between 0 and 2880 and (lower(nursingchartcelltypevallabel)~'o2 device|oxygen delivery|fio2|o2 flow|oxygen flow' or lower(nursingchartcelltypevalname)~'o2 device|oxygen delivery|fio2|o2 flow|oxygen flow')""",'nurse')
print(Counter((r['k'],r['j']) for r in read(P/'Enurse.csv')).most_common(15))
