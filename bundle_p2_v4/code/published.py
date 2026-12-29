"""Published asteroid positions against START_O: is START_O the start or the middle, and were the published times right?
The table holds the raw 80 column line of the Minor Planet Center and the place our orbit gives for the published time. Everything else is computed here."""
import datetime as dt, math, re
from collections import defaultdict
import numpy as np
import table as T
LINE = re.compile(r'^.{14}[A ](\d{4}) (\d\d) (\d\d(?:\.\d+)?) *$')
_cache = []


def sexagesimal(s):
    """three fields. The last number given carries the fraction of its own unit: '09 46.9' is 9 and 46.9 minutes"""
    q = s.split()
    if not 2 <= len(q) <= 3 or any('.' in x for x in q[:-1]):
        raise ValueError(f'not a position: {s!r}')
    return sum(float(x) / 60**i for i, x in enumerate(q))


def parse(l):
    """one line: Julian date (UT), right ascension and declination in degrees (J2000), station"""
    m = LINE.match(l[:32])
    if not m or len(l) != 80:
        raise ValueError(f'not a line of the Minor Planet Center: {l!r}')
    jd = dt.date(int(m[1]), int(m[2]), 1).toordinal() + 1721424.5 + float(m[3]) - 1
    return jd, 15 * sexagesimal(l[32:44]), (-1 if l[44] == '-' else 1) * sexagesimal(l[45:56]), l[77:80]


def load():
    """rows with the time after START_O in minutes, and against the orbit: time error, distance across the track, speed"""
    if _cache:
        return _cache
    rows = T.read('published_positions.csv')
    for r in rows:
        r['jd'], r['ra'], r['de'], r['station'] = parse(r['mpc_record'])
        r['time_error'] = r['speed'] = r['miss'] = None
        if r['orbit_ra_deg']:
            a, d, v = float(r['orbit_ra_deg']), float(r['orbit_dec_deg']), np.array([float(r['orbit_motion_east_arcsec_per_min']), float(r['orbit_motion_north_arcsec_per_min'])])
            x = np.array([((r['ra'] - a + 180) % 360 - 180) * math.cos(math.radians(r['de'])), r['de'] - d]) * 3600
            r['speed'], r['miss'] = float(np.hypot(*v)), float(np.hypot(*x))
            r['time_error'] = float(x @ v / (v @ v)) if r['speed'] else None
    _cache.extend(rows)
    return _cache


def med(v):
    v = np.array(v)
    m = float(np.median(v))
    return m, float(1.2533 * 1.4826 * np.median(abs(v - m)) / np.sqrt(len(v)))


def groups(P, shift=0.):
    """per telescope of Purple Mountain: plates (exposure at least 10 min) whose published time equals START_O (A) or START_O + EXP_O / 2 (B).
    A position that would fit A on one plate and B on another (two exposures side by side) says nothing and is left out."""
    Q = {p['name']: p for p in P}
    hit = defaultdict(list)
    for r in load():
        p = Q[r['filename']]
        if p['site'] != 'ZT' or not p['exp']:
            continue
        q = (r['jd'] - p['j'] - p['h'] / 24) * 1440 - shift
        for k, off in (('A', 0.), ('B', p['exp'] / 2)):
            if abs(q - off) < .6:
                hit[r['mpc_record']].append((k, p, r))
    A, B = defaultdict(list), defaultdict(list)
    for v in hit.values():
        if len({k for k, _, _ in v}) > 1:
            continue
        for k, p, r in v:
            if p['exp'] < 10:
                continue
            ok = r['time_error'] is not None and r['speed'] > .25 and r['miss'] < 30
            (A if k == 'A' else B)[p['tel']].append((p['name'], p['date'], r['time_error'] if ok else None, p['exp'] / 2))
    return A, B


def fits(q, e, second):
    """names of the moments that a published time q minutes after START_O can stand for. e: exposure in minutes"""
    out = set()
    if abs(q) < .6:
        out.add('at START_O')
    if abs(q - e / 2) < .6:
        out.add('half later')
    if abs(q + e / 2) < .6:
        out.add('half earlier')
    if second and abs(q - (e / 2 + 25 if e <= 45 else e / 2 - 5)) < .6:
        out.add('second exposure')
    return out


def readings(P):
    """amendment 9: what the published positions of a plate say by themselves.
    file name -> (clock, 'middle' / 'start' / 'start, or end of the line', reason). Positions that fit START_O on one plate and START_O + half the exposure on another say nothing"""
    Q, hit = {p['name']: p for p in P}, defaultdict(list)
    far = {h[0] for h in against_horizons('comets') if h[2] > 30}   # a comet far from the place of JPL Horizons
    for r in load():
        p = Q[r['filename']]
        if r['mpc_record'] not in far and p['exp'] and p['exp'] >= (10 if p['site'] == 'ZT' else 4):
            for c, h in (('UT', 0), ('BT', 8)) if p['site'] != 'ZT' else (('UT', 0),):
                for k in fits((r['jd'] - p['j'] - (p['h'] - h) / 24) * 1440, p['exp'], p['site'] == 'ZT' and p['tel'] == '09'):
                    hit[r['mpc_record']].append((k, c, p['name']))
    own = defaultdict(set)
    for v in hit.values():
        k = {x[0] for x in v}
        if {'at START_O', 'half later'} <= k:
            continue
        if 'second exposure' in k and len(k) > 1:            # the plain reading comes first
            v = [x for x in v if x[0] != 'second exposure']
        for x in v:
            own[x[2]].add(x[:2])
    out = {}
    for n, v in own.items():
        clock = {c for _, c in v}
        k = {x for x, _ in v}
        if len(clock) > 1:
            continue
        c = clock.pop()
        if 'at START_O' in k and 'half later' not in k:
            out[n] = c, 'middle', 'published position'
        elif {'half later', 'half earlier'} <= k and 'at START_O' not in k:
            out[n] = c, 'middle', 'published positions at both ends of the line'
        elif k == {'half later'}:
            out[n] = c, 'start, or end of the line', 'published position'
        elif k == {'second exposure'}:
            out[n] = c, 'middle', 'published position of a second exposure'
    return out


def second_exposures(P):
    """telescope 09: positions and plates that fit a second exposure of 10 minutes after a pause of 20, if START_O is the middle, and the same if START_O were the start. With time errors against the orbits"""
    Q, out = {p['name']: p for p in P}, {}
    A = defaultdict(set)
    for r in load():
        p = Q[r['filename']]
        if p['site'] == 'ZT' and p['tel'] == '09' and p['exp'] and p['exp'] >= 10:
            for k in fits((r['jd'] - p['j'] - p['h'] / 24) * 1440, p['exp'], False):
                A[r['mpc_record']].add(k)
    for name, off in (('START_O_is_the_middle', 0.), ('START_O_is_the_start', .5)):
        rec, pl, e = set(), set(), {}
        for r in load():
            p = Q[r['filename']]
            if p['site'] != 'ZT' or p['tel'] != '09' or not p['exp'] or p['exp'] < 10 or A[r['mpc_record']]:
                continue
            q = (r['jd'] - p['j'] - p['h'] / 24) * 1440 - off * p['exp']
            if 'second exposure' in fits(q, p['exp'], True):
                rec.add(r['mpc_record'])
                pl.add(p['name'])
                if r['time_error'] is not None and r['speed'] > .25 and r['miss'] < 30:
                    e[r['mpc_record']] = r['time_error']
        m = med(list(e.values())) if len(e) > 9 else (None, None)
        out[name] = dict(positions=len(rec), plates=len(pl), median_time_error_min=m[0] and round(m[0], 2), error=m[1] and round(m[1], 2))
    return out


def proven(P):
    """telescopes of Purple Mountain whose published times equal START_O or START_O + EXP_O / 2 and are right against the orbits: START_O is universal time there"""
    A, B = groups(P)
    out = set()
    for t in set(A) | set(B):
        e = [x[2] for x in A[t] + B[t] if x[2] is not None]
        if len(e) >= 50 and abs(med(e)[0]) < 5:
            out.add(t)
    return out


def against_horizons(part):
    """published positions against the places and motions of JPL Horizons: time errors in minutes"""
    out = []
    for h in T.read('horizons_places.csv'):
        if h['part'] == part:
            _, a, d, _ = parse(h['mpc_record'])
            v = np.array([float(h['motion_east_arcsec_per_min']), float(h['motion_north_arcsec_per_min'])])
            x = np.array([((a - float(h['ra_deg']) + 180) % 360 - 180) * math.cos(math.radians(d)), d - float(h['dec_deg'])]) * 3600
            out.append((h['mpc_record'], float(x @ v / (v @ v)), float(np.hypot(*x)), float(np.hypot(*v))))
    return out


def comets(P):
    """comet plates of Qingdao (334) and Peking, Shaho (324): time error of the published positions with the places of JPL Horizons,
    restricted strictly to qualifying direct links (published time matches plate's clock/event within 0.6 min) for comets faster than 0.8 arcsec/min."""
    H = {h[0]: h for h in against_horizons('comets')}
    R, Q, G = readings(P), {p['name']: p for p in P}, defaultdict(dict)
    for r in load():
        h, q = H.get(r['mpc_record']), R.get(r['filename'])
        if not (h and q and h[3] > .8 and h[2] < 30):
            continue
        p = Q[r['filename']]
        c_lbl, role_lbl, _ = q
        h_off = 8.0 if c_lbl == 'BT' else 0.0
        dt_min = (r['jd'] - p['j'] - (p['h'] - h_off) / 24.0) * 1440.0
        matched_roles = fits(dt_min, p['exp'], False)
        qualifies = (role_lbl == 'middle' and 'at START_O' in matched_roles) or (role_lbl.startswith('start') and 'half later' in matched_roles)
        if qualifies:
            G[r['filename'][:2], role_lbl][r['mpc_record']] = h[1], p['exp'] / 2, p['plate']
    return {
        {'BJ': 'Beijing (station 324, Shaho)', 'QD': 'Qingdao'}[s] + ', ' + k: dict(
            positions=len(v),
            median_time_error_min=round(float(np.median([x[0] for x in v.values()])), 3),
            largest_time_error_min=round(max(abs(x[0]) for x in v.values()), 3),
            median_half_exposure_min=round(float(np.median([x[1] for x in v.values()])), 1),
            by_plate={pl: round(dt_v, 3) for dt_v, _, pl in sorted(v.values(), key=lambda z: z[2])},
        )
        for (s, k), v in sorted(G.items())
    }


def _sec_of(p):
    """exact integer UTC-equivalent seconds from ordinal 0 of (recorded_date, recorded_START_O) to eliminate floating-day roundoff"""
    return int(round((p['j'] - 1721424.5) * 86400)) + int(round(p['h'] * 3600))


def _exp_sec(p):
    return int(round(p['exp'] * 60))


def twins_sn(P):
    """telescope 09 has two tubes with exposures that began or were centred together: exact integer-second comparisons"""
    L = sorted((p for p in P if p['site'] == 'ZT' and p['tel'] == '09' and p['exp'] and p['h'] is not None and p['j'] and p['ra'] is not None), key=lambda p: (_sec_of(p), p['name']))
    n = dict(middle=0, start=0, neither=0)
    for a, b in zip(L, L[1:]):
        ds = _sec_of(b) - _sec_of(a)
        ea, eb = _exp_sec(a), _exp_sec(b)
        if abs(ds) < 2400 and abs(a['de'] - b['de']) < 1 and abs((a['ra'] - b['ra'] + 180) % 360 - 180) * np.cos(np.radians(a['de'])) < 1 and abs(ea - eb) >= 540:
            n['middle' if abs(2 * ds - (eb - ea)) < 120 else 'start' if abs(ds) < 60 else 'neither'] += 1
    return n


def overlaps(P):
    """a telescope cannot take two fields at once. Exact integer-second overlap tests on consecutive SN plates (>3 deg apart, <100 min, |dE|>=9 min)"""
    L = sorted((p for p in P if p['site'] == 'ZT' and p['tel'] == '09' and p['series'] == 'SN' and p['exp'] and p['h'] is not None and p['j'] and p['ra'] is not None and not p['label']), key=lambda p: (_sec_of(p), p['name']))
    has, out = set(readings(P)), {}
    for name, sel in (('all', lambda a, b: True), ('both_without_a_position', lambda a, b: a['name'] not in has and b['name'] not in has)):
        n = dict(pairs=0, overlap_if_start=0, overlap_if_middle=0)
        for a, b in zip(L, L[1:]):
            ds = _sec_of(b) - _sec_of(a)
            ea, eb = _exp_sec(a), _exp_sec(b)
            far = math.hypot(a['de'] - b['de'], ((a['ra'] - b['ra'] + 180) % 360 - 180) * math.cos(math.radians(a['de']))) > 3
            if ds < 6000 and far and abs(ea - eb) >= 540 and sel(a, b):
                n['pairs'] += 1
                n['overlap_if_start'] += int(ds < ea - 60)
                n['overlap_if_middle'] += int(2 * ds < ea + eb - 120)
        out[name] = n
    return out


def by_year(P):
    """Protocol 3 telescope-by-year pass/exception table reporting BOTH plate counts and association counts."""
    A, B = groups(P)
    rows = []
    for t in ('09', '10', '11'):
        years = sorted({x[1][:4] for x in A[t] + B[t]})
        for y in years:
            ay = [x for x in A[t] if x[1][:4] == y]
            by_ = [x for x in B[t] if x[1][:4] == y]
            pa, pb = len({x[0] for x in ay}), len({x[0] for x in by_})
            aa, ab = len(ay), len(by_)
            errs = [x[2] for x in ay if x[2] is not None]
            half_m = float(np.median([x[3] for x in ay])) if ay else None
            if len(errs) >= 2:
                med_e, sig_e = med(errs)
                sep_ok = sig_e > 0 and (abs(half_m - med_e) - abs(med_e) > 5 * sig_e)
            elif len(errs) == 1:
                med_e, sig_e, sep_ok = errs[0], None, False
            else:
                med_e, sig_e, sep_ok = None, None, False
            ratio_p_ok = pa >= 10 * pb and pa > 0
            ratio_a_ok = aa >= 10 * ab and aa > 0
            if pa > 0 and pb > 0 and ((t == '10' and y == '1956') or (t == '11' and y == '1957')):
                status = 'transition_year_mixed'
            elif pa == 0 and pb > 0:
                status = 'pre_change_start_regime'
            elif ratio_p_ok and sep_ok:
                status = 'pass_plate_rule' if ratio_a_ok else 'pass_plate_rule_assoc_exception'
            else:
                status = 'exception_low_ratio_or_residuals'
            rows.append(dict(
                telescope=t, year=y,
                plates_A_middle=pa, plates_B_start=pb,
                associations_A_middle=aa, associations_B_start=ab,
                qualifying_residuals_A=len(errs),
                median_time_error_A_min='' if med_e is None else f'{med_e:+.2f}',
                error_A_min='' if sig_e is None else f'{sig_e:.2f}',
                median_half_exp_A_min='' if half_m is None else f'{half_m:.1f}',
                passes_10to1_by_plate='yes' if ratio_p_ok else 'no',
                passes_10to1_by_assoc='yes' if ratio_a_ok else 'no',
                status=status,
            ))
    return rows


def summary(P):
    A, B = groups(P)
    out = {}
    for t in ('09', '10', '11'):
        r = {}
        for k, g in (('START_is_middle', A[t]), ('START_is_start', B[t])):
            e = [x[2] for x in g if x[2] is not None]
            r[k] = dict(plates=len({x[0] for x in g}), positions_with_orbit=len(e), first=min((x[1] for x in g), default=None), last=max((x[1] for x in g), default=None), half_exposure=float(np.median([x[3] for x in g])) if g else None)
            if len(e) > 9:
                r[k]['median_time_error_min'], r[k]['error'] = [round(x, 2) for x in med(e)]
        out[t] = r
    moved = [groups(P, s)[0] for s in (-31, -17, 23, 41)]
    out['most_chance_plates_with_the_clock_moved'] = {t: max(len({x[0] for x in g[t]}) for g in moved) for t in ('09', '10', '11')}
    out['two_tubes_of_telescope_09'] = twins_sn(P)
    out['second_exposures_on_telescope_09'] = second_exposures(P)
    out['two_fields_at_once_on_telescope_09'] = overlaps(P)
    out['comets_of_Qingdao_and_Xinglong_against_JPL_Horizons'] = comets(P)
    return out
