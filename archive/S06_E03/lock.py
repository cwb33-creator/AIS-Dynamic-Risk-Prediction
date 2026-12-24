from pathlib import Path
import os,hashlib,json,datetime,shutil
os.chdir(Path(__file__).resolve().parent)
L=Path('锁定')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def guard():
 for f,h in json.loads((L/'manifest.json').read_text()).items():assert sha(L/f)==h
if __name__=='__main__':
 L.mkdir();(L/'private').mkdir()
 for f in ['E03.md','private/E03.csv','准入核查.csv','覆盖与风险.csv','audit.py','gate.py','source.py','fallback.py','lock.py']:shutil.copyfile(f,L/f)
 src=Path('../S06_E02_run')
 m=(src/'model.py').read_text(encoding='utf-8-sig');s=(src/'scores.py').read_text(encoding='utf-8-sig')
 (L/'method.py').write_text('import numpy as np\n'+m[m.index('def sig'):m.index('class Data')]+m[m.index('def fit'):m.index('def train')]+s[s.index('met='):],encoding='utf8')
 (L/'确认.md').write_text(str(datetime.datetime.now().astimezone())+' E03 v1.0 按原草案原文锁定。研究者在会话确认伦理和数据使用许可覆盖并同意锁定、训练和验证。运动分项采用12小时。配对差为扩展减参照，百分位区间，随机种子31027。\n'+str({d:sha('private/'+d+'gc.csv') for d in 'ME'}),encoding='utf8')
 (L/'manifest.json').write_text(json.dumps({str(f.relative_to(L)):sha(f) for f in L.rglob('*') if f.is_file()}))
 guard();print('locked')
