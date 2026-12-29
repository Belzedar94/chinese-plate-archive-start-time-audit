"""Test 7 of amendment 9: telescopes 10 and 11 of Purple Mountain around the change. The date comes from the archive.
At which minute between START_O - 30 and START_O + half the exposure + 30 do the known asteroids fit the scan best? Half the exposure later than START_O if that is the start, at START_O if that is the middle."""
import os
from collections import defaultdict
import numpy as np
import imgclock as C, table as T
FOLDER = os.path.join(T.HERE, 'data', 'minute_test')
MARGIN = 30


def names():
    return sorted(f[:-4] for f in os.listdir(FOLDER) if f.endswith('.npz'))


def load(name):
    with np.load(os.path.join(FOLDER, name + '.npz'), allow_pickle=False) as z:
        z = {k: z[k] for k in z.files}
    return C.Plate(z['ms'], z['K'], z['X'], z['v'], str(z['tel']), float(z['exposure']), z['half'], z['names']), z['D'].astype('f8'), z['drift'], int(z['seed'])


def scan(P, D, drift, t0, half_minutes):
    """score for every minute of the window: best score, weighted mean minute after START_O and its error, asteroids matched"""
    G, best = P.prep(D), None
    k, m = int(np.argmin(abs(P.ms - t0))), np.arange(-MARGIN, int(round(half_minutes)) + MARGIN + 1)
    if not (P.K == k).any():
        return 0., None, None, 0, []
    for sg in ((1, -1) if np.hypot(*drift) > 3 else (0,)):
        l, _ = P.fine(G, k, t0 + m / 1440, sg * drift)
        i = int(l.argmax())
        if best is None or l[i] > best[0]:
            w = np.exp(l - l.max())
            w /= w.sum()
            c = float((w * m).sum())
            _, (_, a, q, d) = P.fine(G, k, t0 + m[i:i + 1] / 1440, sg * drift)
            hit = (d < 3 * P.sig) & (q > 1)
            best = float(l[i]), c, float(np.sqrt((w * (m - c)**2).sum())), int(hit.sum()), [str(P.names[j]) for j in a[hit]]
    return best


def run(p):
    P, D, dr, seed = load(p['name'])
    t0 = p['j'] + p['h'] / 24
    s, c, e, n, who = scan(P, D, dr, t0, p['exp'] / 2)
    worst = max(scan(P, q, dr, t0, p['exp'] / 2)[0] for q in C.broken(D, P.half, seed))
    return dict(filename=p['name'], plate=p['plate'], date=p['date'], START_O=p['start'], exposure_min=p['exp'], series=p['series'] + (' before the change' if T.middle_series(p) == 'start' else ' after the change'), score=round(s, 1), best_scrambled=round(worst, 1), asteroids=n,
                counts='yes' if n >= 2 and s > worst else 'no', minute_after_START_O=None if c is None else round(c, 1), error_min=None if e is None else round(e, 1), names='; '.join(who))


def test(P):
    Q = {p['name']: p for p in P}
    L = [run(Q[n]) for n in names()]
    G = defaultdict(list)
    for r in L:
        if r['counts'] == 'yes':
            G[r['series']].append((r['minute_after_START_O'] / (r['exposure_min'] / 2), max(r['error_min'], 1.5) / (r['exposure_min'] / 2)))
    out = {}
    for k, v in sorted(G.items()):
        f, e = np.array(v).T
        w = 1 / e**2
        m, s = (w * f).sum() / w.sum(), w.sum()**-.5
        out[k] = dict(plates=len(v), fraction=round(float(m), 2), error=round(float(s * max(1, (((f - m)**2 * w).sum() / max(1, len(v) - 1))**.5)), 2))
    return L, out
