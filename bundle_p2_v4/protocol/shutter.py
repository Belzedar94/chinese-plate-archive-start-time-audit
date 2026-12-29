"""When was the shutter open? Pixels of the scan along the paths of known asteroids (amendment 10).
An asteroid moves along its path at a known speed, so the brightness along the path is a record of the open shutter, minute by minute.
data/strips.npz: one strip per asteroid, 1 arcsec per pixel, 71 lines from 35 arcsec on one side of the path to 35 on the other."""
import os
import numpy as np
import table as T
SEEING, PAUSE, SHORT = 2.0, 20., 10.                          # Gaussian width of a star image in arcsec, pause and second exposure in minutes
GRID = np.arange(-40, 61)                                     # tried middles of the line, minutes after START_O
SIDE = (-26, -14, 14, 26)                                     # control paths beside the asteroid, arcsec


def load(path=None):
    """file name -> list of (pixels, minutes after START_O along the strip, speed in arcsec per minute, line of the Minor Planet Center)"""
    out = {}
    with np.load(path or os.path.join(T.HERE, 'data', 'strips.npz'), allow_pickle=False) as z:
        for k in sorted(z.files):
            n, i, what = k.split('|')
            if what == 'pixels':
                a = z[f'{n}|{i}|along']
                S = z[k].astype('f8')
                out.setdefault(n, []).append((S, (a[0] + np.arange(S.shape[1])) / a[1] + a[2], float(a[1]), str(z[f'{n}|{i}|record'])))
    return out


def profile(S, at=0):
    """brightness along a path, 7 arcsec wide, minus the median of the sky beside it"""
    y = np.arange(-35, 36)
    return S[abs(y - at) <= 3].mean(0) - np.median(S[(abs(y - at) > 9) & (abs(y) <= 35)], 0)


def model(t, w, d, e, second):
    """line of e minutes with its middle at d, and a second exposure of 10 minutes after a pause of 20, blurred like a star"""
    from scipy.special import erf
    s = SEEING * 2**.5 / w
    box = lambda a, b: (erf((t - a) / s) - erf((t - b) / s)) / 2
    m = box(d - e / 2, d + e / 2)
    return m + box(d + e / 2 + PAUSE, d + e / 2 + PAUSE + SHORT) if second else m


def score(t, f, w, e, second):
    """ln L for every middle in GRID against a flat profile. Only the shape counts: the height of the line and of the sky are free, the noise is taken from the misfit itself"""
    k = (t >= -e / 2 - 30) & (t <= e + 60)
    t, f = t[k], np.clip(f[k], *np.percentile(f[k], [2, 98]))
    f = f - f.mean()
    n, out = len(t) / (2.355 * SEEING), []
    for d in GRID:
        m = model(t, w, d, e, second)
        m = m - m.mean()
        r = (f @ m) / np.sqrt((f @ f) * (m @ m)) if m.any() and f.any() else 0.
        out.append(-n / 2 * np.log(1 - max(r, 0.)**2))
    return np.array(out)


def plate(strips, e, second, at=0):
    return sum(score(t, profile(S, at), w, e, second) for S, t, w, _ in strips)


def best(L):
    """best middle and the half width of the range within 0.5 of the top"""
    i = int(L.argmax())
    k = np.where(L >= L[i] - .5)[0]
    return int(GRID[i]), float(GRID[k[-1]] - GRID[k[0]] + 1) / 2


def near(L, d, width=4):
    return float(L[abs(GRID - d) <= width].max())


def results(P, path=None):
    Q, out = {p['name']: p for p in P}, []
    for n, s in load(path).items():
        p = Q[n]
        e = p['exp']
        short = p['tel'] == '09' and e <= 45                  # the habit of a second exposure is known on this telescope only
        L = plate(s, e, short)
        d, err = best(L)
        side = [plate(s, e, short, a) for a in SIDE]
        out.append(dict(filename=n, plate=p['plate'], date=p['date'], START_O=p['start'], exposure_min=e, asteroids=len(s), middle_after_START_O_min=d, error_min=err, ln_l=round(float(L.max()), 1), ln_l_middle_minus_start=round(near(L, 0) - near(L, e / 2), 1),
                        ln_l_with_minus_without_second_exposure=round(near(plate(s, e, True), 0) - near(plate(s, e, False), 0), 1), ln_l_on_paths_beside=' '.join('%.1f' % x.max() for x in side)))
    return out


def curve(P, strips, e, grid=np.arange(-60, 91, 2.)):
    """mean brightness along the paths of all asteroids of a plate, each scaled to its own line, on a common scale of minutes after START_O"""
    A = []
    for S, t, w, _ in strips:
        f = profile(S)
        k = abs(t) <= e / 2 - 3
        h = np.median(f[k])
        if h > 0:
            A.append(np.interp(grid, t, f / h, left=np.nan, right=np.nan))
    return grid, np.nanmedian(np.array(A), 0) if A else None, len(A)
