"""The year of a plate from the proper motions of its stars. One linear fit: smooth function of the place on the plate + terms for brightness and colour
= place in 2015.5 + time * proper motion. The recorded date is not used."""
import numpy as np
from refraction import tanp


def year(pos, rest, order=3):
    """pos: x, y on the plate, right ascension, declination of Gaia (2015.5). rest: see COLUMNS. returns epoch, its error, stars used"""
    x, y, ra, de = pos.T
    mag, flags, _, _, _, pa, pd, G, R, B = rest.astype('f8').T
    ok = (pa != 0) & (mag < 90) & (flags < 8) & (G > 5) & (B > 0) & (R > 0) & (np.hypot(pa, pd) < 300)
    x, y, ra, de, pa, pd, G, c = [q[ok] for q in (x, y, ra, de, pa, pd, G, B - R)]
    if len(x) < 60:
        return None
    wide = ra.max() - ra.min() > 180
    ra0, de0 = np.median(np.where(ra > 180, ra - 360, ra) if wide else ra), np.median(de)
    tan = lambda a, d: np.array(tanp(a, d, ra0, de0)) * 206264.80625
    X, Y = tan(ra, de)
    h = 1e-4                                                  # step in degrees per mas / yr for the direction of the motion
    U, V = (tan(ra + pa * h / np.cos(np.radians(de)), de + pd * h) - (X, Y)) / (h * 3.6e6)
    s = lambda v: (v - np.median(v)) / (np.percentile(v, 95) - np.percentile(v, 5) + 1e-9)
    a, b, m, c = s(x), s(y), s(G), s(c)
    D = np.stack([a**i * b**j for i in range(order + 1) for j in range(order + 1 - i)] + [m, m * m, m**3, m * a, m * b, c, c * a, c * b], 1)
    n, p = D.shape
    if 2 * n < 2 * p + 40:
        return None
    w, W = np.ones(n, bool), np.ones(n)
    for it in range(12):
        Dw = D[w] * W[w, None]
        q, _ = np.linalg.qr(Dw)

        def rest_of(v):
            v = v[w] * W[w]
            return v - q @ (q.T @ v)
        A, Z = np.r_[rest_of(U), rest_of(V)], np.r_[rest_of(X), rest_of(Y)]
        t = -(A @ Z) / (A @ A)
        r = [v - D @ np.linalg.lstsq(Dw, v[w] * W[w], rcond=None)[0] for v in (X + t * U, Y + t * V)]
        k = np.clip(np.searchsorted(np.quantile(G[w], np.linspace(0, 1, 9)), G) - 1, 0, 7)
        sg = np.array([1.4826 * np.median(np.abs(np.r_[r[0][w & (k == j)], r[1][w & (k == j)]])) if (w & (k == j)).sum() > 5 else 1. for j in range(8)])
        S = np.maximum(sg[k], .02)
        W = 1 / S
        nw = (np.abs(r[0]) < 3.5 * S) & (np.abs(r[1]) < 3.5 * S)
        if it > 4 and (nw == w).all():
            break
        w = nw
    z = np.r_[r[0][w] / S[w], r[1][w] / S[w]]
    return 2015.5 + t, float(np.sqrt((z @ z) / (2 * w.sum() - 2 * p - 1) / (A @ A))), int(w.sum())
