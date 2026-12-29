"""The checks of this folder, started by verify_offline.py in a private copy whose files have been compared with SHA256SUMS.txt.
Order: form of every file, planted damage (including Revision 2 physical output/partition/round-trip/overlap traps),
replay of the measurements, everything rebuilt byte-for-byte, second count with exact discordant keys,
planted errors in the data, narrative facts, and frozen protocol digests."""
import csv, gc, glob, hashlib, json, math, os, re, shutil, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import numpy as np
import build, colour, filters, figure, image_test, make_docs, published, refraction as F, schema, second_count, shutter, starmotion, table as T, wrong_record
FAIL, N, T0 = [], [0], time.time()


def check(name, ok, note=''):
    N[0] += 1
    print(('PASS  ' if ok else 'FAIL  ') + name + (f'  ({note})' if note != '' else ''), flush=True)
    if not ok:
        FAIL.append(name)


def head(t):
    print(f'\n{t}  [{time.time() - T0:.0f} s]', flush=True)


def raw(path):
    with open(path, 'rb') as f:
        return f.read()


def same(a, b):
    """two folders, byte by byte. returns the names that differ"""
    x, y = ({os.path.basename(p): raw(p) for p in glob.glob(d + '/*')} for d in (a, b))
    return sorted(k for k in x.keys() | y.keys() if x.get(k) != y.get(k))


def damage(tmp):
    """one damaged copy of a data/output/verdict file at a time. The form check must find every one and name the file."""
    def cell(f, i, col, new):
        def g(s):
            L = [r for r in csv.reader(s.splitlines())]
            k = L[0].index(col)
            L[i][k] = new(L[i][k]) if callable(new) else new
            from io import StringIO
            o = StringIO()
            csv.writer(o, lineterminator='\n').writerows(L)
            return o.getvalue()
        return f, g

    def row_by_key(f, key_col, key_val, updates):
        def g(s):
            L = [r for r in csv.reader(s.splitlines())]
            hdr = L[0]
            ki = hdr.index(key_col)
            hit = False
            for r in L[1:]:
                if r[ki] == key_val:
                    for col, val in updates.items():
                        r[hdr.index(col)] = val
                    hit = True
                    break
            assert hit, f'{key_val} not found in {f}'
            from io import StringIO
            o = StringIO()
            csv.writer(o, lineterminator='\n').writerows(L)
            return o.getvalue()
        return f, g

    line = lambda f, i, g: (f, lambda s: '\n'.join(g(l) if k == i else l for k, l in enumerate(s.split('\n'))))
    A, R, H, V, O = 'data/plates.csv', 'data/image_test/results.csv', 'data/horizons_places.csv', 'VERDICT.json', 'outputs/plates_checked.csv'
    first = lambda a: lambda s: s.replace('{', '{' + a, 1)
    cases = [
        ('last field of a line missing', *line(A, 1, lambda l: l[:l.rindex(',')])),
        ('one field too many', *line(A, 1, lambda l: l + ',X')),
        ('text after a closing quote', *line(A, 1, lambda l: '"' + l.split(',', 1)[0] + '"x,' + l.split(',', 1)[1])),
        ('30 February', *cell(A, 1, 'date_o', '1964-02-30')),
        ('time with 61 letters', *cell(A, 1, 'start_o', 'x' * 61)),
        ('declination of 95 degrees', *cell(A, 1, 'crval2', '95.0')),
        ('a plate twice', A, lambda s: s + s.split('\n')[-2] + '\n'),
        ('Windows line ends', A, lambda s: s.replace('\n', '\r\n')),
        ('nan as a number', *cell('data/squeeze.csv', 3, 'e1', 'nan')),
        ('1e999 as a number', *cell('data/squeeze.csv', 3, 'e1', '1e999')),
        ('squeeze of a plate that does not exist', *cell('data/squeeze.csv', 1, 'filename', 'BJ0003SD0001')),
        ('squeeze from another sky field', *cell('data/squeeze.csv', 5, 'de0', '-80.00000')),
        ('colour term with a letter', *cell('data/star_colours.csv', 5, 'colour_term', '1.O31')),
        ('three quarters instead of four', *cell('data/star_colours.csv', 5, 'quarters', '1.031 1.031 1.031')),
        ('star list with another sum', *cell('data/squeeze.csv', 5, 'star_list_sha256', '0' * 64)),
        ('year with a negative error', *cell('data/star_years.csv', 5, 'err', '-0.100')),
        ('position with month 13', *cell('data/published_positions.csv', 9, 'mpc_record', lambda v: v[:20] + '13' + v[22:])),
        ('position moved off its plate', *cell('data/published_positions.csv', 9, 'mpc_record', lambda v: v[:44] + ('-' if v[44] == '+' else '+') + '71' + v[47:])),
        ('position of a foreign observatory', *cell('data/published_positions.csv', 9, 'mpc_record', lambda v: v[:77] + '024')),
        ('orbit place without its motion', *cell('data/published_positions.csv', 9000, 'orbit_motion_east_arcsec_per_min', '')),
        ('NaN in a place of Horizons', *cell(H, 2, 'ra_deg', 'NaN')),
        ('another asteroid named', *cell(H, 2, 'horizons_target', '99999 WRONG NAME')),
        ('Horizons line twice', H, lambda s: s + s.split('\n')[-2] + '\n'),
        ('envelope with another archive time', *cell('data/envelopes.csv', 2, 'archive_START_O', '11:11:11')),
        ('negative count', *cell(R, 1, 'asteroids_matched', '-1')),
        ('tested plate removed', R, lambda s: '\n'.join(s.split('\n')[:1] + s.split('\n')[2:])),
        ('order of the draw changed', *cell('data/image_test/draw.csv', 3, 'rank', '7')),
        ('wanted plate called reserve', *cell('data/image_test/draw.csv', 12, 'state', 'reserve, not needed')),
        ('end of an exposure moved by an hour', *cell('data/envelopes.csv', 11, 'written_end', lambda v: v and '%02d' % ((int(v[:2]) + 1) % 24) + v[2:] or '05:00:00')),
        ('sum made of zeros', *cell('receipts/pages.csv', 3, 'sha256', '0' * 64)),
        ('index of one byte', *cell('receipts/pages.csv', 3, 'bytes', '1')),
        ('page of the hunt missing', 'receipts/pages.csv', lambda s: '\n'.join(s.split('\n')[:2] + s.split('\n')[3:])),
        ('a page that names the archive', *cell('receipts/pages.csv', 3, 'lines_on_this_archive', '4')),
        ('an earlier report in a search', *cell('receipts/searches.csv', 2, 'earlier_reports', '1')),
        ('search of another year', *cell('receipts/searches.csv', 2, 'searched_utc', '2025-12-28T14:00:00Z')),
        ('Gaia colours in the usual order', *cell('receipts/gaia_colour_columns.csv', 2, 'archive_phot_r_mean_mag', '11.7076')),
        ('scatter of a field ten times larger', *cell('data/squeeze.csv', 5, 'rms_arcsec', lambda v: '%.2f' % min(59., float(v) * 60))),
        ("time of 30 o'clock in a receipt", *cell('receipts/pages.csv', 1, 'fetched_utc', '2026-02-31T30:00:00Z')),
        ('doubled key', V, first('"hunt": "x",')),
        ('NaN', V, first('"x": NaN,')),
        ('number that overflows', V, first('"x": 1e999,')),
        ('long dash hidden in an escape', V, first('"x": "' + chr(92) + 'u2013",')),
        ('half a character', V, first('"x": "' + chr(92) + 'ud800",')),
        ('list instead of an object', V, lambda s: '[]\n'),
        # Revision 2 Condition 2 & 3 physical output, partition, round-trip, overlap, and guide receipt negative tests:
        ('open-event row T1293 given start_ut', *row_by_key(O, 'filename', 'ZT5711T1293001', {'start_ut': '1957-11-13T12:37:00'})),
        ('unknown-duration UT midpoint SN261 marked right', *row_by_key(O, 'filename', 'ZT6509SN261001', {'status': 'right'})),
        ('round-trip mismatch on start_ut of SN0014', *row_by_key(O, 'filename', 'ZT6409SN14001', {'start_ut': '1964-10-09T16:11:00'})),
        ('un-quarantined N603 physical 4m overlap with N604', *row_by_key(O, 'filename', 'ZT5610N603001', {'START_O_is': 'start', 'start_ut': '1956-10-31T13:23:13', 'middle_ut': '1956-10-31T13:33:13', 'start_ut_minus_START_O_min': '0.0', 'usable_start_ut': 'yes', 'usable_middle_ut': 'yes'})),
        ('unbalanced VERDICT.json partition', V, lambda s: s.replace('"right_as_recorded": 2123', '"right_as_recorded": 2128', 1)),
        ('guide example FITS SHA-256 mismatch', *cell('receipts/guide_example_100010654245248128.csv', 1, 'fits_sha256', 'a' * 64)),
        # Revision 3 ASTRA_R2 Section 8 negative traps:
        ('SD2800 hidden date shift (date_moved_days cleared)', *row_by_key(O, 'filename', 'BJ8603SD2800001', {'date_moved_days': ''})),
        ('T1930 field-mismatch warning cleared to normal', *row_by_key(O, 'filename', 'ZT5711T1930001', {'identity_status': 'normal'})),
        ('SD2899 source crosswalk SHA-256 mismatch', *cell('receipts/sd2899_source_crosswalk.csv', 1, 'image_out_sha256', 'b' * 64)),
        ('missing tenth SkyDex hunt entry (poss1-blue)', 'receipts/pages.csv', lambda s: '\n'.join(l for l in s.split('\n') if 'poss1-blue-plate-timestamp-audit.md' not in l)),
        ('published-position role unbound from selected clock (DA33 BT->UT)', *row_by_key(O, 'filename', 'BJ6504DA033001', {'clock_of_START_O': 'UT', 'recorded_instant_ut': '1965-01-06T23:49:00', 'start_ut': '1965-01-06T23:49:00', 'middle_ut': '1965-01-07T00:19:00', 'start_ut_minus_START_O_min': '0.0'})),
    ]
    for name, f, g in cases:
        p = os.path.join(tmp, f)
        keep = raw(p)
        s = g(keep.decode())
        with open(p, 'wb') as o:
            o.write(s.encode())
        b = schema.problems(tmp)
        check('found: ' + name, s.encode() != keep and bool(b) and b[0].startswith((f, os.path.dirname(f))), b[0][:120] if b else 'NOT FOUND')
        with open(p, 'wb') as o:
            o.write(keep)
    q = sorted(glob.glob(tmp + '/data/image_test/*.npz'))[0]
    keep = raw(q)
    with np.load(q) as z:
        z = {k: z[k] for k in z.files}
    for name, k, new in (('seed of another plate', 'seed', np.array(5)), ('source outside the scan', 'D', z['D'] + np.array([9e4, 0, 0, 0, 0], 'f4')), ('missing night', 'ms', np.delete(z['ms'], 3)), ('infinite place', 'X', np.where(np.arange(z['X'].size).reshape(z['X'].shape) == 7, np.inf, z['X']).astype('f4')), ('exposure of another plate', 'exposure', np.array(777.))):
        np.savez_compressed(q, **{**z, k: new})
        b = schema.problems(tmp)
        check('found: ' + name, bool(b) and b[0].startswith('data/image_test/'), b[0][:110] if b else 'NOT FOUND')
    with open(q, 'wb') as o:
        o.write(keep)
    for name, f in (('program from outside', 'data/x.pyc'), ('unknown table', 'data/more.csv')):
        with open(os.path.join(tmp, f), 'w') as o:
            o.write('a\n1\n')
        b = schema.problems(tmp)
        check('found: ' + name, bool(b) and b[0].startswith(f), b[0][:110] if b else 'NOT FOUND')
        os.remove(os.path.join(tmp, f))
    check('the undamaged copy passes again', not schema.problems(tmp))


def quarter_terms(pos, rest):
    mx, my, q = np.median(pos[:, 0]), np.median(pos[:, 1]), []
    for a in (0, 1):
        for b in (0, 1):
            s = ((pos[:, 0] > mx) == a) & ((pos[:, 1] > my) == b)
            r = colour.term(pos[s], rest[s]) if s.sum() >= 60 else None
            q.append('%.3f' % r[0] if r and r[2] >= 100 else '-')
    return ' '.join(q)


def replays():
    """raw stars to squeeze, year and colour"""
    S, Y, K = ({r['filename']: r for r in T.read(f)} for f in ('squeeze.csv', 'star_years.csv', 'star_colours.csv'))
    L = sorted(os.path.basename(f)[:-4] for f in glob.glob(ROOT + '/data/star_lists/*.npz'))
    a, b, full, exact, col, same_col = 0., 0., 0, 0, 0, 0
    for n in L:
        with np.load(f'{ROOT}/data/star_lists/{n}.npz') as z:
            pos, rest = z['pos'], z['rest']
        r, q = F.squeeze(pos, rest, F.year_of(n)), S[n]
        a = max(a, *(abs(r[k] - float(q[k])) / float(q['err']) for k in ('e1', 'e2')), abs(r['err'] / float(q['err']) - 1), abs(r['stars'] - int(q['stars'])) / 100, abs(r['ra0'] - float(q['ra0'])) * 100, abs(r['de0'] - float(q['de0'])) * 100)
        if n in K:
            q, col = K[n], col + 1
            same_col += (lambda t: abs(t[0] - float(q['colour_term'])) < .0011 and t[2] == int(q['stars']) and quarter_terms(pos, rest) == q['quarters'])(colour.term(pos, rest))
        y, q = starmotion.year(pos, rest), Y.get(n)
        if q and y:
            if len(pos) < 6000:
                full, exact = full + 1, exact + (abs(y[0] - float(q['epoch'])) < .02 and abs(y[1] - float(q['err'])) < .02 and y[2] == int(q['stars']))
            else:
                b = max(b, abs(y[0] - float(q['epoch'])) / y[1])
    check(f'squeeze of the sky field on {len(L)} drawn plates repeated from the stars', a < .1, f'largest difference {a:.3f} of the error')
    check('colour term of the whole plate and of its four quarters repeated from the stars', col > 60 and same_col == col, f'{same_col} of {col} plates of the Xinglong 60/90 cm telescope')
    check('year from star motions repeated on all lists that are complete here', full > 20 and exact == full, f'{exact} of {full}')
    check('year on the lists cut to 6,000 stars agrees within 3 errors', b < 3, f'largest difference {b:.1f}')
    return L


def images():
    """the whole blind search of every plate"""
    R = {r['filename']: r for r in image_test.results()}
    small = min(R, key=lambda n: os.path.getsize(f'{ROOT}/data/image_test/{n}.npz'))
    for n, r in R.items():
        q = image_test.replay(n)
        d = [k for k in r if q.get(k) != r[k]]
        check(f'blind asteroid search repeated: {n}', q.keys() == r.keys() and not d, f"lnL {r['lnl']}, {r['asteroids_matched']} asteroids, reported: {r['reported']}" if not d else str(d))
        if n == small:
            P, D, dr, seed = image_test.load(n)
            D[:, 0] *= -1
            check('planted: the same scan as a mirror image is not the same result', '%.2f' % P.search(D, dr, 6)['lnl'] != r['lnl'])


def planted(P, n):
    """errors put into the data on purpose: do the methods see them?"""
    def again(change):
        Q = T.plates()
        change(Q)
        return Q

    def shift(Q):
        for p in [p for p in Q if p['site'] == 'BJ' and p['h'] is not None and p['j']][::8]:
            p['h'] += 8
            if p['h'] >= 24:
                p['h'], p['j'] = p['h'] - 24, p['j'] + 1
            p['moved8'] = True
    Q = T.measure(again(shift))
    k = [T.family(p['d']) for p in Q if p.get('moved8') and p.get('ok')]
    acc = sum(d['BT'] < T.NEED for d in k)
    check('planted: every eighth Beijing plate moved by 8 hours is rejected', acc < .12 * len(k), f'{acc} of {len(k)} still accepted')
    good = sum(T.family(p['d'])['BT'] < T.NEED for p in P if p['site'] == 'BJ' and p.get('ok')) / sum(bool(p.get('ok')) for p in P if p['site'] == 'BJ')
    S = {p['name']: p for p in P if p['site'] == 'BJ' and p.get('ok')}
    names, tot, hit = sorted(S), 0, 0
    order = np.random.default_rng(3).permutation(len(names))
    for a, b in zip(names[::4], order[::4]):
        p, f = S[a], S[names[b]]
        if abs(p['de'] - f['de']) < 15 and a != names[b]:
            tot += 1
            g = dict(f['fit'], ra0=p['fit']['ra0'], de0=p['fit']['de0'])
            c = F.chi2('BJ', g, np.array([(F.gmst(T.to_ut('BT', p['j'], p['h'], 'BJ') + p['add']) + F.LON['BJ']) % 360]))[0] - F.blind('BJ', g)['chi']
            hit += c < T.NEED
    check('planted: with the squeeze of another plate the clock is right by chance only', hit / tot < .5 * good, f'{hit} of {tot}, true plates {100 * good:.0f} per cent')

    def half(Q):
        for p in Q:
            if p['site'] == 'ZT' and p['series'] == 'SN' and p['h'] is not None and p['exp']:
                p['h'] -= p['exp'] / 120
    Q = T.measure(again(half))
    T.assign(Q)
    for p in Q:
        p['days'] = 0
    a, b = (x['start_or_middle_from_refraction']['Purple Mountain, SN, 1964 to 1986']['fraction'] for x in (n, dict(start_or_middle_from_refraction=build.fractions(Q))))
    check('planted: SN plates whose START_O is moved to the true start are seen as such', abs(b - a - 1) < .15, f'fraction {a} becomes {b}')
    A = {t: len({x[0] for x in g}) for t, g in published.groups(P, 37)[0].items()}
    check('planted: with the clock moved by 37 minutes the published positions fit by chance only', sum(A.values()) < .1 * sum(n['start_or_middle_from_published_positions'][t]['START_is_middle']['plates'] for t in ('09', '10', '11')), str(A))
    Q = T.plates()
    by, put = {(p['series'], p['number']): p for p in Q if p['site'] == 'BJ' and p['tel'] == '03'}, []
    good = {c['name'] for c in filters.measured(Q) if not c['stars_say']}
    for (s, k), a in sorted(by.items()):
        b = by.get((s, k + 1))
        if b and {a['name'], b['name']} <= good and {filters.recorded(a), filters.recorded(b)} == {'blue', 'yellow'} and wrong_record.apart(a, b) < 4 and not {a['name'], b['name']} & set(sum(put, ())):
            put.append((a['name'], b['name']))
            for f in ('filter', 'emulsion'):
                a[f], b[f] = b[f], a[f]
    X = wrong_record.exchanged_filters(filters.measured(Q))
    hit = sum(X.get(a) == b and X.get(b) == a for a, b in put)
    check('planted: blue and yellow neighbours whose filters are exchanged are found as pairs', len(put) > 50 and hit >= .95 * len(put), f'{hit} of {len(put)} pairs')
    L, Q, right = shutter.load(), {p['name']: p for p in P}, []
    for k, z in L.items():
        e = Q[k]['exp']
        if Q[k]['tel'] == '09':
            y = shutter.plate([(S, t + e / 2, w, l) for S, t, w, l in z], e, e <= 45)
            right.append(shutter.near(y, 0) - shutter.near(y, e / 2) < -4 and abs(shutter.best(y)[0] - e / 2) <= 6)
    check('planted: with START_O moved to the true start the pixels say start', len(right) == 6 and all(right), f'{sum(right)} of {len(right)} scans of telescope 09')
    turned = [(shutter.plate([(S[:, ::-1], t, w, l) for S, t, w, l in z], Q[k]['exp'], True).max(), shutter.plate(z, Q[k]['exp'], True).max()) for k, z in L.items() if Q[k]['tel'] == '09' and Q[k]['exp'] <= 45]
    check('planted: with the strips turned round ln L falls below half on the short plates, because the mark comes after the line', len(turned) == 4 and all(a < b / 2 for a, b in turned), ', '.join(f'{b:.0f} becomes {a:.0f}' for a, b in turned))
    Q = T.plates()
    import dates
    s, two = dates.twins(Q)
    b = s[0][1]
    b['j'] += 1
    check('planted: a twin plate with another date is found', len(dates.twins(Q)[1]) == len(two) + 1)


def facts(P, n):
    """numbers and names that stand in the texts as words and are checked directly against outputs"""
    with open(ROOT + '/outputs/plates_checked.csv', encoding='utf8', newline='') as f:
        O = {r['filename']: r for r in csv.DictReader(f)}
    with open(ROOT + '/outputs/years_from_star_motions.csv', encoding='utf8', newline='') as f:
        Y = list(csv.DictReader(f))
    with open(ROOT + '/outputs/records_of_other_plates.csv', encoding='utf8', newline='') as f:
        X = {r['filename']: r for r in csv.DictReader(f)}
    with open(ROOT + '/outputs/asteroid_test.csv', encoding='utf8', newline='') as f:
        AT = {r['filename']: r for r in csv.DictReader(f)}
    R = published.readings(P)
    check('reconciled full public census is 15,696 plates (13,975 timed and positioned)', len(O) == 15696 and n['with_date_and_time'] == 13975 and n['partition_exact']['sum_check'] == 13975)
    rel_s = n['photometric_release']['exact_filename_stem_join']
    rel_e = n['photometric_release']['exposure_level_join_with_demonstrated_sd2899_alias']
    check('SD2899 dual photometric joins (15,679/10,718 exact-stem vs 15,680/10,719 exposure-level, 12,114 sources)',
          (rel_s['common_with_15696_image_inventory'], rel_s['in_repaired_batch'], rel_e['common_exposures'], rel_e['in_repaired_batch'], rel_e['alias_matched_sources']) == (15679, 10718, 15680, 10719, 12114))
    check('ZT5711T1930001 flagged target_field_mismatch and Protocol 3 numbered-OBJECT status delimited',
          O['ZT5711T1930001']['identity_status'] == 'target_field_mismatch' and O['ZT5711T1930001']['usable_start_ut'] == 'no' and
          n['protocol3_by_year_summary']['numbered_object_check']['full_protocol3_field_test_status'] == 'incomplete_delimited_to_mpc_linked_subset_plus_t1930_horizons_check')
    # Revision 4 unified numbered-target census: 4 positive controls, 1 negative control, zero lost links, and summary-vs-detail parity
    raw_tok, cat_tok = build.classify_numbered_object_tokens(P)
    p3_num = n['protocol3_by_year_summary']['numbered_object_check']
    alph = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
    mpc_links = {
        (r['filename'], alph.index(r['mpc_record'][:5].strip()[0]) * 10000 + int(r['mpc_record'][:5].strip()[1:]))
        for r in published.load()
        if r['orbit_ra_deg'] and re.fullmatch(r'[A-Za-z0-9][0-9]{4}', r['mpc_record'][:5].strip())
    }
    conf_set = cat_tok['confirmed_minor_planet_target']
    non_ast_set = cat_tok['non_asteroid_field_annotation']
    pos_ok = (
        {num for f, num in conf_set if f == 'ZT7209SN1003001'} == {433} and ('ZT7209SN1003001', 433) in mpc_links
        and {num for f, num in conf_set if f == 'ZT7209SN1004001'} == {433} and ('ZT7209SN1004001', 433) in mpc_links
        and {num for f, num in conf_set if f == 'ZT5611T872001'} == {111, 167, 201} and all(('ZT5611T872001', k) in mpc_links for k in (111, 167, 201))
        and {num for f, num in conf_set if f == 'ZT5410N78001'} == {1020, 1097} and ('ZT5410N78001', 1097) in mpc_links
        and {num for f, num in conf_set if f == 'ZT7509SN1577001'} == {269, 885, 1148, 1397, 1425} and all(('ZT7509SN1577001', k) in mpc_links for k in (269, 1397, 1425))
    )
    check('numbered-OBJECT positive controls (Eros SN1003/1004, T872, N78, SN1577) retained and linked', pos_ok)
    check('numbered-OBJECT negative control (BJ8004DA2194001 Coma Galaxies ClusTir(1)) classified non-asteroid',
          ('BJ8004DA2194001', 1) in non_ast_set and ('BJ8004DA2194001', 1) not in conf_set)
    check('numbered-OBJECT unified census loses 0 of 6,912 linked pairs and partitions all 5,948 raw plates / 10,681 pairs',
          p3_num['linked_pairs_omitted_by_classification'] == 0
          and (raw_tok & mpc_links) == (conf_set & mpc_links)
          and p3_num['raw_parenthesized_tokens']['mpc_linked_pairs'] == 6912
          and p3_num['confirmed_minor_planet_target']['mpc_linked_pairs'] == 6912
          and p3_num['confirmed_minor_planet_target']['plates'] + p3_num['non_asteroid_field_annotation']['plates'] + p3_num['ambiguous_parenthesized_token']['plates'] == p3_num['raw_parenthesized_tokens']['plates'] == 5948
          and p3_num['confirmed_minor_planet_target']['pairs'] + p3_num['non_asteroid_field_annotation']['pairs'] + p3_num['ambiguous_parenthesized_token']['pairs'] == p3_num['raw_parenthesized_tokens']['pairs'] == 10681)
    # Summary-vs-detail parity across RED_TEAM_AUDIT.md, REPORT.md, VERDICT.json, COLUMNS.md, and SD2899 receipts
    rt_txt = raw(ROOT + '/RED_TEAM_AUDIT.md').decode('utf8')
    rp_txt = raw(ROOT + '/REPORT.md').decode('utf8')
    col_txt = raw(ROOT + '/COLUMNS.md').decode('utf8')
    inv_txt = raw(ROOT + '/receipts/inventory_reconciliation.csv').decode('ascii')
    cw_txt = raw(ROOT + '/receipts/sd2899_source_crosswalk.csv').decode('ascii')
    vd_obj = json.loads(raw(ROOT + '/VERDICT.json').decode('utf8'))
    vc = vd_obj['other_errors']['protocol3_numbered_object_census']
    check('summary-vs-detail parity across VERDICT.json, RED_TEAM_AUDIT.md, REPORT.md, and numbers.json',
          vc['confirmed_minor_planet_target']['plates'] == p3_num['confirmed_minor_planet_target']['plates']
          and vc['confirmed_minor_planet_target']['mpc_linked_plates'] == p3_num['confirmed_minor_planet_target']['mpc_linked_plates'] == 4068
          and vc['confirmed_minor_planet_target']['mpc_linked_pairs'] == p3_num['confirmed_minor_planet_target']['mpc_linked_pairs'] == 6912
          and vc['raw_parenthesized_tokens']['max_oc_deg'] == p3_num['raw_parenthesized_tokens']['max_oc_deg']
          and f"{p3_num['confirmed_minor_planet_target']['plates']:,}" in rt_txt
          and f"{p3_num['confirmed_minor_planet_target']['plates']:,}" in rp_txt
          and f"{p3_num['confirmed_minor_planet_target']['mpc_linked_pairs']:,}" in rt_txt
          and f"{p3_num['confirmed_minor_planet_target']['mpc_linked_pairs']:,}" in rp_txt
          and '4,027' not in rt_txt and '6,694' not in rt_txt)
    check('SD2899 literal filenames and both numeric join totals documented in receipts and COLUMNS.md',
          all('BJ8703SD2899001-B.fits' in x and 'BJ87003SD2899001.out' in x for x in (inv_txt, cw_txt, col_txt))
          and all(t in inv_txt and t in cw_txt for t in ('15679', '10718', '15680', '10719'))
          and all(t in col_txt for t in ('15,679', '10,718', '15,680', '10,719')))
    check('BJ8603SD2800001 exposes date_moved_days=-1 and date_evidence=summer_time_crossed_midnight (applied once)',
          O['BJ8603SD2800001']['date_moved_days'] == '-1' and O['BJ8603SD2800001']['date_basis'] == 'summer time crossed midnight' and
          O['BJ8603SD2800001']['date_evidence'] == 'summer_time_crossed_midnight' and O['BJ8603SD2800001']['start_ut'] == '1986-06-04T15:46:22')
    check('literal status==right (2,135) vs exclusive partition right_as_recorded (2,123) qualified',
          sum(r['status'] == 'right' for r in O.values()) == 2135 and n['status_right_literal'] == 2135 and n['right_as_recorded'] == 2123)
    check('repaired FITS plate IDs in outputs (SN2339, SN2893, SN3096, SN2771, SN2772, T2231, SD2024)',
          (O['ZT7909SN2339001']['plate'], O['ZT8109SN2893001']['plate'], O['ZT8209SN3096001']['plate'],
           O['ZT8109SN2771001']['plate'], O['ZT8109SN2772001']['plate'], O['ZT6011T2231001']['plate'],
           O['BJ8303SD2024001']['recorded_EXP_O']) == ('SN2339', 'SN2893', 'SN3096', 'SN2771', 'SN2772', 'T2231', '10.0,100.0m'))
    check('open-event N601-N603 and T1293 leave physical start_ut/middle_ut blank with rival hypotheses',
          all(O[k]['START_O_is'] == 'open' and not O[k]['start_ut'] and not O[k]['middle_ut'] and O[k]['rival_hypotheses_ut'] for k in ('ZT5610N601001', 'ZT5610N602001', 'ZT5610N603001', 'ZT5711T1293001')))
    check('unknown-duration UT midpoints (41 rows) keep middle_ut, leave start_ut blank, never status=right',
          sum(r['START_O_is'] == 'middle' and r['duration_status'] != 'parsed' and r['clock_of_START_O'] == 'UT' for r in O.values()) == 41 and
          all(not r['start_ut'] and r['middle_ut'] and r['status'] != 'right' for r in O.values() if r['START_O_is'] == 'middle' and r['duration_status'] != 'parsed' and r['clock_of_START_O'] == 'UT'))
    a = sorted((O[k]['recorded_date'], v[1][:5]) for k, v in R.items() if k.startswith('QD8508Ha'))
    check('comet Halley 1985: 3 plates with the start to 24 September, 8 with the middle from 25 September', [x[1] for x in a] == ['start'] * 3 + ['middl'] * 8 and a[2][0] == '1985-09-24' and a[3][0] == '1985-09-25', str(len(a)))
    qd_co = n['start_or_middle_from_published_positions']['comets_of_Qingdao_and_Xinglong_against_JPL_Horizons']['Qingdao, middle']
    bj_co = n['start_or_middle_from_published_positions']['comets_of_Qingdao_and_Xinglong_against_JPL_Horizons']['Beijing (station 324, Shaho), start, or end of the line']
    check('Qingdao qualifying direct comets = 11 (median +0.133m) and Beijing station 324 Shaho 62P = 3 (max 4.45m)',
          qd_co['positions'] == 11 and abs(qd_co['median_time_error_min'] - 0.133) < 0.01 and bj_co['positions'] == 3 and abs(bj_co['largest_time_error_min'] - 4.451) < 0.02,
          f"QD={qd_co['positions']} ({qd_co['median_time_error_min']:+.3f}m), BJ324={bj_co['positions']} (max {bj_co['largest_time_error_min']:.3f}m)")
    check('DA33, DA35 and DA39: Beijing time and start at station 324', {O[k]['plate']: v[:2] for k, v in R.items() if k.startswith('BJ')} == dict.fromkeys(('DA33', 'DA35', 'DA39'), ('BT', 'start, or end of the line')))
    t = sorted((O[k]['recorded_date'], v[1]) for k, v in R.items() if k.startswith('ZT') and k[4:6] == '11')
    s, m = [d for d, w in t if w.startswith('start')], [d for d, w in t if w == 'middle']
    check('telescope 11: 357 starts through 1957-01-06 + 1 open T1293, first middle 1957-04-02', len(s) == 358 and m[0] == '1957-04-02' and s[-2] == '1957-01-06' and s[-1] == '1957-11-13', f'{s[-2:]}, {m[0]}')
    c = {k: sum(r['status'] == k for r in O.values()) for k in {r['status'] for r in O.values()}}
    check('small groups: 11 plates of 2 June 1986, 6 of 3 May 1986, 8 of November 1990', (c['Beijing time, hour taken off by mistake'], c['Beijing time, read as UT although 12 hours too large'], c['sidereal time minus 8 hours']) == (11, 6, 8))
    check('13 plates with another year and no known reason, named in the report', sorted(r['plate'] for r in Y if not r['explained_by']) == sorted('G63062 CL31 CL56 CL53 Q358 DA694 61077 T1368 T2829 57003 V64094 249 DA1119'.split()))
    p = next(p for p in P if p['name'] == 'ZT6511SN255001')
    h = lambda d: math.degrees(math.asin((lambda f, e, H: math.sin(f) * math.sin(e) + math.cos(f) * math.cos(e) * math.cos(H))(math.radians(32.067), math.radians(p['de']), math.radians(second_count.sidereal(d + p['h'] / 24, 118.821) - p['ra']))))
    check('sn255: field 16 degrees below the horizon in April, above it in June', abs(h(T.day('1965-04-01')) + 16) < 1 and h(T.day('1965-06-01')) > 15, f"{h(T.day('1965-04-01')):.1f} and {h(T.day('1965-06-01')):.1f} degrees")
    q = [X[f'BJ8203SD{k}001'] for k in range(1454, 1458)]
    e = [r for r in Y if r['plate'] in ('SD1454', 'SD1455', 'SD1456', 'SD1457')]
    check('SD1454 to SD1457: all four rejected with the recorded time, three of them below the horizon, stars of 1982.3', [float(r['refraction_chi2_with_own_record']) >= 25 for r in q] == [True] * 4 and sum(float(r['refraction_chi2_with_own_record']) > 9000 for r in q) == 3 and len(e) == 4 and all(abs(float(r['year_from_stars']) - 1982.3) < .2 for r in e))
    r = [O[k] for k in ('ZT6409SN14001', 'ZT6409SN13002')]
    check('user guide: SN0014/SN0013 both begin at 16:06, SN2833 shift is exact -35.5 min',
          [x['recorded_START_O'][:5] for x in r] == ['16:21', '16:36'] and {x['start_ut'][11:16] for x in r} == {'16:06'} and O['ZT8109SN2833001']['start_ut_minus_START_O_min'] == '-35.5')
    check('asteroid test: DA3718 prospective miss (+1442.5m) preserved and A6 recorded times marked untested',
          abs(float(AT['BJ8304DA3718001']['found_minus_pretest_min']) - 1442.5) < 1.0 and
          all(AT[k]['recorded_time_in_search_window'] == 'no' and AT[k]['asteroids_at_recorded_time'] == '' for k in ('BJ8504DA4138001', 'BJ7904DA2093001', 'BJ8203SD1454001')))
    check('largest shift of a clock on one date: about 17 hours', 16.5 < max(abs(float(r['start_ut_minus_START_O_min'])) for r in O.values() if r['status'] == 'sidereal time' and r['start_ut_minus_START_O_min']) / 60 < 17.5)


def main():
    head('1. Form, physical semantics, round-trips, and fit of every file')
    b = schema.problems(ROOT)
    for x in b[:20]:
        print('      ' + x)
    check('all files have the expected form, physical invariants, and fit together', not b)
    if b:
        return
    head('2. Damaged copies and semantic violations must be found')
    tmp = tempfile.mkdtemp(prefix='cn_plates_')
    try:
        c = os.path.join(tmp, 'c')
        shutil.copytree(ROOT, c)
        damage(c)
        schema._seen.clear()
        gc.collect()
        head('3. Measurements repeated from the raw numbers')
        replays()
        gc.collect()
        images()
        gc.collect()
        head('4. Everything rebuilt and compared byte by byte')
        n, P, info = build.main(os.path.join(tmp, 'outputs'))
        d = same(os.path.join(tmp, 'outputs'), os.path.join(ROOT, 'outputs'))
        check('tables of outputs/', not d, d or 'identical')
        if d:
            check('figures, texts and all that follows are not looked at, because the tables do not come from the data', False)
            return
        figure.main(os.path.join(tmp, 'figures'), (n, P, info), os.path.join(tmp, 'outputs'))
        d = same(os.path.join(tmp, 'figures'), os.path.join(ROOT, 'figures'))
        check('figures', not d, d or 'identical')
        docs = make_docs.make(n, P, info)
        for k, s in docs.items():
            with open(os.path.join(ROOT, k), encoding='utf8', newline='') as f:
                check(f'{k} is what the numbers give', f.read() == s)
        del docs, info
        gc.collect()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    head('5. A second count with matched definitions and exact discordant keys')
    c, m = second_count.count(), second_count.middle_or_start()
    main_keys = {k: set() for k in ('BJ_only_BT', 'BJ_only_UT', 'ZT_only_BT', 'ZT_only_UT')}
    for p in P:
        if not p.get('ok') or p['label']:
            continue
        if p['site'] == 'BJ' and p['tel'] not in ('03', '04'):
            continue
        if p['site'] not in ('BJ', 'ZT'):
            continue
        f = T.family(p['d'])
        u, b_bt = f.get('UT', 9e9) < T.NEED, f.get('BT', 9e9) < T.NEED
        if u != b_bt:
            main_keys[p['site'] + ('_only_UT' if u else '_only_BT')].add(p['name'])
    for s, a in (('Beijing', 'BJ'), ('Purple Mountain', 'ZT')):
        d_bt = sorted(c['keys'][a + '_only_BT'] ^ main_keys[a + '_only_BT'])
        d_ut = sorted(c['keys'][a + '_only_UT'] ^ main_keys[a + '_only_UT'])
        check(
            f'{s}: matched-definition refraction clock votes (BT, UT)',
            len(d_bt) <= 5 and len(d_ut) <= 5,
            f"sc=[{c[a+'_only_BT']}, {c[a+'_only_UT']}] main=[{len(main_keys[a+'_only_BT'])}, {len(main_keys[a+'_only_UT'])}] discordant_BT={d_bt} discordant_UT={d_ut}",
        )
    o = n['start_or_middle_from_published_positions']
    A_main, B_main = published.groups(P)
    check('telescope 10: first plate with the middle is N604 of 31 October 1956', m['first_middle'] == ('1956-10-31', 604))
    for t in ('10', '11'):
        a_cnt, b_cnt = m['telescope_' + t], (o[t]['START_is_start']['plates'], o[t]['START_is_middle']['plates'])
        d_b = sorted(m['keys'][t + '_B'] ^ {x[0] for x in B_main[t]})
        d_a = sorted(m['keys'][t + '_A'] ^ {x[0] for x in A_main[t]})
        check(f'telescope {t}: exact matched plates with start and middle', not d_b and not d_a, f'sc={a_cnt} main={b_cnt} discordant_B={d_b} discordant_A={d_a}')
    a_tt, b_sec, q_tt = second_count.two_tubes(), o['second_exposures_on_telescope_09'], o['two_tubes_of_telescope_09']
    x_sec = [b_sec[k]['plates'] for k in ('START_O_is_the_middle', 'START_O_is_the_start')]
    check('telescope 09: exact matched plates with a position on a second exposure (middle, start)', a_tt['second'] == x_sec, f"sc={a_tt['second']}, main={x_sec}")
    # Exact pair-key symmetric-difference comparison for telescope 09 double-tube pairs
    L09 = sorted((p for p in P if p['site'] == 'ZT' and p['tel'] == '09' and p['exp'] and p['h'] is not None and p['j'] and p['ra'] is not None), key=lambda p: (published._sec_of(p), p['name']))
    main_pairs = dict(middle=set(), start=set(), neither=set())
    for pa, pb in zip(L09, L09[1:]):
        ds, ea, eb = published._sec_of(pb) - published._sec_of(pa), published._exp_sec(pa), published._exp_sec(pb)
        if abs(ds) < 2400 and abs(pa['de'] - pb['de']) < 1 and abs((pa['ra'] - pb['ra'] + 180) % 360 - 180) * np.cos(np.radians(pa['de'])) < 1 and abs(ea - eb) >= 540:
            main_pairs['middle' if abs(2 * ds - (eb - ea)) < 120 else 'start' if abs(ds) < 60 else 'neither'].add((pa['name'], pb['name']))
    d_pm = sorted(a_tt['pair_keys']['middle'] ^ main_pairs['middle'])
    d_ps = sorted(a_tt['pair_keys']['start'] ^ main_pairs['start'])
    d_pn = sorted(a_tt['pair_keys']['neither'] ^ main_pairs['neither'])
    check('telescope 09: exact matched double-tube pair keys (middle, start, neither)', not d_pm and not d_ps and not d_pn, f"sc={a_tt['pairs']} main={[q_tt['middle'], q_tt['start'], q_tt['neither']]} diff=({len(d_pm)},{len(d_ps)},{len(d_pn)})")
    head('6. Planted errors in the data')
    planted(P, n)
    head('7. Facts that the texts name in words')
    facts(P, n)
    head('8. Protocols')
    for f in sorted(glob.glob(ROOT + '/protocol/*.sha256')):
        for l in raw(f).decode('utf8').split('\n'):
            if re.match('[0-9a-f]{64} ', l):
                h, k = l.split()[0], os.path.basename(l.split()[-1].lstrip('*'))
                q = os.path.join(ROOT, 'protocol', k)
                check(f'{k} has the sum written down when it was frozen', os.path.exists(q) and hashlib.sha256(raw(q)).hexdigest() == h)


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        import traceback
        t = traceback.extract_tb(e.__traceback__)[-1]
        check(f'no check may stop: {type(e).__name__}: {str(e)[:200]}', False, f'{os.path.basename(t.filename)} line {t.lineno}')
    print(f'\n{N[0] - len(FAIL)} of {N[0]} checks passed in {time.time() - T0:.0f} s')
    print('RESULT: ' + ('PASS' if not FAIL else 'FAIL: ' + '; '.join(FAIL)[:1500]))
    sys.exit(bool(FAIL))
