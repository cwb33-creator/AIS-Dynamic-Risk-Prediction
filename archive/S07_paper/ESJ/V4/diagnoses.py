import os
from pathlib import Path
import csv,subprocess
u=Path(__file__).resolve().parent
for d in 'ME':
 ids=set(str(int(x['id'])) for x in csv.DictReader(open('../../../S06_E03/锁定/private/E03.csv',encoding='utf-8-sig')) if x['库']==d)
 ll=','.join(sorted(ids))
 dx=f"select s.stay_id id,icd_code as code,'' as txt from mimiciv_hosp.diagnoses_icd join mimiciv_icu.icustays s using(subject_id,hadm_id) where s.stay_id in ({ll})" if d=='M' else f"""select patientunitstayid id,regexp_split_to_table(coalesce(icd9code,''),'[,;/ ]+') as code,lower(diagnosisstring) as txt from eicu_crd.diagnosis where patientunitstayid in ({ll})
 union all select patientunitstayid,'',lower(pasthistorypath) from eicu_crd.pasthistory where patientunitstayid in ({ll})"""
 rules=[('htn','40[1-5]|I1[0-35]','[|/]hypertension([|/]| requiring treatment|$)|[|/]hypertensive emergency'),('dm','250|E(0[89]|1[013])','diabetes mellitus|insulin dependent diabetes'),('af','4273[12]|I48','atrial fibrillation|atrial flutter'),('ckd','585|N18','chronic kidney disease|chronic renal insufficiency|chronic renal failure'),('cad','414|I25|V458[12]|Z95[15]','coronary artery disease|procedural coronary intervention|coronary artery bypass|s/p cabg')]
 stmt=f"""with dx as ({dx}), cc as (select id,upper(replace(trim(code),'.','')) c,txt from dx) select count(distinct id) as n,"""+','.join(f"count(distinct id) filter(where c~'^({p})' or txt~'{s}') as {k}" for k,p,s in rules)+' from cc'
 if d=='E':stmt+=f""" cross join (select 1) q"""
 service=os.environ['AIS_MIMIC_SERVICE' if d=='M' else 'AIS_EICU_SERVICE']
 if not service.replace('_','').replace('-','').isalnum():raise ValueError('Invalid service name')
 def execute(stmt):
  r=subprocess.run(['psql','-Xqw','-v','ON_ERROR_STOP=1','-d','service='+service],input=("BEGIN READ ONLY; SET LOCAL statement_timeout='180s'; COPY ("+stmt+") TO STDOUT WITH CSV HEADER;ROLLBACK;").encode(),capture_output=True,timeout=190)
  assert r.returncode==0
  return list(csv.DictReader(r.stdout.decode().splitlines()))
 z=execute(stmt);assert len(z)==1 and int(z[0]['n'])==len(ids)
 if d=='E':
  q=execute(f"""with a as (select patientunitstayid,min(oobintubday1) v,max(oobintubday1) w from eicu_crd.apachepredvar where patientunitstayid in ({ll}) group by 1) select count(*) filter(where v=w and v in(0,1)) nvent,count(*) filter(where v=w and v=1) vent from a""")
  z[0].update(q[0])
 print(d,z)
 with open(d+'diagnoses.csv','w',newline='') as o:
  w=csv.DictWriter(o,fieldnames=z[0]);w.writeheader();w.writerows(z)
