"""A second count of the main numbers with code of its own. It reads the same raw tables, shares no function with table.py and build.py,
and looks at the plates in another way: the star time predicted by a clock must lie in the range of star times that the squeeze allows.
Revision 3: matched definitions across ALL checked quantities (no 001 suffix drop on T/09; aligned 09 double-tube pair criteria in exact integer
seconds with exact pair-key sets so checks.py verifies exact symmetric differences rather than hiding differences in net totals)."""
import csv, math, os, re
from collections import defaultdict
from datetime import date
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLACE = {'BJ': (117.577, 40.396, .91), 'ZT': (118.821, 32.067, .98), 'SH': (121.187, 31.096, 1.02), 'YN': (102.788, 25.025, .79), 'QD': (120.32, 36.07, 1.01)}


def rows(name):
    with open(os.path.join(HERE, 'data', name), encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def squeeze(site, ra, de, lst):
    """predicted squeeze written with zenith distance z and parallactic angle q"""
    lon, lat, a = PLACE[site]
    H, d, f = math.radians(lst - ra), math.radians(de), math.radians(lat)
    c = math.sin(f) * math.sin(d) + math.cos(f) * math.cos(d) * math.cos(H)
    if c <= math.sin(math.radians(8)):
        return None
    t2 = (1 - c * c) / (c * c)
    q = math.atan2(math.sin(H) * math.cos(f), math.sin(f) * math.cos(d) - math.cos(f) * math.sin(d) * math.cos(H))
    g = 2.8e-4 * a * (1 + 1.15e-3 - 3.45e-3 * (1 + t2)) * t2 / 2
    return g * math.cos(2 * q), -g * math.sin(2 * q)


def misfit(site, r, lst):
    s = squeeze(site, float(r['ra0']), float(r['de0']), lst)
    if s is None:
        return 1e4
    v0 = 1.69e-10 + (1.4 * float(r['err']))**2
    v = v0 + .0016 * (s[0]**2 + s[1]**2)
    return ((float(r['e1']) - s[0])**2 + (float(r['e2']) - s[1])**2) / v + math.log(v / v0)


def sidereal(jd, lon):
    return (280.46061837 + 360.98564736629 * (jd - 2451545.0) + lon) % 360


def count():
    """Independent refraction clock vote with matched definitions (BT family includes 12h dial alternatives for eligible hours,
    explicitly labelled plates and BJ non-03/04 telescopes excluded from unlabelled BJ 03+04 vote), returning counts and exact key sets."""
    S = {r['filename']: r for r in rows('squeeze.csv')}
    keys = {k: set() for k in ('BJ_only_BT', 'BJ_only_UT', 'ZT_only_BT', 'ZT_only_UT')}
    usable = 0
    for p in rows('plates.csv'):
        site, r = p['filename'][:2], S.get(p['filename'])
        st = p['start_o'].strip()
        if st.startswith('('):
            continue
        d, t = re.fullmatch(r'(\d+)-(\d+)-(\d+)', p['date_o']), re.fullmatch(r'(\d+):(\d+):m?([\d.]+)s?', st)
        if not (d and t and r) or int(r['stars']) < 60:
            continue
        hr = int(t[1]) + int(t[2]) / 60 + float(t[3]) / 3600
        try:
            j0 = date(*map(int, d.groups())).toordinal() + 1721424.5
        except ValueError:
            continue
        j = j0 + hr / 24
        e = re.match(r'([\d.]+)\s*m+(?:([\d.]+)s)?', p['exp_o'])
        half = 0. if not e or '+' in p['exp_o'] or '*' in p['exp_o'] or ',' in p['exp_o'] else (float(e[1]) + float(e[2] or 0) / 60) / 2880
        if site == 'ZT' and re.match(r'ZT\d\d..(SN|T|N)\d', p['filename']) and (
            (p['filename'][4:6] == '09')
            or (p['filename'][4:6] == '10' and p['date_o'] > '1956-10-31')
            or (p['filename'][4:6] == '11' and p['date_o'] >= '1957-04-02')
        ):
            half = 0.
        best = min(misfit(site, r, k / 2) for k in range(720))
        grid = [misfit(site, r, k / 2) < best + 9 for k in range(720)]
        if best > 9 or sum(grid) >= 360:
            continue
        usable += 1
        lon = PLACE[site][0]
        ut_chi = misfit(site, r, sidereal(j + half, lon)) - best
        bt_chis = [misfit(site, r, sidereal(j + half - 1 / 3, lon)) - best]
        if hr < 12 or 12 <= hr < 13:
            bt_chis.append(misfit(site, r, sidereal(j + half + 1 / 6, lon)) - best)
        ut = ut_chi < 9
        bt = min(bt_chis) < 9
        if site == 'BJ' and p['tele_id'] not in ('03', '04'):
            continue
        if site in ('BJ', 'ZT') and ut != bt:
            keys[site + ('_only_UT' if ut else '_only_BT')].add(p['filename'])
    return dict(
        usable=usable,
        **{k: len(v) for k, v in keys.items()},
        keys=keys,
    )


def middle_or_start():
    """Purple Mountain, telescopes 10 and 11 (including 002 suffixes such as ZT5811T1373002):
    plates by plate number, published time against START_O, filtering cross-plate ambiguous MPC lines."""
    P = {p['filename']: p for p in rows('plates.csv')}
    cand = []
    line_roles = defaultdict(set)
    for r in rows('published_positions.csv'):
        p = P[r['filename']]
        m = re.fullmatch(r'ZT\d\d(10|11)(N|T)(\d+)00\d', p['filename'])
        e = re.match(r'(\d+)m', p['exp_o'])
        if not m or not e or int(e[1]) < 10:
            continue
        l, t = r['mpc_record'], re.fullmatch(r'(\d+):(\d+):([\d.]+)', p['start_o'])
        if not t:
            continue
        t0 = date(*map(int, p['date_o'].split('-'))).toordinal() * 1440 + int(t[1]) * 60 + int(t[2]) + float(t[3]) / 60
        q = (date(int(l[15:19]), int(l[20:22]), int(l[23:25])).toordinal() + float('0' + l[25:32].strip())) * 1440 - t0
        role = 'A' if abs(q) < .6 else ('B' if abs(q - int(e[1]) / 2) < .6 else None)
        if role:
            cand.append((r['filename'], l, m[1], p['date_o'], int(m[3]), role))
            line_roles[l].add(role)
    A, B = {'10': set(), '11': set()}, {'10': set(), '11': set()}
    A_fn, B_fn = {'10': set(), '11': set()}, {'10': set(), '11': set()}
    for fn, l, tel, dt_s, num, role in cand:
        if len(line_roles[l]) > 1:
            continue
        if role == 'A':
            A[tel].add((dt_s, num))
            A_fn[tel].add(fn)
        else:
            B[tel].add((dt_s, num))
            B_fn[tel].add(fn)
    return dict(
        last_start=max(B['10'] - A['10']),
        first_middle=min(A['10'] - B['10']),
        telescope_10=(len(B['10']), len(A['10'])),
        telescope_11=(len(B['11']), len(A['11'])),
        keys={'10_B': B_fn['10'], '10_A': A_fn['10'], '11_B': B_fn['11'], '11_A': A_fn['11']},
    )


def two_tubes():
    """Purple Mountain, telescope 09 (all exposures >= 10 min, including 002 suffixes and RS plates):
    exact integer-second comparisons matching the primary pair geometry (<40 min, <1 deg field match, |dE|>=9 min, strict <60 s),
    returning both counts and exact key sets for zero-slack symmetric-difference checks."""
    P_sec = {}
    P_all_09 = []
    for p in rows('plates.csv'):
        if p['filename'][:2] != 'ZT' or p['tele_id'] != '09':
            continue
        e = re.match(r'(\d+(?:\.\d+)?)m+(?:([\d.]+)s)?', p['exp_o'])
        t = re.fullmatch(r'(\d+):(\d+):([\d.]+)', p['start_o'])
        if not (e and t and re.fullmatch(r'\d{4}-\d\d-\d\d', p['date_o'])) or '+' in p['exp_o'] or '*' in p['exp_o'] or ',' in p['exp_o']:
            continue
        t_sec = date(*map(int, p['date_o'].split('-'))).toordinal() * 86400 + int(t[1]) * 3600 + int(t[2]) * 60 + int(round(float(t[3])))
        e_min = float(e[1]) + float(e[2] or 0) / 60.0
        e_sec = int(round(e_min * 60))
        ra, de = float(p['crval1']), float(p['crval2'])
        if ra >= 0 and not (ra == 0 and de == 0):
            P_all_09.append((t_sec, p['filename'], e_sec, ra, de))
        if e_min >= 10.0:
            P_sec[p['filename']] = (t_sec, e_sec)

    out = dict(direct=[set(), set()], second=[set(), set()])
    explained = set()
    all_rows = rows('published_positions.csv')
    for r in all_rows:
        if r['filename'] in P_sec:
            l, (t_sec, e_sec) = r['mpc_record'], P_sec[r['filename']]
            q = (date(int(l[15:19]), int(l[20:22]), int(l[23:25])).toordinal() + float('0' + l[25:32].strip())) * 1440
            t_m, e_m = t_sec / 60.0, e_sec / 60.0
            if min(abs(q - t_m), abs(q - (t_m + e_m / 2)), abs(q - (t_m - e_m / 2))) < .6:
                explained.add(l)
    for r in all_rows:
        if r['filename'] in P_sec:
            l, (t_sec, e_sec) = r['mpc_record'], P_sec[r['filename']]
            q = (date(int(l[15:19]), int(l[20:22]), int(l[23:25])).toordinal() + float('0' + l[25:32].strip())) * 1440
            t_m, e_m = t_sec / 60.0, e_sec / 60.0
            for i, middle in enumerate((t_m, t_m + e_m / 2)):
                end = middle + e_m / 2
                if abs(q - middle) < .6:
                    out['direct'][i].add(r['filename'])
                if l not in explained and abs(q - (end - 30 if e_m > 45 else end) - 25) < .6:
                    out['second'][i].add(r['filename'])

    # Matched time-adjacent double-tube pairs in exact integer seconds
    P_all_09.sort(key=lambda x: (x[0], x[1]))
    pair_keys = dict(middle=set(), start=set(), neither=set())
    for (ta, fa, ea, raa, dea), (tb, fb, eb, rab, deb) in zip(P_all_09, P_all_09[1:]):
        ds = tb - ta
        if abs(ds) < 2400 and abs(dea - deb) < 1.0 and abs((raa - rab + 180) % 360 - 180) * math.cos(math.radians(dea)) < 1.0 and abs(ea - eb) >= 540:
            if abs(2 * ds - (eb - ea)) < 120:
                pair_keys['middle'].add((fa, fb))
            elif abs(ds) < 60:
                pair_keys['start'].add((fa, fb))
            else:
                pair_keys['neither'].add((fa, fb))

    return dict(
        direct=[len(x) for x in out['direct']],
        second=[len(x) for x in out['second']],
        pairs=[len(pair_keys['middle']), len(pair_keys['start']), len(pair_keys['neither'])],
        second_keys=out['second'],
        pair_keys=pair_keys,
    )


if __name__ == '__main__':
    c, m, tt = count(), middle_or_start(), two_tubes()
    print({k: v for k, v in c.items() if k != 'keys'}, {k: v for k, v in m.items() if k != 'keys'}, {k: v for k, v in tt.items() if k not in ('second_keys', 'pair_keys')})
