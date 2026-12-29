"""Trails of known asteroids on scans (amendment 9). An asteroid draws a short line while the shutter is open. The middle of the line is where it stood in the middle of the exposure.
The published place and the motion from the orbit tell at which minute after START_O the asteroid stood at any point of its path. So the line itself shows whether START_O is its middle or its start.
The published time is used only together with its own place. Both readings, middle and start, get the same room."""
import math
from collections import defaultdict
import numpy as np
import published, table as T
ACROSS, BLUR, REACH = 5., 6., 10.                            # arcsec beside the path, width of a star image, minutes beyond both readings
LEAST, MOST = .6, 1.5                                         # length of the line against speed times exposure plus blur
SHIFTS = [(300 * math.cos(k * math.pi / 4), 300 * math.sin(k * math.pi / 4)) for k in range(8)]


def pause(e):
    """minutes from START_O (as the middle) to the middle of a second exposure of 10 minutes, 20 minutes after the first one"""
    return e / 2 + 25


def look(s, v, q, e, shift=(0., 0.)):
    """s: sources as (east, north, length, width, angle), arcsec from the published place. v: motion in arcsec per minute, q: published time after START_O, e: exposure, both in minutes.
    Returns the minute of the middle of the line (or None) and whether a shorter mark follows at the place of a second exposure"""
    w = math.hypot(*v)
    x = s[:, :2] - np.array(shift)
    t, across = x @ v / w**2 + q, x @ np.array([-v[1], v[0]]) / w
    near = abs(across) <= ACROSS
    long = s[:, 2] / (w * e + BLUR)
    turn = abs((s[:, 4] - math.degrees(math.atan2(v[1], v[0])) + 90) % 180 - 90)
    ok = near & (t >= -e / 2 - REACH) & (t <= e + REACH) & (long >= LEAST) & (long <= MOST) & ((turn <= 30) | (s[:, 2] < 1.5 * s[:, 3]))
    if not ok.any():
        return None, False
    k = np.where(ok)[0]
    k = k[np.argmin(abs(np.log(long[k])))]
    second = near & (abs(t - pause(e)) <= 5) & (s[:, 2] < s[k, 2])
    return float(t[k]), bool(second.any())


def plates(P, rows=None):
    """one entry per scan: lines found, their middle after START_O, second marks, and the same at places moved by 5 arcmin"""
    Q, S = {p['name']: p for p in P}, defaultdict(list)
    for r in rows if rows is not None else T.read('trail_sources.csv'):
        S[r['filename'], r['mpc_record']].append([float(r[k]) for k in ('east_arcsec', 'north_arcsec', 'length_arcsec', 'width_arcsec', 'angle_deg')])
    G = defaultdict(list)
    for r in published.load():
        k = r['filename'], r['mpc_record']
        if k in S and r['speed'] and r['speed'] > .25 and r['miss'] < 30:
            G[r['filename']].append((np.array(S[k]), np.array([float(r['orbit_motion_east_arcsec_per_min']), float(r['orbit_motion_north_arcsec_per_min'])]), r))
    out = []
    for n, L in sorted(G.items()):
        p = Q[n]
        q = lambda r: (r['jd'] - p['j'] - p['h'] / 24) * 1440
        a = [look(s, v, q(r), p['exp']) for s, v, r in L]
        c = [look(s, v, q(r), p['exp'], d) for s, v, r in L for d in SHIFTS]
        t = [x for x, _ in a if x is not None]
        m = float(np.median(t)) if t else None
        out.append(dict(filename=n, plate=p['plate'], date=p['date'], START_O=p['start'], exposure_min=p['exp'], asteroids=len(a), lines=len(t), middle_after_START_O_min=m, error=float(1.2533 * 1.4826 * np.median(abs(np.array(t) - m)) / math.sqrt(len(t))) if len(t) > 2 else None,
                        START_O_is='' if not t else 'middle' if abs(m) < abs(m - p['exp'] / 2) else 'start', second_marks=sum(y for _, y in a), moved_places=len(c), lines_at_moved_places=sum(x is not None for x, _ in c), second_marks_at_moved_places=sum(y for _, y in c)))
    return out
