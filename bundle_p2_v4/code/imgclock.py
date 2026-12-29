"""Blind asteroid clock for one scan. It gets the sources that are no star, the predicted places of the asteroids in a window of two years,
and the length of the exposure. It never reads the recorded date and knows nothing of day and night: every 10 minutes of the window are tried.
Score and reporting rule follow Bloom (2026), equations 1 and 2, in our own code: ln L = sum over asteroids of ln(1 - p + p q).
Added here: angle and length of the trail, and the drift of the telescope as seen in the images of the stars."""
import numpy as np
from scipy.spatial import cKDTree
STEP = 10 / 1440
NODES = np.array([-.6, -.3, 0, .3, .6])                       # days around the middle of a night at which places are given
CONF = {'BJ03': (3.0, 16.3), 'BJ04': (3.5, 16.3), 'ZT09': (3.0, 15.5), 'ZT10': (3.0, 15.0), 'ZT11': (3.5, 15.0)}   # position error in arcsec, faint limit
A0, A1, S0, S1, FLOOR, M1 = 6.0, 150.0, 1.5, 0.18, 0.05, 0.8  # widths for angle, length and brightness


def lag(u):
    u = np.atleast_1d(u)
    return np.array([np.prod([(u - NODES[j]) / (NODES[i] - NODES[j]) for j in range(5) if j != i], 0) for i in range(5)])


def pdet(V, vlim):
    return 0.02 + 0.75 / (1 + np.exp((V - vlim + 0.7) / 0.35))


class Plate:
    """ms: middle of each night. K: night, X: places at NODES in arcsec from the centre, v: magnitude, names: one entry per asteroid and night"""

    def __init__(s, ms, K, X, v, tel, exposure, half, names):
        s.exposure = exposure
        s.ms, s.K, s.X, s.v, s.half, s.names = ms, K, np.asarray(X, 'f8'), v, np.asarray(half, 'f8'), names
        s.sig, vlim = CONF[tel]
        s.rmax, s.p = 5 * s.sig, pdet(v, vlim)
        u = s.u = np.arange(-72, 72) * STEP
        s.nt = len(u)
        o = np.argsort(K, kind='stable')
        lo, hi = (np.searchsorted(K[o], np.arange(len(ms)), side=q) for q in ('left', 'right'))
        P, Q, W, G = [], [], [], lag(u)
        for k in range(len(ms)):
            m = o[lo[k]:hi[k]]
            if len(m):
                x = np.einsum('it,iax->tax', G, s.X[:, m])
                a, b = np.nonzero((np.abs(x) < s.half).all(2))
                P.append(x[a, b])
                Q.append(m[b].astype('i4'))
                W.append((k * s.nt + a).astype('i4'))
        s.pos, s.ast, s.ti = np.concatenate(P), np.concatenate(Q), np.concatenate(W)
        s.T = (ms[:, None] + u).ravel()
        s.mot = (s.X[3] - s.X[1]) / .6 * exposure / 86400

    def prep(s, D):
        """D: x, y, angle, length, brightness of the sources"""
        L, M, h = D[:, 3], D[:, 4], 2.0
        g = lambda x, w: np.exp(-.5 * (x / w)**2).sum() / (np.sqrt(2 * np.pi) * w)
        pl = np.array([g(L - v, h + .1 * v) for v in L]) / len(L)
        pm = np.array([g(M - v, .25) for v in M]) / len(M)
        return dict(tree=cKDTree(D[:, :2]), D=D, rho=len(D) / (4 * s.half.prod()), pl=pl, pm=pm)

    def lnl(s, pos, ast, G, dr):
        d, j = G['tree'].query(pos, distance_upper_bound=s.rmax)
        g, q, p, D = np.isfinite(d), np.zeros(len(d)), s.p[ast], G['D']
        j, mv, r2 = j[g], s.mot[ast[g]] + dr, np.sqrt(2 * np.pi)
        L, an = np.hypot(*mv.T), np.degrees(np.arctan2(mv[:, 1], mv[:, 0]))
        sa, sl = np.minimum(A0 + A1 / np.maximum(L, 2.), 70.), S0 * s.sig / 3 + S1 * L
        da, dl, dm = (D[j, 2] - an + 90) % 180 - 90, D[j, 3] - L, D[j, 4] - s.v[ast[g]]
        fa = FLOOR + (1 - FLOOR) * 180 / (r2 * sa) * np.exp(-da * da / (2 * sa * sa))
        fl = FLOOR + (1 - FLOOR) * np.exp(-dl * dl / (2 * sl * sl)) / (r2 * sl) / G['pl'][j]
        fm = FLOOR + (1 - FLOOR) * np.exp(-dm**2 / (2 * M1**2)) / (r2 * M1) / G['pm'][j]
        q[g] = np.exp(-d[g]**2 / (2 * s.sig**2)) / (2 * np.pi * s.sig**2 * G['rho']) * fa * np.minimum(fl, 50.) * np.minimum(fm, 50.)
        return np.log(1 - p + p * q), d

    def fine(s, G, k, t, dr):
        m = np.where(s.K == k)[0]
        x = np.einsum('it,iax->tax', lag(t - s.ms[k]), s.X[:, m])
        a, b = np.nonzero((np.abs(x) < s.half).all(2))
        l, d = s.lnl(x[a, b], m[b], G, dr)
        return np.bincount(a, l, minlength=len(t)), (a, m[b], l, d)

    def search(s, D, drift, refine=20):
        G, C = s.prep(D), []
        for sg in ((1, -1) if np.hypot(*drift) > 3 else (0,)):
            l = np.concatenate([s.lnl(s.pos[i:i + 100000], s.ast[i:i + 100000], G, sg * drift)[0] for i in range(0, len(s.pos), 100000)])   # in pieces, to save memory
            L, pk = np.bincount(s.ti, l, minlength=len(s.T)), []
            for i in np.argsort(-L, kind='stable')[:3000]:
                if all(abs(s.T[i] - s.T[j]) > .25 for j in pk):
                    pk.append(i)
                if len(pk) >= refine:
                    break
            for i in pk:
                k, t = i // s.nt, s.T[i] + np.arange(-8, 9) / 1440
                q, _ = s.fine(G, k, t, sg * drift)
                b = q.argmax()
                C.append((q[b], t[b], k, sg))
        C.sort(key=lambda r: -r[0])
        b = C[0]
        second = next((r for r in C[1:] if abs(r[1] - b[1]) > .25), (0., np.nan, 0, 0))
        t = b[1] + np.arange(-90, 91) / 1440
        q, _ = s.fine(G, b[2], t, b[3] * drift)
        w = np.exp(q - q.max())
        w /= w.sum()
        mu = (w * t).sum()
        _, (_, m, l, d) = s.fine(G, b[2], np.array([b[1]]), b[3] * drift)
        hit = [i for i in range(len(m)) if d[i] < 3 * s.sig and l[i] > 1]
        return dict(lnl=float(b[0]), t=float(b[1]), mean=float(mu), error_min=float(np.sqrt((w * (t - mu)**2).sum()) * 1440), second=float(second[0]), nmatch=len(hit), names=[str(s.names[m[i]]) for i in range(len(m)) if l[i] > 1])


def broken(D, half, seed):
    """15 scrambled lists: 3 mirror images times 5 shifts, angles mirrored as well"""
    rng, h = np.random.default_rng(seed), np.asarray(half)
    for sx, sy in ((-1, 1), (1, -1), (-1, -1)):
        for _ in range(5):
            r, a, q = rng.uniform(300, 900), rng.uniform(0, 2 * np.pi), D.copy()
            q[:, :2] = (D[:, :2] * [sx, sy] + [r * np.cos(a), r * np.sin(a)] + h) % (2 * h) - h
            q[:, 2] = (D[:, 2] * sx * sy) % 180
            yield q


def run(P, D, drift, seed):
    r = P.search(D, drift)
    r['scrambled'] = max(P.search(q, drift, refine=6)['lnl'] for q in broken(D, P.half, seed))
    r['reported'] = bool(r['nmatch'] >= 1 and r['lnl'] - r['second'] >= 4 and r['lnl'] >= r['scrambled'])
    return r


def at_detail(P, G, drift, t, width=15):
    """best score within width minutes of one given moment, matched count, matched asteroid names, and whether t lies inside the search window."""
    k, q = int(np.argmin(abs(P.ms - t))), t + np.arange(-width, width + 1) / 1440
    in_window = bool(abs(P.ms[k] - t) <= .51)
    if not in_window or not (P.K == k).any():
        return 0., 0, (), in_window
    best = (0., 0, ())
    for sg in ((1, -1) if np.hypot(*drift) > 3 else (0,)):
        l, _ = P.fine(G, k, q, sg * drift)
        i = int(l.argmax())
        if l[i] > best[0]:
            _, (_, m, ll, d) = P.fine(G, k, q[i:i + 1], sg * drift)
            hit = (d < 3 * P.sig) & (ll > 1)
            names = tuple(str(P.names[m[idx]]) for idx in np.flatnonzero(hit))
            best = (float(l[i]), int(hit.sum()), names)
    return best[0], best[1], best[2], True


def at(P, G, drift, t, width=15):
    """best score within width minutes of one given moment, and the number of asteroids matched there."""
    s, n, _, _ = at_detail(P, G, drift, t, width=width)
    return s, n
