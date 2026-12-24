from pathlib import Path
import docx,hashlib,json,csv,zipfile,re
from pypdf import PdfReader
def read(p):return list(csv.DictReader(open(p+'.csv',encoding='utf-8-sig')))
base=Path('../../..')
def guard():
 for p in ['S06_v01/锁定/SHA256.json','S06_E02_run/锁定/SHA256.json','S06_E03/锁定/manifest.json','S06_E03/结果核验.json']:
  for k,h in json.loads((base/p).read_text(encoding='utf-8-sig')).items():assert hashlib.sha256((base/p).parent.joinpath(k).read_bytes()).hexdigest()==h
guard()
