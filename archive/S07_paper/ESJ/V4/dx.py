import os
import sys,os,csv,subprocess,re
from pathlib import Path
u=Path(__file__).resolve().parent
def read(f):return csv.DictReader(open(u/'../../..'/f,encoding='utf-8-sig'))
patterns=['40[1-5]|I1[0-35]','250|E(0[89]|1[013])','4273[12]|I48','585|N18','414|I25']
for d in 'ME':
 ids=set(str(int(r['id'])) for r in read('S06_E03/锁定/private/E03.csv') if r['库']==d)
 ll=','.join(sorted(ids))
 dx=f"select s.stay_id id,icd_code as code from mimiciv_hosp.diagnoses_icd join mimiciv_icu.icustays s using(subject_id,hadm_id) where s.stay_id in ({ll})" if d=='M' else f"select patientunitstayid id,regexp_split_to_table(icd9code,'[,;/ ]+') as code from eicu_crd.diagnosis where patientunitstayid in ({ll})"
 stmt=f"""with dx as ({dx}), cc as (select id,upper(replace(trim(code),'.','')) c from dx) select count(distinct id) as n,"""+','.join(f"count(distinct id) filter(where c~'^({p})') as {k}" for k,p in zip(['htn','dm','af','ckd','cad'],patterns))+' from cc'
 service=os.environ['AIS_MIMIC_SERVICE' if d=='M' else 'AIS_EICU_SERVICE']
 if not service.replace('_','').replace('-','').isalnum():raise ValueError('Invalid service name')
 r=subprocess.run(['psql','-Xqw','-v','ON_ERROR_STOP=1','-d','service='+service],input=("BEGIN READ ONLY; SET LOCAL statement_timeout='180s'; COPY ("+stmt+") TO STDOUT WITH CSV HEADER;ROLLBACK;").encode(),capture_output=True,timeout=190)
 assert r.returncode==0,'Read-only query failed'
 z=list(csv.DictReader(r.stdout.decode().splitlines()));assert len(z)==1 and int(z[0]['n'])==len(ids)
 print(d,z);(u/(d+'codes.csv')).write_text(r.stdout.decode().replace('\r',''),encoding='utf8')
