"""Offline synthetic verification. Never reads study inputs or writes model files to the repository."""
from pathlib import Path
import os, subprocess, sys, tempfile, json
import numpy as np
from method import fit, sig, score

ROOT = Path(__file__).resolve().parents[1]

def fixture(n, seed):
    rng = np.random.default_rng(seed)
    person = np.repeat(np.arange(n), 2)
    hr, rr, spo, cr, pressure, gcs, trend = rng.normal(size=(7, len(person)))
    hour = np.tile([6, 12, 24, 48], len(person)//4+1)[:len(person)]
    x = np.column_stack([80+12*hr, 20+4*rr, np.clip(96+2*spo, 86, 100), hour,
                         cr, 8+pressure, np.clip(np.round(12+2*gcs), 3, 15)])
    y = (rng.random(len(person)) < sig(-1+0.3*rr-0.4*gcs+0.2*hr)).astype(int)
    return x, y, person % 5 + 1, person, trend

def native_check(x, y, fold, person, trend, expected):
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work/'private').mkdir()
        rng = np.random.default_rng(713)
        inner = rng.integers(1, 6, size=(1113, 5))[person]
        a = np.column_stack([person, fold, y, np.ones(len(y)), x[:, :4], trend, inner])
        np.savetxt(work/'private/M.txt', a, fmt=['%d']*4+['%.17g']*5+['%d']*5)
        compiler = Path(os.environ['WINDIR'])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
        subprocess.run([compiler, '/nologo', '/out:check.exe', ROOT/'archive/S06_v01/Train.cs'], cwd=work, check=True)
        subprocess.run([work/'check.exe', '0', '1'], cwd=work, check=True, stdout=subprocess.PIPE)
        raw = np.fromfile(work/'private/boot/0.bin', dtype='<f8')
        assert raw.size == 4*len(y)+126 and np.isfinite(raw).all()
        z = raw[:4*len(y)].reshape(-1, 4)
        np.testing.assert_allclose(z[:, 1], expected, atol=1e-7, rtol=0)
        assert np.all(z[:, 0] == 1) and np.all(z[:, 2:].std(axis=0)>0)

def main():
    x, y, fold, person, trend = fixture(1113, 716)
    ext, outcome, *_ = fixture(300, 717)
    report = {}
    for name, cols in [('M0', []), ('M1', [4]), ('M2', [5]), ('M3', [6])]:
        cols = [0, 1, 2, 3] + cols
        z = np.empty(len(y))
        for f in range(6):
            train = fold != f
            assert not np.intersect1d(person[train], person[~train]).size
            b = fit(x[train][:, cols], y[train], np.ones(train.sum()))
            if f:
                z[~train] = b[0] + x[~train][:, cols] @ b[1:]
            else:
                external = b[0] + ext[:, cols] @ b[1:]
        if name == 'M0' and '--native' in sys.argv:
            native_check(x, y, fold, person, trend, z)
        for key, target, lp in [('oof', y, z), ('external', outcome, external)]:
            stats = np.array(score(target, lp, np.ones(len(target))))
            assert np.isfinite(stats).all() and np.all((stats[:3]>=0)&(stats[:3]<=1))
            report[name+'_'+key] = stats.round(8).tolist()
    expected = Path(__file__).with_name('expected.json')
    if expected.exists():
        reference = json.loads(expected.read_text())
        assert report.keys() == reference.keys()
        for key in report:
            np.testing.assert_allclose(report[key], reference[key], atol=2e-7, rtol=0)
    print(json.dumps(report, sort_keys=True, indent=2))

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    main()