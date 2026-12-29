"""Pulsating stars as a clock (protocol 5). RR Lyrae stars run through their light curve in about half a day. The brightnesses are those of the published light curves
(DOI 10.12149/103032), the shape, period and epoch of every star come from Gaia DR3. One shift, common to all stars, is tested from -12 to +12 hours."""
import math, os
from collections import defaultdict
import numpy as np
import table as T
STEP = 5                                                      # minutes
GRID = np.arange(-720, 721, STEP)
NPH = 240                                                     # steps of phase
SPECIAL = {'BJ8603SD%d001' % k for k in (*range(2735, 2741), *range(2774, 2785), 2800)}
RATIO = np.arange(.8, 2.01, .2)                               # range on the plates against the range in G
MEAN = np.arange(-1., 1.01, .05)                              # mean brightness around the median, mag
NU = 4


def sun_delay(jd, ra, de):
    """light travel time to the Sun in days: earlier at the Sun if the star stands opposite the Sun"""
    n = jd - 2451545.0
    L, g = math.radians((280.460 + .9856474 * n) % 360), math.radians((357.528 + .9856003 * n) % 360)
    lam, e, R = L + math.radians(1.915 * math.sin(g) + .020 * math.sin(2 * g)), math.radians(23.439), 1.00014 - .01671 * math.cos(g)
    a, d = math.radians(ra), math.radians(de)
    x, y, z = R * math.cos(lam), R * math.sin(lam) * math.cos(e), R * math.sin(lam) * math.sin(e)          # Earth to Sun
    return -(x * math.cos(d) * math.cos(a) + y * math.cos(d) * math.sin(a) + z * math.sin(d)) * 499.004784 / 86400


def shape(s):
    """G light curve on NPH phases, phase 0 at the maximum, range 1, mean 0 (magnitudes: small is bright)"""
    q = [float(s[k]) if s[k] else 0. for k in ('r21', 'phi21', 'r31', 'phi31')]
    f = lambda x: np.cos(x) + q[0] * np.cos(2 * x + q[1]) + q[2] * np.cos(3 * x + q[3])
    x = np.arange(0, 2 * np.pi, 2 * np.pi / 7200)
    m = f(x)
    m = np.roll(m, -int(m.argmin()))[::7200 // NPH]
    return (m - m.mean()) / np.ptp(m)


def group_of(p):
    """from the records only"""
    if p['j'] is None or p['h'] is None or p['label'] or not p['exp'] or p['exp'] > 65 or p['name'] in SPECIAL:
        return None
    if p['site'] == 'BJ':
        return 'Xinglong'
    return 'Purple Mountain' if p['site'] == 'ZT' and T.middle_series(p) == 'middle' and p['series'] in ('SN', 'T', 'N') else None


def copied(P):
    """do the published light curves carry DATE_O and START_O of the plate records unchanged? In some files the field holds only the first 8 characters"""
    Q, R = {p['name']: p for p in P}, T.read('points.csv', os.path.join('data', 'pulsating'))
    clean = lambda v: '' if v == '-999' else v
    return sum(r['published_date'] in (Q[r['filename']]['date'], Q[r['filename']]['date'][:10]) and r['published_start'] in (clean(Q[r['filename']]['start']), clean(Q[r['filename']]['start'][:8])) for r in R), len(R)


def load(P):
    """per star: Gaia numbers and points (group, time as published + half the exposure for Xinglong, brightness, error)"""
    Q = {p['name']: p for p in P}
    S = {s['source']: dict(s, points=[]) for s in T.read('stars.csv', os.path.join('data', 'pulsating')) if s['in_release'] == 'yes'}
    for r in T.read('points.csv', os.path.join('data', 'pulsating')):
        p = Q[r['filename']]
        g, s = group_of(p), S[r['source']]
        if g and r['band'] == 'B' and float(r['sigma_mag']) <= .4:
            half = p['exp'] / 2880
            t = p['j'] + p['h'] / 24
            t += sun_delay(t, float(s['ra_deg']), float(s['dec_deg'])) + 60 / 86400
            s['points'].append((g, t + (half if g == 'Xinglong' else 0.), half if g != 'Xinglong' else 0., float(r['mag']), float(r['sigma_mag']), p['name']))
    return S


def tables(s, mag, sig, ratio):
    """ln likelihood of every point at every phase, for one range and all mean brightnesses"""
    sh, y, e = shape(s), mag - np.median(mag), np.hypot(sig, .1)
    model = (sh[:, None] * (float(s['g_range_mag']) * ratio) + MEAN[None, :]).astype('f4')
    return [-(NU + 1) / 2 * np.log1p(((y[i] - model) / e[i])**2 / NU) for i in range(len(y))]


def phase_table(s, t, L):
    """ln of the mean likelihood over the mean brightnesses, for every phase shift. t in days, L from tables()"""
    ph = ((t - float(s['epoch_bjd_minus_2455197_5']) - 2455197.5) / float(s['period_d'])) % 1
    l = np.zeros(L[0].shape)
    for i, k in enumerate(np.floor(ph * NPH).astype(int) % NPH):
        l[:NPH - k] += L[i][k:]
        l[NPH - k:] += L[i][:k]
    top = l.max(1)
    return np.log(np.exp(l - top[:, None]).mean(1)) + top


def phases(s, times, mag, sig, orders):
    """ln of the mean likelihood over range and mean brightness, for every set of times and every order of the brightnesses. One range after the other, to save memory"""
    out = np.full((len(times), len(orders), NPH), -np.inf)
    for ratio in RATIO:
        L = tables(s, mag, sig, ratio)
        for i, t in enumerate(times):
            for k, o in enumerate(orders):
                out[i, k] = np.logaddexp(out[i, k], phase_table(s, t, [L[j] for j in o]))
    return out - math.log(len(RATIO))


def spread(s, t):
    """by how much the star may be early or late, days: error of the Gaia period up to the mean date of the plates, and 0.03 d"""
    n = abs(float(np.mean(t)) - 2455197.5 - float(s['epoch_bjd_minus_2455197_5'])) / float(s['period_d'])
    return math.hypot(n * float(s['period_error_d']), .03)


def smooth(l, s, sd):
    """allow the star a delay of its own: normal with sd (days), one star in ten may be off by anything"""
    P = float(s['period_d'])
    d = (np.arange(NPH) - NPH // 2) / NPH
    w = sum(np.exp(-.5 * ((d + m) * P / sd)**2) for m in range(-4, 5))
    w /= w.sum()
    top = l.max()
    q = np.exp(l - top)
    r = np.real(np.fft.ifft(np.fft.fft(q) * np.conj(np.fft.fft(np.roll(w, -(NPH // 2))))))
    return np.log(.9 * np.maximum(r, 0) + .1 * q.mean()) + top


def curves(S, group, rng, trials):
    """sum of ln L over all stars for every common shift: first with the true brightnesses, then with the brightnesses of each star exchanged between its plates"""
    tot, n, points = np.zeros((trials + 1, len(GRID))), 0, 0
    for s in S.values():
        q = [x for x in s['points'] if x[0] == group]
        if len(q) < 5:
            continue
        t, m, e = (np.array([x[k] for x in q]) for k in (1, 3, 4))
        x, sd = GRID / 1440 / float(s['period_d']) * NPH, spread(s, t)
        orders = [rng.permutation(len(m)) if i else range(len(m)) for i in range(trials + 1)]
        for i, l in enumerate(phases(s, [t], m, e, orders)[0]):
            l = smooth(l, s, sd)
            tot[i] += np.interp(x % NPH, np.arange(NPH + 1), np.r_[l, l[0]])
        n, points = n + 1, points + len(q)
    return tot, n, points


def peak(c):
    """best shift and its error, from the curve near its top"""
    w = np.exp(c - c.max())
    k = abs(GRID - GRID[c.argmax()]) <= 120
    w = w * k / (w * k).sum()
    m = float((w * GRID).sum())
    return m, float(np.sqrt((w * (GRID - m)**2).sum()))


def together(S, least=4):
    """stars seen from both observatories: all points of a star at once, times as published (start + half the exposure, all read as universal time) against corrected times"""
    out = []
    for k, s in sorted(S.items()):
        a, b = ([x for x in s['points'] if x[0] == g] for g in ('Xinglong', 'Purple Mountain'))
        if len(a) < least or len(b) < least:
            continue
        m, e = (np.array([x[i] for x in a + b]) for i in (3, 4))
        times = [np.array([x[1] for x in a] + [x[1] + x[2] for x in b]), np.array([x[1] - 1 / 3 for x in a] + [x[1] for x in b])]
        v = [float(smooth(l[0], s, spread(s, t))[0]) for t, l in zip(times, phases(s, times, m, e, [range(len(m))]))]
        out.append((k, len(a), len(b), v[1] - v[0]))
    return out


def summary(P, trials=10):
    S, out, keep = load(P), {}, {}
    rng = np.random.default_rng(5)
    for g in ('Xinglong', 'Purple Mountain'):
        (c, *z), n, points = curves(S, g, rng, trials)
        m, e = peak(c)
        at = lambda v: float(c[np.flatnonzero(GRID == v)[0]])
        out[g] = dict(stars=n, points=points, best_shift_min=round(m, 1), error_min=round(e, 1), ln_l_over_universal_time=round(float(c.max()) - at(0), 1), ln_l_over_beijing_time=round(float(c.max()) - at(-480), 1), ln_l_over_the_mean=round(float(c.max() - c.mean()), 1), most_with_exchanged_brightnesses=round(max(float(q.max() - q.mean()) for q in z), 1), trials=trials)
        keep[g] = c - c.mean()
    q = together(S)
    out['published_light_curves'] = dict(stars=len(q), points=sum(x[1] + x[2] for x in q), sum_of_ln_l_corrected_minus_published=round(sum(x[3] for x in q), 1), stars_for_which_the_corrected_times_are_better=sum(x[3] > 0 for x in q), stars_with_a_clear_answer=sum(abs(x[3]) > 2 for x in q), of_these_for_the_corrected_times=sum(x[3] > 2 for x in q))
    return out, keep
