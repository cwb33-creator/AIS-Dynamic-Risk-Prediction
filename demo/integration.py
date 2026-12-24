"""Run archived analysis programs in an isolated, synthetic study tree."""
from check import ROOT, fixture, np, fit, sig, Path, sys, os, subprocess, tempfile, json
import hashlib, csv, shutil

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def run(root):
    for rel in ['core.py','extract_e.py','S06_E02_run/base.py','S06_E02_run/model.py',
                'S06_E02_run/freeze.py','S06_E03/run.py','S06_E03/lock.py','S06_E03/fallback.py']:
        (root/rel).parent.mkdir(exist_ok=True)
        shutil.copyfile(ROOT/'archive'/rel,root/rel)
    rows = []
    for d, seed in [('M',821),('E',822)]:
        x,y,fold,ids,_ = fixture(180,seed)
        z = np.zeros(len(y))
        if d == 'M':
            for f in range(6):
                tr = fold != f
                b = fit(x[tr,:4],y[tr],np.ones(tr.sum()))
                if not f:
                    full = b
                z[~tr] = b[0]+x[~tr,:4]@b[1:]
        else:
            z = full[0]+x[:,:4]@full[1:]
        for j,(hr,rr,spo,h,cr,pressure,gcs) in enumerate(x):
            rows.append(dict(库=d,id=ids[j],时点=int(h),hr=hr,rr=rr,spo=spo,候选=y[j],
                折=fold[j] if d=='M' else 0,pred=sig(z[j]),配对=int(j%7!=0),cr=2**cr,MAP2=10*pressure,
                总分12=gcs if j%9 else '',总分6=gcs if j%4 else '',运动12=min(6,gcs//3),
                站点=ids[j]%12,首项=['肾','药','死'][j%3] if y[j] else ''))
    for stage,name in [('S06_v01','fixture'),('S06_E02_run','研究快照'),('S06_E03','E03')]:
        work = root/stage
        lock = work/'锁定'
        src = lock/'private'/(name+'.csv')
        save(src,rows)
        files = {src.relative_to(lock).as_posix():digest(src)}
        if name=='E03':
            shutil.copyfile(ROOT/'demo/method.py',lock/'method.py')
            files['method.py']=digest(lock/'method.py')
        (lock/('manifest.json' if name=='E03' else 'SHA256.json')).write_text(json.dumps(files))
        if name=='fixture':
            save(work/'汇总/运行校验.csv',[{'文件':'锁定/private/fixture.csv','SHA256':digest(src)}])
            continue
        args = ['run.py'] if name=='E03' else ['-c',"import model as m; m.main(); (m.P/'boot').mkdir(); [m.boot(i) for i in range(1,11)]"]
        subprocess.run([sys.executable,'-B','-X','utf8',*args],cwd=work,check=True,
                       env=dict(os.environ,OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1'),stdout=subprocess.PIPE)
        if name!='E03':
            assert len(list((work/'private/boot').glob('*.npy')))==10
        else:
            with (work/'差值.csv').open(encoding='utf-8-sig') as fp:
                ci=list(csv.DictReader(fp))
            assert len(ci)==84 and all(int(r['次数'])>0 for r in ci)
        for path in sorted(work.rglob('*')):
            if path.suffix in ('.csv','.npy') and lock not in path.parents:
                print(path.name,digest(path))

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    with tempfile.TemporaryDirectory() as tmp:
        run(Path(tmp))