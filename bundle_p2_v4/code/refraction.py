"""The refraction clock. The air lifts every star towards the zenith by about 58 arcsec times tan z.
Across a plate this squeezes the field along the vertical by A tan^2 z. Size and direction of the squeeze give the direction
of the zenith and with the known position of the field the sidereal time in the middle of the exposure.
squeeze(): from pixel positions and Gaia positions to the squeeze (e1, e2). chi2(), blind(): from the squeeze to star time.
Neither the recorded date nor the recorded time is used here. The year in the file name moves the stars by their proper motions."""
import numpy as np
LAT = {'SH': 31.096, 'BJ': 40.396, 'ZT': 32.067, 'YN': 25.025, 'QD': 36.07}
LON = {'SH': 121.187, 'BJ': 117.577, 'ZT': 118.821, 'YN': 102.788, 'QD': 120.32}
AIR = {'SH': 2.80e-4 * 1.02, 'QD': 2.80e-4 * 1.01, 'BJ': 2.80e-4 * .91, 'ZT': 2.80e-4 * .98, 'YN': 2.80e-4 * .79}
BB = 1.15e-3
SYS, REL, ESC = 1.3e-5, .04, 1.4        # fixed on the development plates, protocol 2


def year_of(name):
    """middle of the year in the file name of the scan, 1960 if there is none"""
    return 1900.5 + (int(name[2:4]) if name[2:4].isdigit() else 60)


def gmst(jd):
    return (280.46061837 + 360.98564736629 * (jd - 2451545.0)) % 360


def tanp(ra, de, ra0, de0):
    ra, de, ra0, de0 = map(np.radians, (ra, de, ra0, de0))
    c = np.sin(de0) * np.sin(de) + np.cos(de0) * np.cos(de) * np.cos(ra - ra0)
    return np.cos(de) * np.sin(ra - ra0) / c, (np.cos(de0) * np.sin(de) - np.sin(de0) * np.cos(de) * np.cos(ra - ra0)) / c


def centre(px, py, cx, cy, ra, de):
    r = np.radians(ra)
    ra0, de0 = np.degrees(np.arctan2(np.median(np.sin(r)), np.median(np.cos(r)))) % 360, np.median(de)
    for _ in range(3):
        X, Y = tanp(ra, de, ra0, de0)
        u, v = (px - cx) / 1e4, (py - cy) / 1e4
        D = np.stack([np.ones_like(u), u, v, u * u, u * v, v * v], 1)
        w = np.ones(len(u), bool)
        for _ in range(4):
            a, *_ = np.linalg.lstsq(D[w], X[w], rcond=None)
            b, *_ = np.linalg.lstsq(D[w], Y[w], rcond=None)
            r = np.hypot(X - D @ a, Y - D @ b)
            w = r < 5 * np.median(r[w])
        de0, ra0 = de0 + np.degrees(b[0]), (ra0 + np.degrees(a[0]) / np.cos(np.radians(de0))) % 360
    return ra0, de0


def fit(pos, rest, epoch, order):
    x, y, ra, de = pos.T
    m, _, _, _, _, pa, pd, G, R, B = rest.astype('f8').T
    ok = (np.abs(pa) < 300) & (np.abs(pd) < 300) & (B > 0) & (R > 0)
    x, y, ra, de, pa, pd, G, c = [q[ok] for q in (x, y, ra, de, pa, pd, G, B - R)]
    if len(x) < 60:
        return None
    cx, cy, dt = (x.max() + x.min()) / 2, (y.max() + y.min()) / 2, epoch - 2015.5
    de1 = de + pd * dt / 3.6e6
    ra1 = ra + pa * dt / 3.6e6 / np.cos(np.radians(de))
    ra0, de0 = centre(x, y, cx, cy, ra1, de1)
    X, Y = tanp(ra1, de1, ra0, de0)
    sc = np.percentile(np.hypot(X, Y), 90)
    X, Y = X / sc, Y / sc
    mm, cc = G - np.median(G), c - np.median(c)
    names = [(i, j) for i in range(order + 1) for j in range(order + 1 - i)]
    D = np.stack([X**i * Y**j for i, j in names] + [mm, mm * mm, mm * X, mm * Y, cc, cc * X, cc * Y], 1)
    n, p = D.shape
    if n < p + 20:
        return None
    w = np.ones(n, bool)
    k = np.clip(np.searchsorted(np.quantile(G, np.linspace(0, 1, 7)), G) - 1, 0, 5)
    W = np.ones(n)
    for it in range(10):
        Dw = D[w] * W[w, None]
        a, *_ = np.linalg.lstsq(Dw, x[w] * W[w], rcond=None)
        b, *_ = np.linalg.lstsq(Dw, y[w] * W[w], rcond=None)
        rx, ry = x - D @ a, y - D @ b
        s = np.array([1.4826 * np.median(np.abs(np.r_[rx[w & (k == q)], ry[w & (k == q)]])) if (w & (k == q)).sum() > 5 else np.nan for q in range(6)])
        s = np.maximum(np.where(np.isfinite(s), s, np.nanmax(s)), .02)
        W = 1 / s[k]
        nw = (np.abs(rx) < 3.5 * s[k]) & (np.abs(ry) < 3.5 * s[k])
        if it > 3 and (nw == w).all():
            break
        w = nw
    Dw = D[w] * W[w, None]
    C = np.linalg.inv(Dw.T @ Dw)
    chi = ((np.r_[rx[w], ry[w]] * np.r_[W[w], W[w]])**2).sum() / (2 * w.sum() - 2 * p)
    i, j = names.index((1, 0)), names.index((0, 1))
    J = np.array([[a[i], a[j]], [b[i], b[j]]]) / sc
    scl = np.sqrt(abs(np.linalg.det(J)))
    M = J.T @ J / scl**2
    return dict(ra0=float(ra0), de0=float(de0), e1=float((M[0, 0] - M[1, 1]) / 4), e2=float(M[0, 1] / 2), err=float(np.sqrt(C[i, i] * chi) / sc / scl / 2),
                stars=int(w.sum()), rms=float(np.sqrt(np.mean(np.r_[rx[w], ry[w]]**2)) / scl * 206265), radius=float(sc * 57.2958))


def squeeze(pos, rest, epoch):
    """first order for small fields or few stars, second order otherwise"""
    r = fit(pos, rest, epoch, 1)
    if r and not (r['radius'] < .6 or r['stars'] < 400):
        r = fit(pos, rest, epoch, 2) or r
    return r


def predicted(site, ra, de, lst):
    H, d, f = np.radians(np.asarray(lst, 'f8') - ra), np.radians(de), np.radians(LAT[site])
    cz = np.sin(f) * np.sin(d) + np.cos(f) * np.cos(d) * np.cos(H)
    te, tn = np.cos(f) * np.sin(H) / cz, (np.sin(f) * np.cos(d) - np.cos(f) * np.sin(d) * np.cos(H)) / cz
    t2 = te * te + tn * tn
    g = AIR[site] * (1 - 3 * BB * (1 + t2) + BB)
    return -g * (te * te - tn * tn) / 2, -g * te * tn, np.degrees(np.arcsin(cz))


def chi2(site, r, lst):
    e1, e2, al = predicted(site, r['ra0'], r['de0'], lst)
    v0 = SYS**2 + (ESC * r['err'])**2
    s2 = v0 + REL**2 * (e1 * e1 + e2 * e2)
    return np.where(al > 8, ((r['e1'] - e1)**2 + (r['e2'] - e2)**2) / s2 + np.log(s2 / v0), 1e4)


GRID = np.arange(0, 360, .25)


def blind(site, r):
    """best star time (degrees), its chi2 and the ranges with chi2 less than 9 above the best"""
    q = chi2(site, r, GRID)
    i, ok = int(q.argmin()), q - q.min() < 9
    if ok.all():
        iv = [(0., 360.)]
    else:
        iv = []
        for s in np.flatnonzero(ok & ~np.roll(ok, 1)):
            k = s
            while ok[(k + 1) % len(GRID)]:
                k += 1
            iv.append((float(GRID[s]), float(GRID[s] + (k - s) * .25)))
    return dict(lst=float(GRID[i]), chi=float(q[i]), ranges=iv, width=float(ok.sum() * .25))


def usable(r, b):
    return r['stars'] >= 60 and b['chi'] <= 9 and b['width'] < 180
