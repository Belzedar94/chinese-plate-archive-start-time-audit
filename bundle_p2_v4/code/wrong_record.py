"""Plates that carry the record of another plate (amendments 5 and 6, protocol 6):
copied     the plate number was misread by one digit and the whole record of that other plate was entered
exchanged  two plates changed places between glass, envelope and scan"""
import re
import numpy as np
import colour, filters, refraction as F, table as T
SUMMER = ((1986, '1986-05-04', '1986-09-14'), (1987, '1987-04-12', '1987-09-13'), (1988, '1988-04-10', '1988-09-11'), (1989, '1989-04-16', '1989-09-17'), (1990, '1990-04-15', '1990-09-16'), (1991, '1991-04-14', '1991-09-15'))
EXTRA = 'BJ8203SD1642001', 'BJ8204DA1643001'                  # B and V plate of one nova. The second one stands outside the rule of protocol 6, see filters.py
_kept = {}


def envelopes():
    if not _kept:
        _kept.update({r['filename']: r for r in T.read('envelopes.csv')})
    return _kept


def written_start(name):
    """start of the exposure on the envelope, Julian date in universal time, from the written night and the written Beijing time (summer time in the summers from 1986 on)"""
    r = envelopes().get(name)
    if not r or not r['written_start'] or r['written_clock'] not in ('', 'Beijing'):
        return None
    m = re.match(r'^(\d{4}-\d\d-\d\d)(/.*)?$', r['written_date'])
    h = T.clock(r['written_start'])[1]
    j = T.day(m[1]) + (1 if h < 12 and m[2] else 0)
    d = T.iso(j)[:10]
    return j + (h - 8 - any(a <= d <= b for _, a, b in SUMMER)) / 24


def recorded_start(p):
    """the record of this plate read as Beijing time, with the date of the envelope if we have read it"""
    if p['h'] is None or p['j'] is None or p['site'] != 'BJ':
        return None
    j = p['j'] + (p['h'] - 8) / 24
    w = written_start(p['name'])
    return j if w is None or abs(w - j) > 1.05 else w


def number(p):
    m = re.match(r'^[A-Z]{2}....(?:[A-Z]*)?0*(\d+)', p['name'][:8] + p['name'][8:-3])
    return m[1] if m else ''


def one_digit(a, b):
    return len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1


def apart(a, b):
    return np.hypot((a['ra'] - b['ra'] + 180) % 360 - 180, a['de'] - b['de'])


def copies(P):
    """same date, START_O, exposure, object and filter on two plates of one telescope, fields far apart, numbers that differ in one digit. The plate that no clock fits is the wrong one"""
    G, out = {}, {}
    for p in P:
        if p['site'] == 'BJ' and p['h'] is not None and p['j'] is not None and p['ra'] is not None:
            G.setdefault((p['tel'], p['series'], p['date'], p['start'], p['exp_text'], p['object'], p['filter']), []).append(p)
    for v in G.values():
        for a in v:
            for b in v:
                if a is not b and apart(a, b) > 4 and one_digit(str(a['number']), str(b['number'])) and a.get('ok') and min(T.family(a['d']).values()) >= T.GONE:
                    out[a['name']] = b['name']
    for p in P:                                                # the file has one number, the record another
        n = re.match(r'^BJ\d\d0[34][A-Z]+(\d+)001$', p['name'])
        q = re.match(r'^(SD|DA)(\d+)$', p['plate'])
        if n and q and one_digit(n[1], q[2]):
            out[p['name']] = p['plate']
    return out


def exchanged_dates(bad):
    """amendment 5: two flagged plates of one object (or one number) whose star years cross within 3 errors"""
    out = {}
    key = lambda o: re.sub(r'\W', '', o).upper()
    for i, a in enumerate(bad):
        for b in bad[i + 1:]:
            same = key(a['p']['object']) == key(b['p']['object']) != '999' or a['p']['number'] == b['p']['number'] and a['p']['name'][4:8] == b['p']['name'][4:8]
            if same and abs(a['year'] - b['recorded']) < 3 * a['error'] and abs(b['year'] - a['recorded']) < 3 * b['error']:
                out[a['p']['name']], out[b['p']['name']] = b['p']['name'], a['p']['name']
    return out


def exchanged_filters(M):
    """protocol 6: neighbours in number and field, each with the colours that the record of the other one promises"""
    by, out = {(c['p']['number'], c['p']['series']): c for c in M if c['stars_say'] and c['four_quarters']}, {}
    side = lambda c: c['stars_say'].replace(' side', '')
    for (n, s), a in by.items():
        b = by.get((n + 1, s))
        if b and apart(a['p'], b['p']) < 4 and side(a) == b['recorded'] and side(b) == a['recorded']:
            out[a['name']], out[b['name']] = b['name'], a['name']
    a, b = EXTRA
    if any(c['name'] == a and c['stars_say'] == 'yellow side' and c['four_quarters'] for c in M):
        out[a], out[b] = b, a
    return out


def chi(p, jd_middle):
    """how much worse than the best star time does this moment fit the refraction of the scan?"""
    if not p['fit'] or jd_middle is None:
        return None
    s = p['site']
    return float(F.chi2(s, p['fit'], np.array([(F.gmst(jd_middle) + F.LON[s]) % 360]))[0] - p['blind']['chi'])


def find(P, bad):
    """sets p['wrong'], p['other'] and p['right'] = (start, exposure in minutes, source) and returns the list"""
    Q, M = {p['name']: p for p in P}, filters.measured(P)
    C, X, Y = copies(P), exchanged_dates(bad), exchanged_filters(M)
    run = {b['p']['name'] for b in bad} & {n for n in Q if re.match(r'^BJ8203SD145\d001$', n)} - set(C)
    for n in run:                                              # SD1458: the same night of June 1983, but SD1858 is not in the archive
        C[n] = 'SD' + str(Q[n]['number'] + 400) + ' (not in the archive)'
    k = {c['name']: c for c in M}
    if EXTRA[1] in Y:
        k[EXTRA[1]] = filters.yellow_by_its_filter(P, EXTRA[1])
    out = []
    for n in sorted(set(C) | set(X) | set(Y)):
        p = Q[n]
        o = Q.get(C.get(n) or X.get(n) or Y.get(n))
        p['wrong'] = 'record of another plate, ' + ('copied' if n in C else 'exchanged')
        p['other'] = o['plate'] if o else C.get(n, '')
        w = written_start(n)
        if n in C:
            m = re.search(r'(\d+) min$', envelopes()[n]['note']) if n in envelopes() else None
            p['right'] = (w, float(m[1]), 'envelope') if w and m else None
        else:
            s = recorded_start(o)
            p['right'] = p['tried'] = (s, o['exp'] or 0, 'record of ' + o['plate']) if s else None
        out.append((p, 'copied' if n in C else 'exchanged, seen in the star motions' if n in X else 'exchanged, seen in the star colours', k.get(n)))
    for n, m in Y.items():                                     # amendment 9: is the time exchanged as well, or only filter and emulsion?
        a, b = Q[n], Q[m]
        own, new = ([chi(q, own_middle(q)) for q in (a, b)], [chi(q, q['tried'][0] + q['tried'][1] / 2880) for q in (a, b)])
        if not (sum(own) - sum(new) >= 9 and max(new) < T.NEED):
            a['right'] = None
    return out


def own_middle(p):
    """middle of the exposure by the plate's own record, Beijing time"""
    return None if p['h'] is None or p['j'] is None or p['site'] != 'BJ' else p['j'] + (p['h'] - 8) / 24 + (p['exp'] or 0) / 2880


def rows(W, bad):
    B, out = {b['p']['name']: b for b in bad}, []
    f = lambda v, d=1: '' if v is None else f'{v:.{d}f}'
    for p, kind, c in W:
        r, e = p.get('right'), envelopes().get(p['name'], {})
        b = B.get(p['name'])
        own_mid, t = own_middle(p), r or p.get('tried')
        out.append([p['name'], p['plate'], p['object'], p['date'], p['start'], p['exp_text'], p['filter'], p['emulsion'], kind, p['other'], f(b and b['year']), f(b and b['error'], 2), f(b and b['sigma']), f(c and c['k'], 3), f(c and c['err'], 3), c['recorded'] if c else '', c['stars_say'] if c else '',
                    f(chi(p, own_mid)), f(chi(p, t[0] + t[1] / 2880) if t else None), T.iso(r[0]) if r else '', r[2] if r else 'open, only filter and emulsion are shown to be exchanged' if 'colours' in kind else '', e.get('written_date', ''), e.get('written_start', ''), e.get('note', '')])
    return out


COLS = ['filename', 'plate_by_the_record', 'object_by_the_record', 'recorded_date', 'recorded_START_O', 'recorded_EXP_O', 'recorded_filter', 'recorded_emulsion', 'kind', 'record_belongs_to', 'year_from_stars', 'error_years', 'sigma_from_recorded_date', 'colour_term', 'colour_error', 'class_by_the_record', 'stars_say',
        'refraction_chi2_with_own_record', 'refraction_chi2_with_the_other_record', 'right_start_ut', 'right_start_from', 'envelope_date', 'envelope_start', 'envelope_note']
