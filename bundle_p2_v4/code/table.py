"""From the records of the archive and the measurements to one line per plate: which clock START_O holds, start or middle, right time."""
import csv, re, math, datetime as dt, os
from collections import Counter, defaultdict
import numpy as np
import refraction as F
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DST = {1986: ('1986-05-04', '1986-09-14'), 1987: ('1987-04-12', '1987-09-13'), 1988: ('1988-04-10', '1988-09-11'), 1989: ('1989-04-16', '1989-09-17'),
       1990: ('1990-04-15', '1990-09-16'), 1991: ('1991-04-14', '1991-09-15')}


def read(name, folder='data'):
    with open(os.path.join(HERE, folder, name), encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def day(s):
    m = re.match(r'^(\d{4})-(\d\d)-(\d\d)$', s)
    if not m:
        return None
    try:
        return dt.date(*map(int, m.groups())).toordinal() + 1721424.5
    except ValueError:
        return None


def clock(s):
    """label and hours of START_O"""
    m = re.match(r'^(?:\((\w+)\)\s*)?(\d{1,2}):(\d\d):(\d{1,2}(?:\.\d+)?)s?$', s.strip().replace(':m', ':0'))
    return (m[1].upper() if m[1] else '', int(m[2]) + int(m[3]) / 60 + float(m[4]) / 3600) if m else ('', None)


def minutes(s):
    m = re.match(r'^([\d.]+)\s*m+(?:([\d.]+)s)?m*$', s.strip())
    return float(m[1]) + (float(m[2]) / 60 if m[2] else 0) if m else None


def iso(jd):
    if jd is None:
        return ''
    s = int(round((jd - 1721424.5) * 86400))
    d, s = divmod(s, 86400)
    return dt.date.fromordinal(d).isoformat() + 'T%02d:%02d:%02d' % (s // 3600, s // 60 % 60, s % 60)


def sun_alt(jd, site):
    n = jd - 2451545.0
    L, g = np.radians((280.460 + 0.9856474 * n) % 360), np.radians((357.528 + 0.9856003 * n) % 360)
    lam = L + np.radians(1.915 * np.sin(g) + 0.020 * np.sin(2 * g))
    e = np.radians(23.439 - 4e-7 * n)
    return alt(jd, site, np.degrees(np.arctan2(np.cos(e) * np.sin(lam), np.cos(lam))) % 360, np.degrees(np.arcsin(np.sin(e) * np.sin(lam))))


def alt(jd, site, ra, de):
    H, la, d = np.radians(F.gmst(jd) + F.LON[site] - ra), np.radians(F.LAT[site]), np.radians(de)
    return float(np.degrees(np.arcsin(np.sin(la) * np.sin(d) + np.cos(la) * np.cos(d) * np.cos(H))))


def to_ut(name, j, h, site):
    """Julian date of clock reading h on date j"""
    if name == 'UT':
        return j + h / 24
    if name == 'BT':
        return j + (h - 8) / 24
    if name == 'DST':
        return j + (h - 9) / 24
    if name == 'BT12':                     # evening hours without + 12
        return j + (h + 12 - 8) / 24 if h < 12 else None
    if name == 'BT0':                      # 12:xx for 00:xx, on the night that began on the recorded date
        return j + (h - 12 - 8) / 24 + 1 if 12 <= h < 13 else None
    if name in ('LST', 'LST-8'):           # sidereal time (LST-8: eight hours were taken off), night that began on the recorded date
        k = h + (8 if name == 'LST-8' else 0)
        return j + 4 / 24 + ((k * 15 - F.LON[site] - F.gmst(j + 4 / 24)) % 360) / 360.98564736629
    raise ValueError(name)


CLOCKS = ('UT', 'BT', 'BT12', 'BT0', 'LST')


def middle_series(p):
    """groups in which START_O is the middle of the exposure: decided from published positions, orbits, twin plates and refraction (REPORT).
    Revision 2: N601 to N603 on 1956-10-31 are quarantined as 'open' (transition bracket between N600 last direct start and N604 first direct middle; N603 as start overlaps N604 by 4 min)."""
    s, d = p['series'], p['date']
    if p['site'] == 'ZT':
        if s == 'SN':
            return 'middle'
        if s == 'T':
            return 'middle' if d >= '1957-04-02' else 'start' if d <= '1957-01-06' else 'open'
        if s == 'N':
            if d > '1956-10-31' or (d == '1956-10-31' and p['number'] >= 604):
                return 'middle'
            if d == '1956-10-31' and 601 <= p['number'] <= 603:
                return 'open'
            return 'start'
        if s in ('I', 'II', 'III', 'IV'):
            return 'start'
        return 'open'
    if p['site'] == 'QD':
        return 'middle' if s == 'H' and d < '1970' else 'open' if d[:4] == '1986' and '##' in p['name'] or s == 'Ha' or p['name'][6:9] == '73f' else 'start'
    return 'start'


def plates():
    out = []
    for r in read('plates.csv'):
        n = r['filename']
        lab, h = clock(r['start_o'])
        m = re.match(r'^[A-Z]{2}(?:\d\d|@@|..)(..)([A-Za-z]*)[^0-9]*(\d*)', n)
        q = re.search(r'(\d+)', r['cd_pla'])
        try:
            ra, de, half = float(r['crval1']), float(r['crval2']), float(r['naxis1']) / 2 * math.hypot(float(r['cd1_1']), float(r['cd2_1']))
        except ValueError:
            ra = de = half = None
        out.append(dict(name=n, site=n[:2], tel=r['tele_id'] if r['tele_id'] not in ('', '-999') else n[4:6], series=m[2] if m else '', number=int(q[1]) if q else 0, plate=r['cd_pla'], object=r['object'],
                        date=r['date_o'], start=r['start_o'], exp_text=r['exp_o'], exp=minutes(r['exp_o']), label=lab, h=h, j=day(r['date_o']), ra=ra, de=de, half=half, filter=r['filter_o'], emulsion=r['imagetyp']))
    return out


def measure(P):
    """attach the refraction result: how much worse than the best star time each clock is"""
    S = {r['filename']: r for r in read('squeeze.csv')}
    import published
    said = published.readings(P)
    for p in P:
        p['fit'] = p['blind'] = None
        p['d'] = {}
        p['can'] = {}
        if p['j'] is None or p['h'] is None or p['ra'] is None:
            continue
        p['meaning'], p['meaning_basis'] = middle_series(p), 'series'
        if p['site'] == 'ZT' and p['series'] == 'N' and p['date'] == '1956-10-31' and 601 <= p['number'] <= 603:
            p['meaning_basis'] = 'open, transition bracket N601-N603 (N603 as start overlaps N604 by 4 min)'
        p['published_clock'], p['second'] = None, False
        if p['name'] in said:
            c, m, why = said[p['name']]
            if 'second exposure' in why:                       # amendment 10: does not count as proof on the plate itself, because prediction 8a was missed
                p['second'] = p['meaning'] == 'middle'
            elif m.startswith('start') and p['meaning'] == 'middle':
                p['meaning'], p['meaning_basis'] = 'open', 'open, the published position fits the start and the end of the line'
            else:
                m = 'start' if m.startswith('start') else m
                p['published_clock'], p['meaning_basis'] = c, why + ('' if m == p['meaning'] or p['meaning'] == 'open' else ', against its series')
                p['meaning'] = m
        p['add'] = 0. if p['meaning'] == 'middle' else (p['exp'] or 0) / 2880
        for c in CLOCKS:
            t = to_ut(c, p['j'], p['h'], p['site'])
            if t is not None:
                t += p['add']
                p['can'][c] = sun_alt(t, p['site']) < -8 and alt(t, p['site'], p['ra'], p['de']) > 8
        r = S.get(p['name'])
        if not r:
            continue
        f = dict(ra0=float(r['ra0']), de0=float(r['de0']), e1=float(r['e1']), e2=float(r['e2']), err=float(r['err']), stars=int(r['stars']))
        b = F.blind(p['site'], f)
        p['fit'], p['blind'] = f, b
        p['ok'] = F.usable(f, b)
        if p['ok']:
            for c in p['can']:
                p['d'][c] = float(F.chi2(p['site'], f, np.array([(F.gmst(to_ut(c, p['j'], p['h'], p['site']) + p['add']) + F.LON[p['site']]) % 360]))[0]) - b['chi']
    return P


def offset(p, c, shift=0.):
    """refraction minus clock c, minutes (middle of the allowed range against the middle of the exposure)"""
    t = to_ut(c, p['j'], p['h'], p['site']) + p['add'] + shift
    v = (F.gmst(t) + F.LON[p['site']]) % 360
    return ((np.mean(p['blind']['ranges'][0]) - v + 180) % 360 - 180) * 4 / 1.0027379


FAMILY = {'UT': 'UT', 'BT': 'BT', 'BT12': 'BT', 'BT0': 'BT', 'LST': 'LST'}
NEED, GONE = 9, 25                         # accepted below 9, rejected from 25 (protocol 2)


def block_of(p):
    if p['site'] in ('YN', 'QD'):
        return p['site'], p['tel'], '', p['date']            # one night
    if p['site'] == 'SH':
        return p['site'], p['tel'], p['series'], p['date'][:4]
    return p['site'], p['tel'], p['series'] if p['site'] == 'BJ' else '', p['date'][:4] if p['site'] == 'BJ' else ''


def family(d):
    f = {}
    for c, x in d.items():
        f[FAMILY[c]] = min(x, f.get(FAMILY[c], 9e9))
    return f


def blocks(P):
    """clock family of every block, from its own plates"""
    G = defaultdict(list)
    for p in P:
        if p.get('ok') and not p['label'] and not p['known']:
            G[block_of(p)].append(family(p['d']))
    B = {}
    for k, v in G.items():
        best = None
        for f in ('UT', 'BT', 'LST'):
            acc = sum(d.get(f, 9e9) < NEED for d in v)
            dec = sum(d.get(f, 9e9) < NEED or d.get(f, 9e9) >= GONE for d in v)
            only = sum(d.get(f, 9e9) < NEED and all(d.get(g, 9e9) >= GONE for g in ('UT', 'BT', 'LST') if g != f) for d in v)
            if dec and (best is None or (acc / dec, only) > best[1:3]):
                best = (f, acc / dec, only, dec)
        n = 1 if k[0] in ('YN', 'QD') else 3
        B[k] = (best[0] if best and best[1] >= .8 and best[2] >= n else None, best)
    return B


KNOWN = {}                                 # plates with a cause of their own, filled by known()


SWAPPED = ('BJ8703SD2891001', 'BJ9003SD2891001')     # headers exchanged between two plates of one number


def known(P):
    """groups with a shift of their own. The reason for each stands in REPORT.md"""
    for p in P:
        n, p['known'], p['shift'] = p['name'], p.get('wrong', ''), 0.
        if p['known']:
            continue
        m = re.match(r'^BJ8603SD(\d+)001$', n)
        if m and 2735 <= int(m[1]) <= 2740:
            p['known'], p['shift'] = 'read as UT although 12 hours too large', 4 / 24
        elif m and 2774 <= int(m[1]) <= 2784:
            p['known'], p['shift'] = 'hour taken off by mistake', None
        elif m and int(m[1]) == 2800:
            p['known'], p['shift'] = 'summer time crossed midnight', 0.
        elif re.match(r'^SH9001V900(08|09|10|11|12|13|16|17)001$', n):
            p['known'] = 'eight hours taken off sidereal time'
    return P


def pick(p, fam):
    """the clock inside a family that the plate allows"""
    L = [c for c in p['can'] if FAMILY[c] == fam]
    if p.get('ok'):
        L = [c for c in L if p['d'][c] < NEED] or [min(L, key=lambda c: p['d'][c])] if L else L
    ok = [c for c in L if p['can'][c]]
    if len(ok) == 1:
        return ok[0]
    if fam != 'BT':
        return L[0] if L else None
    if p['site'] != 'SH':
        return 'BT'
    return None if len(ok) > 1 else (L[0] if len(L) == 1 else None)


def assign(P):
    known(P)
    import published
    B, ut = blocks(P), published.proven(P)
    for p in P:
        p['clock'], p['basis'], p['note'] = None, '', p['known']
        if p.get('wrong'):
            p['basis'] = 'record of another plate'
            continue
        if p['j'] is None or p['h'] is None or p['ra'] is None:
            p['basis'] = 'no usable date and time'
            continue
        fam, _ = B.get(block_of(p), (None, None))
        f = family(p['d']) if p.get('ok') else {}
        acc = [g for g in f if f[g] < NEED]
        rej = [g for g in f if f[g] >= GONE]
        own = acc[0] if len(acc) == 1 and len(rej) == len(f) - 1 else None
        if p['site'] == 'ZT' and p['tel'] in ut and not p['label']:
            # the published positions decide. Refraction has a fixed distortion on many plates of telescopes 10 and 11 (AMENDMENT_4) and makes no exceptions here
            if p['published_clock']:
                p['clock'], p['basis'] = 'UT', 'published position'
            elif 'UT' in rej:
                p['basis'] = 'refraction contradicts the clock of the telescope'
            elif not p['can']['UT']:
                p['basis'] = 'the clock of the block is impossible'
            else:
                p['clock'], p['basis'] = 'UT', 'published positions of the telescope' + (', plate agrees' if 'UT' in acc else '')
        elif p['published_clock']:
            p['clock'], p['basis'] = p['published_clock'], 'published position'
        elif p['label']:
            lab = {'ST': 'LST', 'BJ': 'BT', 'UT': 'UT', 'MT': 'BT'}[p['label']]
            p['clock'], p['basis'] = pick(p, lab), 'label'
            if f:
                p['basis'] = 'label, plate agrees' if lab in acc else 'label, plate disagrees' if lab in rej else 'label'
        elif p['known'].startswith('eight hours'):
            p['clock'], p['basis'] = 'LST-8', 'plate and envelope'
        elif p['known']:
            p['clock'], p['basis'] = 'BT', 'plate and envelope'
        elif fam and fam in acc:
            p['clock'], p['basis'] = pick(p, fam), 'plate' if own else 'block, plate agrees'
        elif fam and fam not in rej:
            c = pick(p, fam)
            p['clock'], p['basis'] = c, 'block'
            if c and not p['can'][c]:
                p['clock'], p['basis'] = None, 'the clock of the block is impossible'
                q = [g for g in ('UT', 'BT') if g != fam and p['can'].get(g)]
                if q and not p.get('ok') and p['site'] in ('BJ', 'QD') and p['name'] not in SWAPPED:
                    p['clock'], p['basis'] = q[0], 'Sun and horizon'
        elif own:
            p['clock'], p['basis'] = pick(p, own), 'plate' if not fam else 'plate, against its block'
        elif fam and len(acc) >= 1:
            p['clock'], p['basis'] = None, 'plate rejects its block, others open'
        elif f and len(rej) == len(f):
            p['basis'] = 'plate rejects every clock'
        elif not f and p['site'] in ('BJ', 'QD', 'YN') and p['can'].get('UT') != p['can'].get('BT'):
            p['clock'], p['basis'] = 'BT' if p['can']['BT'] else 'UT', 'Sun and horizon'
        else:
            p['basis'] = 'open'
        if p['clock'] in p['can'] and not p['can'][p['clock']] and not p['known'] and p['basis'] != 'published position':
            p['clock'], p['basis'] = None, 'the corrected time is impossible'          # Sun up or field below the horizon (amendment 9)
    return B


def night_shift(P):
    """2 June 1986. From refraction: mean distance of the star time from the recorded Beijing time, minutes, its error, number of plates.
    From the asteroids on SD2776 and SD2777: mean of the two (used for the correction)"""
    q = np.array([offset(p, 'BT') for p in P if p['known'] == 'hour taken off by mistake' and p.get('ok') and len(p['blind']['ranges']) == 1])
    Q, a = {p['name']: p for p in P}, []
    for r in read('results.csv', os.path.join('data', 'image_test')):
        if r['filename'] in ('BJ8603SD2776001', 'BJ8603SD2777001') and r['reported'] == 'yes':
            p = Q[r['filename']]
            a.append((float(r['found_middle_jd']) - (p['j'] + (p['h'] - 8) / 24 + p['exp'] / 2880)) * 1440)
    return float(np.mean(q)), float(np.std(q, ddof=1) / np.sqrt(len(q))), len(q), float(np.mean(a)), len(a)


def finish(P):
    """right start and middle, shift and status"""
    import dates, wrong_record
    seen = {r['filename']: float(r['found_middle_jd']) for r in read('results.csv', os.path.join('data', 'image_test')) if r['reported'] == 'yes'}
    same, two = dates.twins(P)
    slip = dates.order(P)
    late = {}
    for a, b in two:                       # of two dates the later one is right if the exposure began after midnight, see REPORT
        early = a if a['j'] < b['j'] else b
        late[early['name']] = (a if early is b else b)['j'] - early['j'], (a if early is b else b)['name']
    ns = night_shift(P)[3]
    twin_of = {x['name']: y['name'] for a, b in two for x, y in ((a, b), (b, a))}
    for p in P:
        p['days'], p['date_basis'] = 0, ''
        p['recorded_instant_ut'] = p['start_ut'] = p['mid_ut'] = p['moved'] = None
        p['rival_hypotheses_ut'] = ''
        p['site_note'] = (
            'MPC station 324 (Peking, Shaho; Xinglong operational 1968)'
            if p['name'] in ('BJ6504DA033001', 'BJ6504DA035001', 'BJ6504DA039001')
            else 'pre-1968 BJ collection: site uncertain (Shaho 324 vs pre-Xinglong; Xinglong operational 1968)'
            if p['site'] == 'BJ' and p['date'] < '1968-01-01'
            else ''
        )
        c = p['clock']
        p['mid_tested'] = p['pretest_mid_ut'] = None
        if p['known'] == 'summer time crossed midnight':
            p['days'], p['date_basis'] = -1, 'summer time crossed midnight'
        if p['name'] in slip and not p['known']:
            p['days'], p['date_basis'] = slip[p['name']][0], 'order of the plate numbers'
        if p['name'] in late:
            d, w = late[p['name']]
            if p['h'] < 9 and d == 1:
                p['days'], p['date_basis'] = 1, 'twin plate ' + w + (', order of the plate numbers' if p['name'] in slip else '')
            else:
                p['days'], p['date_basis'] = 0, 'open, twin plate ' + w + ' has another date'
        elif p['name'] in twin_of and not (p['h'] < 9):
            p['date_basis'] = 'open, twin plate ' + twin_of[p['name']] + ' has another date'
        if p.get('wrong'):
            p['status'], p['date_basis'] = p['wrong'], ''
            p['days'] = 0
            if p.get('right'):
                p['start_ut'], e_min, _ = p['right']
                p['mid_ut'] = p['start_ut'] + e_min / 2880 if e_min else None
                p['moved'] = None if (p['h'] is None or p['j'] is None) else (p['start_ut'] - p['j'] - p['h'] / 24) * 1440
            continue
        if c is None:
            w = wrong_record.envelopes().get(p['name'], {}).get('written_date', '')
            if p['clock'] is None and p['j'] and not p['can'].get('UT', True) and re.match(r'^\d{4}-\d\d-\d\d$', w) and w != p['date']:
                p['status'], p['date_basis'] = 'recorded date is impossible, the envelope has another one', 'open, the envelope says ' + w
                continue
            p['status'] = {'no usable date and time': 'no usable date and time in the archive', 'plate rejects every clock': 'no clock fits the refraction, open', 'refraction contradicts the clock of the telescope': 'refraction contradicts the clock of the telescope, open', 'the clock of the block is impossible': 'recorded time is impossible', 'the corrected time is impossible': 'recorded time is impossible'}.get(p['basis'], 'not decided')
            continue
        s = p['shift']
        if p['known'] == 'hour taken off by mistake':
            s = ns / 1440
        t = to_ut(c, p['j'], p['h'], p['site']) + (s or 0) + p['days']
        if p.get('flag'):
            p['date_basis'] = 'open, the star motions give the year %.1f' % p['flag']
        elif FAMILY.get(c) == 'BT' and p['h'] < 9 and not p['date_basis'] and not p['known']:
            w = wrong_record.written_start(p['name'])
            if w is None or abs(w - t) > 1.05:
                p['date_basis'] = 'after midnight, the night was not checked'
            else:
                k = round(w - t)
                p['date_basis'] = 'night read on the envelope'
                if k:
                    p['days'], t = k, t + k
        p['recorded_instant_ut'] = t
        e = (p['exp'] / 1440) if p['exp'] is not None else None
        clockname = {'UT': 'universal time', 'BT': 'Beijing time', 'BT12': 'Beijing time, evening hour without + 12', 'BT0': 'Beijing time, 12 for 0 hours', 'LST': 'sidereal time', 'LST-8': 'sidereal time minus 8 hours'}[c]
        if p['meaning'] == 'open':
            p['start_ut'] = None
            p['mid_ut'] = None
            p['moved'] = None
            if e is not None:
                p['rival_hypotheses_ut'] = f"if_start:start={iso(t)},mid={iso(t + e / 2)}; if_middle:start={iso(t - e / 2)},mid={iso(t)}"
            else:
                p['rival_hypotheses_ut'] = f"if_start:start={iso(t)}; if_middle:mid={iso(t)}"
            p['status'] = 'universal time, start or middle not decided' if c == 'UT' else clockname + ', start or middle not decided'
        elif p['meaning'] == 'middle':
            p['mid_ut'] = t
            if e is not None:
                p['start_ut'] = t - e / 2
                p['moved'] = (p['start_ut'] - (p['j'] + p['h'] / 24)) * 1440
                p['status'] = 'middle stored as start' if c == 'UT' else clockname + ', middle stored as start'
            else:
                p['start_ut'] = None
                p['moved'] = None
                p['status'] = 'middle stored as start, duration unknown' if c == 'UT' else clockname + ', middle stored as start, duration unknown'
        else:
            p['start_ut'] = t
            p['mid_ut'] = t + e / 2 if e is not None else None
            p['moved'] = (p['start_ut'] - (p['j'] + p['h'] / 24)) * 1440
            p['status'] = 'right' if c == 'UT' else clockname
        if p['known'] and c != 'LST-8':
            p['status'] += ', ' + p['known']
    Q, day = {p['name']: p for p in P}, []
    for p in P:
        p['pretest_mid_ut'] = p['mid_ut']                      # prospective pretest target BEFORE any post-scan day shift (preserves DA3718 miss!)
        p['mid_tested'] = p['mid_ut']
        d = seen.get(p['name'], 0) - (p['mid_ut'] or 0)
        p['found_on_scan'] = abs(d) < 20 / 1440 and p['mid_ut'] is not None   # the blind asteroid search gave this very time
        if .97 < abs(d) < 1.03 and p['mid_ut'] is not None:    # right clock, wrong night
            day += [(p, round(d), 'asteroids on the scan')] + [(Q[b if a == p['name'] else a], round(d), 'twin plate ' + p['name']) for a, b in ((x['name'], y['name']) for x, y in same) if p['name'] in (a, b)]
    for p, d, why in day:
        p['days'], p['date_basis'] = p['days'] + d, why
        for k in ('recorded_instant_ut', 'start_ut', 'mid_ut'):
            if p[k] is not None:
                p[k] = p[k] + d
        if p['moved'] is not None:
            p['moved'] += 1440 * d
    return dict(same=len(same), two=len(two), slip=slip, night=night_shift(P))
