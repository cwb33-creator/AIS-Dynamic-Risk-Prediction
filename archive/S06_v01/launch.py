import subprocess,sys
p=[subprocess.Popen([sys.executable,'-B','-X','utf8','metrics.py',g]) for g in ['内部','外部','医院']]
assert all(x.wait()==0 for x in p)
