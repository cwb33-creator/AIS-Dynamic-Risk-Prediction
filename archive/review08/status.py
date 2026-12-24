from base import *
q('M',"select wait_event,now()-query_start,position('prescriptions' in query),position('sofa' in query) from pg_stat_activity where state='active' and pid<>pg_backend_pid() and datname='mimic' and query like 'COPY%'")
q('M',"select count(*),count(respiration_24hours),count(liver_24hours),count(sofa_24hours) from mimiciv_derived.sofa tablesample system(1)")
