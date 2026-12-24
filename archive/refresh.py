from core import *
import hashlib,json
if '--extract' in sys.argv:
 for file in ['extract_m','mv','rrt','extract_e','extra','eckd']:
  subprocess.run([sys.executable,'-X','utf8',file+'.py'],check=True)
if '--extract' in sys.argv or '--features' in sys.argv:subprocess.run([sys.executable,'-X','utf8','features.py'],check=True)
for file in ['audit','qa','report']:
 subprocess.run([sys.executable,'-X','utf8',file+'.py'],check=True,stdout=subprocess.DEVNULL)
files=[*Path('汇总').glob('*.csv'),*P.glob('*.csv'),*P.glob('*.pkl'),Path('v01恢复审查.md'),*Path('.').glob('*.py')]
Path('本地校验.json').write_text(json.dumps({str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in files},ensure_ascii=False,indent=2),encoding='utf8')
print('QA OK')
