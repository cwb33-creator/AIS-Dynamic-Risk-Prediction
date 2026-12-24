import os,csv,subprocess,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
P=Path('private');P.mkdir(exist_ok=True)
def q(db,stmt,file=None):
 sql="BEGIN READ ONLY; SET LOCAL statement_timeout='900s'; COPY ("+stmt+") TO STDOUT WITH CSV HEADER;ROLLBACK;"
 service=os.environ['AIS_MIMIC_SERVICE' if db=='M' else 'AIS_EICU_SERVICE']
 if not service.replace('_','').replace('-','').isalnum():raise ValueError('Invalid service name')
 r=subprocess.run(['psql','-Xqw','-v','ON_ERROR_STOP=1','-d','service='+service],input=sql.encode(),capture_output=True,timeout=920,env={**os.environ,'PGCLIENTENCODING':'UTF8'})
 if r.returncode:print(r.stderr.decode(errors='ignore').splitlines()[0][:160]);raise RuntimeError('只读提取失败')
 if file:(P/(db+file+'.csv')).write_bytes(r.stdout);print(db,file,len(r.stdout),flush=True)
 else:print("Query completed; row display suppressed.")
m="""with dx as materialized (select subject_id,hadm_id from mimiciv_hosp.diagnoses_icd group by 1,2 having bool_or((icd_version=10 and upper(trim(icd_code)) like 'I63%') or (icd_version=9 and trim(icd_code)~'^(433[012389]1|434[019]1)$')) and not bool_or(seq_num=1 and upper(trim(icd_code))~'^(I6[012]|43[012])')), w as materialized (select distinct on(s.subject_id) s.subject_id,s.stay_id,s.hadm_id,s.intime,s.outtime,a.admittime,a.dischtime,a.deathtime,a.hospital_expire_flag from dx join mimiciv_icu.icustays s using(subject_id,hadm_id) join mimiciv_hosp.admissions a using(subject_id,hadm_id) join mimiciv_hosp.patients p using(subject_id) where p.anchor_age+extract(year from a.admittime)-p.anchor_year>=18 and s.outtime>s.intime order by s.subject_id,s.intime,s.stay_id) """
