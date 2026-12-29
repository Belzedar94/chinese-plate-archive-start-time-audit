"""Star colours: the filter and emulsion of a plate from its own stars, the idea of Color Blind Date++ (Bloom 2026), own program.
The brightness on the plate follows G + k * (BP - RP). k is below zero for blue plates and above zero for yellow and red ones."""
import numpy as np


def term(pos, rest):
    """k, its error, number of stars. pos: x, y on the scan, rest: 0 brightness on the plate, 1 flags, 7 G, 8 BP, 9 RP.
    The star lists of the archive name column 8 phot_r_mean_mag and column 9 phot_b_mean_mag. The values are the other way round: column 8 is fainter than G on nearly all stars"""
    x, y, m, G, c = pos[:, 0], pos[:, 1], rest[:, 0].astype(float), rest[:, 7].astype(float), (rest[:, 8] - rest[:, 9]).astype(float)
    ok = (m < 90) & (rest[:, 1] < 8) & (G > 5) & (rest[:, 9] > 0) & (rest[:, 8] > 0) & (c > -.3) & (c < 3.5)
    x, y, m, G, c = (v[ok] for v in (x, y, m, G, c))
    if len(m) < 40:
        return None
    s = m <= np.percentile(m, 75)                              # the faint end is cut: the plate limit takes blue and red stars differently
    x, y, m, G, c = (v[s] for v in (x, y, m, G, c))
    if len(m) < 40:
        return None
    u = lambda v: (v - np.median(v)) / (np.percentile(v, 95) - np.percentile(v, 5) + 1e-9)
    X, Y, M = u(x), u(y), u(m)
    kn = np.quantile(M, np.linspace(0, 1, (4 if len(m) > 300 else 1) + 2))[1:-1]
    D = np.stack([np.ones_like(M), M, M**2, M**3] + [np.clip(M - q, 0, None)**3 for q in kn] + [X, Y, X * X, X * Y, Y * Y, c], 1)
    w = np.ones(len(m), bool)
    for _ in range(15):
        r = G - D @ np.linalg.lstsq(D[w], G[w], rcond=None)[0]
        nw = abs(r) < 3 * (1.4826 * np.median(abs(r[w])) + 1e-6)
        if (nw == w).all():
            break
        w = nw
    if w.sum() < 40:
        return None
    co = np.linalg.lstsq(D[w], G[w], rcond=None)[0]
    r = G[w] - D[w] @ co
    cov = np.linalg.pinv(D[w].T @ D[w]) * np.var(r) * w.sum() / (w.sum() - D.shape[1])
    return float(-co[-1]), float(np.sqrt(cov[-1, -1])), int(w.sum())
