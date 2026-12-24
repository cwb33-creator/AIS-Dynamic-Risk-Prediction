from core import *
q('M',"""select state,wait_event,left(query,45),position('cross join lateral' in query),now()-query_start elapsed from pg_stat_activity where datname='mimic' and pid!=pg_backend_pid() and state='active'""")
