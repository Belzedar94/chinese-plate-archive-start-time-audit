"""What every file of this folder may contain. problems(root) returns a list of messages 'file, line, column: reason', empty if all is well.
Tables must be written exactly as Python's csv module writes them, so that a stray quote or a missing field cannot pass.
Revision 2 upgrades:
  - Checks ALL 15,811 MPC associations in data/published_positions.csv (fixes dict-overwrite bug on shared MPC lines) and requires
    qualifying role-passing MPC associations for every published-position timing claim in outputs/plates_checked.csv.
  - Enforces strict physical column semantics on outputs/plates_checked.csv (open-event blank physical times, unknown-duration
    midpoints never 'right' or given start_ut, exact round-trip back to recorded clock/date/exposure, no 1956-10-31 N603/N604 overlap).
  - Enforces exact 100% partition balance and coverage parity on VERDICT.json.
  - Validates receipts/guide_example_100010654245248128.csv, receipts/inventory_reconciliation.csv, and receipts/header_normalization_log.csv."""
import csv, datetime as dt, hashlib, io, json, math, os, re, zipfile
from collections import Counter, defaultdict
import xml.etree.ElementTree as ET
import numpy as np
PLATE = r'(BJ|ZT|SH|YN|QD)[\w&@#()+.\[\]-]{3,28}'
SHA = r'[0-9a-f]{64}'
PLAIN = r'[ -~]*'                                             # printable ASCII
# dates and times that the archive itself gives in another form. Nothing else is let through
ODD_DATE = {'1951-09', '1956-09', '1957-11-14?', '1971-11-31', '1972-10', '1983-11-03,20:50:00', '1963-10', '1963-01', '1957-08', '1957-09', '1964-01-18?'}
START = r'(\((ST|st|BJ|bj|UT|ut|MT)\) ?)?\d{1,2}:\d\d:(\d{1,2}(\.\d)?|\ds|m\d)|-999'
OTHER_RECORD = {'BJ8203SD%d001' % k for k in range(1454, 1459)} | {'BJ8104DA2923001'}      # plates whose envelope shows that the archive's exposure is not theirs
EXP = r'-999|\??\d+(\.\d+)?m{0,2}|\d+(\.\d+)?sm|\d+m\d+sm|\d+m\.\dm|\d+(\.\d+)?[*+,]\d+(\.\d+)?m|\d+(\.\d+)?m,\d+(\.\d+)?m|\d/\d\dsm|\dh\d\dm\d\dsm'


class Bad(ValueError):
    pass


def text(rx):
    c = re.compile(rx)

    def f(v):
        if not c.fullmatch(v):
            raise Bad(f'{v[:40]!r} has an unexpected form')
    return f


def number(lo, hi, form=r'-?\d+(\.\d+)?(e[+-]\d\d)?', empty=False):
    c = re.compile(form)

    def f(v):
        if v == '' and empty:
            return
        if not c.fullmatch(v) or not math.isfinite(float(v)) or not lo <= float(v) <= hi:
            raise Bad(f'{v[:40]!r} is no number from {lo} to {hi} in the usual form')
    return f


def real_date(v):
    if v not in ODD_DATE:
        try:
            if dt.date.fromisoformat(v).isoformat() != v:
                raise ValueError
        except ValueError:
            raise Bad(f'{v[:40]!r} is no date') from None


def moment(v):
    try:
        if dt.datetime.strptime(v, '%Y-%m-%dT%H:%M:%SZ').strftime('%Y-%m-%dT%H:%M:%SZ') != v:
            raise ValueError
    except ValueError:
        raise Bad(f'{v[:40]!r} is no time in UTC') from None


def quarters(v):
    for q in v.split(' ') if v else []:
        if q != '-':
            a = q.split(':')
            if len(a) != 2:
                raise Bad('not a year with its error')
            number(-2000, 6000)(a[0])
            number(0, 9999)(a[1])


def mpc(v):
    import published
    try:
        j, a, d, s = published.parse(v)
    except ValueError as e:
        raise Bad(str(e)[:80]) from None
    if not (2415020 < j < 2451545 and 0 <= a < 360 and -90 <= d <= 90 and s in ('324', '327', '330', '334')):
        raise Bad('place, time or station outside the archive')


P, D5, YES = text(PLATE), r'-?\d+\.\d{5}', text('yes|no')
TABLES = {
    'data/plates.csv': dict(key=('filename',), columns=dict(filename=P, tele_id=text(r'0[1-589]|1[01]|1500|-999'), cd_pla=text(PLAIN), object=text(PLAIN), date_o=real_date, start_o=text(START), exp_o=text(EXP), filter_o=text(PLAIN), imagetyp=text(PLAIN),
                                                          crval1=number(-1, 398), crval2=number(-90, 90), naxis1=number(5000, 30000), cd1_1=number(-.002, .002, r'-?\d+(\.\d+)?([eE]-?\d+)?'), cd2_1=number(-.002, .002, r'-?\d+(\.\d+)?([eE]-?\d+)?'))),
    'data/squeeze.csv': dict(key=('filename',), columns=dict(filename=P, stars=number(20, 6000, r'\d+'), ra0=number(0, 360, D5), de0=number(-90, 90, D5), e1=number(-1, 1), e2=number(-1, 1), err=number(1e-9, 1), rms_arcsec=number(.01, 60), star_list_sha256=text(SHA + '|'))),
    'data/star_years.csv': dict(key=('filename',), columns=dict(filename=P, stars=number(20, 20000, r'\d+'), epoch=number(-2000, 6000), err=number(.001, 9999), epoch2=number(-2000, 6000, empty=True), err2=number(.001, 9999, empty=True), quarters=quarters, star_list_sha256=text(SHA))),
    'data/star_colours.csv': dict(key=('filename',), columns=dict(filename=P, stars=number(40, 6000, r'\d+'), colour_term=number(-9, 9, r'-?\d+\.\d{3}'), err=number(.001, 9, r'\d+\.\d{3}'), quarters=text(r'((-|-?\d+\.\d{3})( (-|-?\d+\.\d{3})){3})?'))),
    'receipts/gaia_colour_columns.csv': dict(key=('source_id',), columns=dict(source_id=text(r'\d{15,19}'), archive_phot_g_mean_mag=number(0, 25), archive_phot_r_mean_mag=number(0, 25), archive_phot_b_mean_mag=number(0, 25), gaia_dr3_g=number(0, 25), gaia_dr3_bp=number(0, 25), gaia_dr3_rp=number(0, 25))),
    'receipts/guide_example_100010654245248128.csv': dict(key=('source_id', 'row_index'), columns=dict(source_id=text(r'\d{15,19}'), fits_sha256=text(SHA), fits_bytes=number(1, 1e8, r'\d+'), row_index=number(1, 100, r'\d+'), filename=P, band=text('[UBVRI]'), obs_date=real_date, obs_start=text(START), exp_time=text(EXP), mag_corr=number(0, 25), fit_sigma=number(0, 9))),
    'receipts/inventory_reconciliation.csv': dict(key=('filename',), columns=dict(filename=P, in_live_fits_index=YES, in_live_out_index=YES, in_live_phot_index=YES, disposition=text('included_v2|phot_only_exact_stem_aliased_to_BJ87003SD2899001'), note=text(PLAIN))),
    'receipts/sd2899_source_crosswalk.csv': dict(key=('image_filename', 'photometric_filename'), columns=dict(image_filename=P, image_out_file=text(r'BJ87003SD2899001\.out'), photometric_filename=P, photometric_fits_file=text(r'BJ8703SD2899001-B\.fits'), photometric_band=text('[UBVRI]'), image_out_bytes=number(1, 1e9, r'\d+'), image_out_sha256=text(SHA), phot_fits_bytes=number(1, 1e9, r'\d+'), phot_fits_sha256=text(SHA), short_key_fits_http_status=number(100, 599, r'\d+'), short_key_fits_warning_sha256=text(SHA), rows_compared=number(1, 1e6, r'\d+'), exact_id_and_pos_mag_matches=number(1, 1e6, r'\d+'), distinct_gaia_dr2_ids=number(1, 1e6, r'\d+'), distinct_xy_mag_triples=number(1, 1e6, r'\d+'), max_numeric_abs_diff=number(0, 1), exact_stem_join_common=number(1, 1e6, r'\d+'), exact_stem_join_in_batch=number(1, 1e6, r'\d+'), exposure_alias_join_common=number(1, 1e6, r'\d+'), exposure_alias_join_in_batch=number(1, 1e6, r'\d+'), note=text(PLAIN))),
    'receipts/t1930_horizons_check.csv': dict(key=('filename', 'asteroid_number'), columns=dict(filename=P, fits_first_8640b_sha256=text(SHA), recorded_date=real_date, recorded_start_o=text(START), object=text(PLAIN), header_ra_deg=number(0, 360, D5), header_dec_deg=number(-90, 90, D5), field_corner_bound_deg=number(0.1, 20), asteroid_number=number(1, 999999, r'\d+'), asteroid_name=text(PLAIN), horizons_center=text(r'330@399'), horizons_jd_ut=number(2415020, 2451545), horizons_ra_deg=number(0, 360), horizons_dec_deg=number(-90, 90), separation_deg=number(0, 180, D5), disposition=text('target_field_mismatch|in_field_match'))),
    'receipts/header_normalization_log.csv': dict(key=('filename', 'field'), columns=dict(filename=P, field=text('cd_pla|object|filter_o|exp_o|ALL'), v1_csv_value=text(PLAIN), fits_header_value=text(PLAIN), reason=text(PLAIN))),
    'data/envelopes.csv': dict(key=('envelope_id',), columns=dict(reading=text('blind|blind, after midnight|later, archive value in sight'), filename=P, plate=text(PLAIN), archive_date=text(r'(\d{4}-\d\d-\d\d)?'), archive_START_O=text(r'(\d\d:\d\d:\d\d(\.\d)?|-999)?'), written_date=text(r'(\d{4}-\d\d-\d\d(/(\d\d-){0,2}\d\d)?)?'), written_start=text(r'(\d\d:\d\d(:\d\d(\.\d)?)?)?'), written_end=text(r'(\d\d:\d\d(:\d\d(\.\d)?)?)?'),
                                                                 written_clock=text(PLAIN), note=text(PLAIN), envelope_id=text(r'\d+'), image_sha256=text(SHA))),
    'data/published_positions.csv': dict(key=('filename', 'mpc_record'), columns=dict(filename=P, mpc_record=mpc, orbit_ra_deg=number(0, 360, D5, True), orbit_dec_deg=number(-90, 90, D5, True), orbit_motion_east_arcsec_per_min=number(-90, 90, r'-?\d+\.\d{4}', True), orbit_motion_north_arcsec_per_min=number(-90, 90, r'-?\d+\.\d{4}', True))),
    'data/horizons_places.csv': dict(key=('mpc_record',), columns=dict(part=text('orbits|before 1953|comets'), mpc_record=mpc, horizons_target=text(r"\d+ [\w '().-]+|1P/Halley|62P/Tsuchinshan 1|Kohoutek \(C/1973 E1\)"), ra_deg=number(0, 360, D5), dec_deg=number(-90, 90, D5), motion_east_arcsec_per_min=number(-90, 90, r'-?\d+\.\d{4}'), motion_north_arcsec_per_min=number(-90, 90, r'-?\d+\.\d{4}'))),
    'data/image_test/draw.csv': dict(key=('filename',), columns=dict(filename=P, group=text('chosen for its date|record of another plate|drawn, (Xinglong (60/90|40) cm|Purple Mountain)'), rank=number(0, 40, r'\d+'), wanted=number(1, 40, r'\d+'), state=text('tested|star match failed|reserve, not needed|no star service gave a full list'))),
    'data/image_test/results.csv': dict(key=('filename',), columns=dict(filename=P, exposure_min=number(1, 200), sources_without_a_star=number(1, 40000, r'\d+'), nights_tried=number(700, 800, r'\d+'), lnl=number(0, 999), second_night=number(0, 999), best_scrambled=number(0, 999), asteroids_matched=number(0, 99, r'\d+'), reported=YES,
                                                                          found_middle_jd=number(2430000, 2452000, D5), mean_jd=number(2430000, 2452000, D5), error_min=number(0, 99), asteroids=text(r"([\w '().-]+(; [\w '().-]+)*)?"))),
    'data/trail_sources.csv': dict(key=('filename', 'mpc_record', 'east_arcsec', 'north_arcsec', 'length_arcsec'), columns=dict(filename=P, mpc_record=mpc, east_arcsec=number(-400, 400, r'-?\d+\.\d\d'), north_arcsec=number(-400, 400, r'-?\d+\.\d\d'), length_arcsec=number(0, 2000, r'\d+\.\d'), width_arcsec=number(0, 2000, r'\d+\.\d'), angle_deg=number(0, 180, r'\d+'))),
    'data/photometric_release.csv': dict(key=('filename',), columns=dict(filename=P, band=text('[UBVRI]'))),
    'data/pulsating/stars.csv': dict(key=('source',), columns=dict(source=text(r'\d{15,19}'), ra_deg=number(0, 360, D5), dec_deg=number(-40, 90, D5), g_mag=number(5, 14.8), g_range_mag=number(.5, 3), period_d=number(.2, 1.3), period_error_d=number(1e-9, 1e-4, r'\d\.\d\de-\d\d'), epoch_bjd_minus_2455197_5=number(1500, 3000), r21=number(0, 9, empty=True), r31=number(0, 9, empty=True),
                                                                   phi21=number(0, 6.2832, empty=True), phi31=number(0, 6.2832, empty=True), plates_xinglong=number(0, 999, r'\d+'), plates_purple_mountain=number(0, 999, r'\d+'), in_release=YES, file_sha256=text(SHA + '|'))),
    'data/pulsating/points.csv': dict(key=('source', 'filename'), columns=dict(source=text(r'\d{15,19}'), filename=P, band=text('[UBVRI]'), mag=number(0, 25, r'\d+\.\d{3}'), sigma_mag=number(0, 9, r'\d+\.\d{3}'), published_date=text(r'\d{4}-\d\d(-\d\d\??)?|'), published_start=text(r'[\d:.()STBJUMstbju ]*'))),
    'receipts/pages.csv': dict(key=('address', 'fetched_utc'), columns=dict(address=text(r'https://[\w./?=&:%+-]+'), fetched_utc=moment, bytes=number(1, 1e9, r'\d+'), sha256=text(SHA), lines_on_this_archive=number(0, 1e6, r'\d+'))),
    'receipts/searches.csv': dict(key=('where', 'words'), columns=dict(where=text(PLAIN), words=text(PLAIN), searched_utc=moment, hits_read=number(0, 1e4, r'\d+'), earlier_reports=number(0, 1e4, r'\d+'), remark=text(PLAIN))),
}
OUT = {
    'outputs/plates_checked.csv', 'outputs/clock_of_blocks.csv', 'outputs/protocol3_by_year.csv',
    'outputs/years_from_star_motions.csv', 'outputs/asteroid_test.csv', 'outputs/pulsating_stars_curve.csv',
    'outputs/records_of_other_plates.csv', 'outputs/filters_checked.csv', 'outputs/lines_on_scans.csv',
    'outputs/best_minute_on_scans.csv', 'outputs/shutter_from_pixels.csv',
}
KIND = ('.sha256', '.csv', '.json', '.md', '.txt', '.py', '.svg', '.npz')
IMAGE = dict(ms=('f8', 1), K=('i4', 1), X=('f4', 3), v=('f4', 1), names=('U', 1), D=('f4', 2), half=('f8', 1), drift=('f4', 1), seed=('i8', 0), tel=('U', 0), exposure=('f8', 0))
STARS = dict(pos=('f8', 2), rest=('f4', 2))


def table(path):
    """rows of one table, or Bad"""
    with open(path, 'rb') as f:
        b = f.read()
    try:
        s = b.decode('ascii')
        rows = list(csv.reader(io.StringIO(s, newline=''), strict=True))
    except (UnicodeDecodeError, csv.Error) as e:
        raise Bad(f'cannot be read as a table: {str(e)[:80]}') from None
    o = io.StringIO(newline='')
    csv.writer(o, lineterminator='\n').writerows(rows)
    if o.getvalue() != s:
        raise Bad('is not written in the usual form (quotes, line ends)')
    if len(rows) < 2 or len(set(rows[0])) != len(rows[0]):
        raise Bad('is empty or has two columns of one name')
    for i, r in enumerate(rows[1:], 2):
        if len(r) != len(rows[0]):
            raise Bad(f'line {i} has {len(r)} fields instead of {len(rows[0])}')
    return rows


def strict_json(s, lists=False):
    """RFC 8259, no doubled keys, no numbers that overflow, no lone surrogates, no long dashes"""
    def no(x):
        raise Bad(f'{x} is no JSON')

    def pairs(q):
        d = dict(q)
        if len(d) != len(q):
            raise Bad('doubled key ' + repr([k for k, n in Counter(k for k, _ in q).items() if n > 1][0]))
        return d

    def real(x):
        if not math.isfinite(float(x)):
            raise Bad(f'{x} overflows')
        return float(x)

    def walk(v):
        if isinstance(v, dict):
            for k, w in v.items():
                walk(k)
                walk(w)
        elif isinstance(v, list):
            for w in v:
                walk(w)
        elif isinstance(v, str) and any(c in (0x2013, 0x2014) or 0xd800 <= c < 0xe000 for c in map(ord, v)):
            raise Bad('text with a long dash or half a character')
    try:
        v = json.loads(s, parse_constant=no, object_pairs_hook=pairs, parse_float=real)
    except json.JSONDecodeError as e:
        raise Bad(f'not JSON: {e}') from None
    walk(v)
    if not isinstance(v, dict) and not lists:
        raise Bad('is no object')
    return v


def arrays(path, want):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if sorted(names) != sorted(k + '.npy' for k in want) or z.testzip():
            raise Bad(f'holds {names[:12]}')
    with np.load(path, allow_pickle=False) as z:
        q = {k: z[k] for k in want}
    for k, (kind, dim) in want.items():
        a = q[k]
        if a.ndim != dim or not (a.dtype.kind == 'U' if kind == 'U' else a.dtype == np.dtype(kind)):
            raise Bad(f'{k} has the form {a.dtype} {a.shape}')
        if kind != 'U' and not np.isfinite(a).all():
            raise Bad(f'{k} holds a number that is not finite')
    return q


def need(ok, why):
    if not ok:
        raise Bad(why)


def image(path, name, plate, group):
    import image_test, imgclock, table as T
    q = arrays(path, IMAGE)
    n, m = len(q['K']), len(q['ms'])
    need(q['X'].shape == (5, n, 2) and len(q['v']) == len(q['names']) == n and q['D'].shape[1] == 5 and q['half'].shape == q['drift'].shape == (2,), 'the parts do not fit together')
    need(n and (q['K'] >= 0).all() and (q['K'] < m).all() and np.allclose(np.diff(q['ms']), 1, atol=1e-9), 'the nights are not in a row')
    need(700 <= m <= 800, 'the window is not two years')
    need(int(q['seed']) == image_test.seed_of(name), 'the seed is not the one of this plate')
    need(str(q['tel']) in imgclock.CONF and str(q['tel']) == name[:2] + (name[4:6]), 'wrong telescope')
    if group == 'record of another plate':
        need(float(q['exposure']) / 60 in (5, 10, 15), 'the exposure is not the one of amendment 6')
    else:
        need(abs(float(q['exposure']) / 60 - T.minutes(plate['exp_o'])) < 1e-6, 'the exposure is not the one of the archive')
        need(q['ms'][0] < T.day(plate['date_o']) < q['ms'][-1], 'the recorded date is outside the window')
    need((q['half'] > 3000).all() and (q['half'] < 20000).all() and (np.abs(q['D'][:, :2]) <= q['half']).all(), 'a source lies outside the plate')
    need((q['D'][:, 2] >= -180).all() and (q['D'][:, 2] <= 180).all() and (q['D'][:, 3] >= 0).all() and (np.abs(q['v']) < 30).all(), 'an angle, a length or a brightness is impossible')
    pairs = list(zip(q['K'].tolist(), q['names'].tolist()))
    need(len(set(pairs)) == n, 'an asteroid stands twice in one night')


def minute(path, name, plate):
    import image_test, table as T
    q = arrays(path, IMAGE)
    n = len(q['K'])
    need(q['X'].shape == (5, n, 2) and len(q['v']) == len(q['names']) == len(set(q['names'].tolist())) == n and q['D'].shape[1] == 5 and q['half'].shape == q['drift'].shape == (2,) and len(q['ms']) == 1 and not q['K'].any(), 'the parts do not fit together')
    need(int(q['seed']) == image_test.seed_of(name) and str(q['tel']) == 'ZT' + plate['tele_id'] and abs(float(q['exposure']) / 60 - T.minutes(plate['exp_o'])) < 1e-6, 'seed, telescope or exposure of another plate')
    need(abs(q['ms'][0] - T.day(plate['date_o']) - .5) < .8, 'not the recorded night')
    need((q['half'] > 2000).all() and (q['half'] < 20000).all() and (np.abs(q['D'][:, :2]) <= q['half']).all(), 'a source lies outside the plate')


def strips(path, names, lines):
    import shutter
    with zipfile.ZipFile(path) as z:
        need(len(z.namelist()) % 3 == 0 and not z.testzip(), 'damaged')
    seen = set()
    for n, L in shutter.load(path).items():
        need(n in names, f'{n} was not drawn')
        for S, t, w, rec in L:
            need((n, rec) in lines and (n, rec) not in seen, f'{n}: a line that is not in the other table, or stands twice')
            seen.add((n, rec))
            need(S.shape[0] == 71 and 40 < S.shape[1] < 2000 and np.isfinite(S).all() and S.min() >= -9999 and S.std() > 0 and .25 < w < 5 and abs(t[0] + 80) < 6 and abs(t[-1] - 110) < 6, f'{n}: a strip with an impossible form')


def stars(path):
    q = arrays(path, STARS)
    p, r = q['pos'], q['rest']
    need(p.shape[1:] == (4,) and r.shape[1:] == (10,) and 60 <= len(p) == len(r) <= 6000, 'the parts do not fit together')
    need((p[:, 2] >= 0).all() and (p[:, 2] < 360).all() and (np.abs(p[:, 3]) <= 90).all() and (r[:, 7] < 30).all(), 'a star has an impossible place or brightness')
    need(len(np.unique(p, axis=0)) > .95 * len(p), 'stars stand twice in the list')


_seen = {}


def one_table(f, path):
    with open(path, 'rb') as g:
        sha = hashlib.sha256(g.read()).hexdigest()
    cached = _seen.get(f)
    if cached is not None and cached[0] == sha:
        return cached[1]
    rows = table(path)
    L = []
    if f in TABLES:
        spec = TABLES[f]
        need(rows[0] == list(spec['columns']), 'unexpected columns')
        chk = list(spec['columns'].values())
        for i, r in enumerate(rows[1:], 2):
            for h, c, v in zip(rows[0], chk, r):
                try:
                    c(v)
                except Bad as e:
                    raise Bad(f'line {i}, {h}: {e}') from None
        if f != 'receipts/header_normalization_log.csv':
            L = [dict(zip(rows[0], r)) for r in rows[1:]]
            top = Counter(tuple(r[x] for x in spec['key']) for r in L).most_common(1)[0]
            need(top[1] == 1, f'stands twice: {top[0]}')
        else:
            key_idx = [rows[0].index(x) for x in spec['key']]
            top = Counter(tuple(r[j] for j in key_idx) for r in rows[1:]).most_common(1)[0]
            need(top[1] == 1, f'stands twice: {top[0]}')
    if cached is None and f in TABLES:
        _seen[f] = (sha, L)
    return L


def problems(root):
    bad, T = [], {}
    files = sorted(os.path.relpath(os.path.join(d, f), root).replace(os.sep, '/') for d, _, L in os.walk(root) for f in L)
    say = lambda f, e: bad.append(f'{f}: {type(e).__name__ + ": " if not isinstance(e, Bad) else ""}{str(e)[:200]}')
    for f in files:
        path = os.path.join(root, f)
        try:
            need(f.endswith(KIND), 'a file of this kind does not belong here')
            need(os.path.getsize(path) < 6e6, 'too large')
            if f.endswith('.csv'):
                need(f in TABLES or f in OUT or f.startswith('protocol/'), 'an unknown table')
                T[f] = one_table(f, path)
            elif not f.endswith('.npz'):
                with open(path, 'rb') as g:
                    s = g.read()
                need(f.startswith('protocol/') or b'\r' not in s and s.endswith(b'\n'), 'unexpected line ends')
                s = s.decode('utf8')
                need(not any(c in s for c in (chr(0x2013), chr(0x2014))), 'long dash')
                if f.endswith('.json'):
                    strict_json(s, f == 'protocol/dev_list.json')
                if f.endswith('.svg'):
                    need({x.tag.split('}')[1] for x in ET.fromstring(s).iter()} <= {'svg', 'title', 'desc', 'rect', 'line', 'text', 'circle'}, 'unexpected element in a drawing')
        except Exception as e:
            say(f, e)
    req = {
        'data/plates.csv', 'data/squeeze.csv', 'data/star_years.csv', 'data/image_test/results.csv',
        'data/image_test/draw.csv', 'data/trail_sources.csv', 'data/published_positions.csv',
        'data/horizons_places.csv', 'data/envelopes.csv', 'data/star_colours.csv',
        'data/photometric_release.csv', 'data/pulsating/stars.csv', 'data/pulsating/points.csv',
        'receipts/guide_example_100010654245248128.csv', 'receipts/inventory_reconciliation.csv',
        'receipts/sd2899_source_crosswalk.csv', 'receipts/t1930_horizons_check.csv',
        'receipts/header_normalization_log.csv',
    }
    if bad or not req <= set(T):
        return bad or ['data: a table is missing']
    return bad + together(root, files, T)


def receipts(T, P):
    """what binds the readings and receipts that cannot be fetched again here."""
    bad, minutes = [], __import__('table').minutes
    say = lambda f, r, why: bad.append(f'{f}: {r}: {why}')
    clock = lambda v: sum(float(x) / 60**i for i, x in enumerate(v.split(':'))) * 60
    for f, col in (('data/envelopes.csv', 'image_sha256'), ('data/pulsating/stars.csv', 'file_sha256'), ('data/squeeze.csv', 'star_list_sha256'), ('data/star_years.csv', 'star_list_sha256')):
        c = Counter(r[col] for r in T[f] if r[col])
        if max(c.values()) > 1 or min(len(set(k)) for k in c) < 6:
            say(f, col, 'two files with one SHA-256, or a sum that cannot be one')
    for r in T['data/envelopes.csv']:
        e = minutes(P[r['filename']]['exp_o']) if r['filename'] in P else None
        if r['written_end'] and not r['written_start']:
            say('data/envelopes.csv', r['envelope_id'], 'an end without a start')
        elif r['written_end'] and e and abs((clock(r['written_end']) - clock(r['written_start'])) % 1440 - e) > 1.2 and r['filename'] not in OTHER_RECORD:
            say('data/envelopes.csv', r['envelope_id'], 'end minus start is not the exposure of the archive')
    for r in T['data/squeeze.csv']:
        p = P[r['filename']]
        x = float(r['err']) * float(p['naxis1']) / 2 * math.hypot(float(p['cd1_1']), float(p['cd2_1'])) * 3600 * int(r['stars'])**.5 / float(r['rms_arcsec'])
        if not .05 < x < 20:
            say('data/squeeze.csv', r['filename'], 'the error does not fit the scatter and the number of stars')
            break
    for r in T['receipts/gaia_colour_columns.csv']:
        if abs(float(r['archive_phot_r_mean_mag']) - float(r['gaia_dr3_bp'])) > .04 or abs(float(r['archive_phot_b_mean_mag']) - float(r['gaia_dr3_rp'])) > .04:
            say('receipts/gaia_colour_columns.csv', r['source_id'], 'the columns are not exchanged on this star')
    W, S = T['receipts/pages.csv'], T['receipts/searches.csv']
    for r in W:
        if not '2026-12-28T10:00' < r['fetched_utc'] < '2026-12-30T00:00' or len(set(r['sha256'])) < 6 or r['bytes'] == '2' and r['sha256'] != hashlib.sha256(b'[]').hexdigest() or int(r['bytes']) < 2:
            say('receipts/pages.csv', r['address'], 'time, length or sum cannot be right')
    if len({r['sha256'] for r in W}) != len(W):
        say('receipts/pages.csv', 'sha256', 'two pages with one sum')
    want_md = {
        'https://skydex.org/applause-plate-archive-wrong-times.md',
        'https://skydex.org/early-moon-photographs-wrong-dates.md',
        'https://skydex.org/harvard-fa-plate-times-1949-1954.md',
        'https://skydex.org/harvard-plate-dates-and-times.md',
        'https://skydex.org/hdap-heidelberg-catalogue-timing-audit.md',
        'https://skydex.org/poss1-blue-plate-timestamp-audit.md',
        'https://skydex.org/poss2-plate-dates-and-times.md',
        'https://skydex.org/seven-plate-cameras-wrong-times.md',
        'https://skydex.org/tartu-juno-plate-1995-midpoint.md',
        'https://skydex.org/victoria-plate-spectra-dates-and-times.md',
    }
    want = {'https://skydex.org/hunts/misdated-historical-images', 'https://skydex.org/llms.txt', 'https://api.github.com/repos/profjsb/blinddate/git/trees/main?recursive=1', 'https://casdc.china-vo.org/archive/CAP-PhotometricCatalogs/vars/100010654245248128.fits'} | want_md
    addr_set = {r['address'] for r in W}
    if not want <= addr_set or sum(r['address'].startswith('https://skydex.org/') and r['address'].endswith('.md') for r in W) != 10:
        say('receipts/pages.csv', 'address', 'the hunt, index, blinddate tree, guide FITS or one of the ten hunt entries is missing')
    if any(int(r['lines_on_this_archive']) for r in W if 'china-vo.org' not in r['address'] and 'raa-journal' not in r['address']):
        say('receipts/pages.csv', 'lines_on_this_archive', 'a page of others names this archive and the report does not say so')
    for r in S:
        n = re.match(r'(\d+) hits in all, (\d+) name', r['remark'])
        if not '2026-12-28T10:00' < r['searched_utc'] < '2026-12-30T00:00' or r['earlier_reports'] != '0' or n and (int(r['hits_read']) > int(n[1]) or int(n[2]) > int(r['hits_read'])) or r['remark'] == 'no answer':
            say('receipts/searches.csv', r['words'][:50], 'time, failed query, number of hits or an earlier report that the texts do not name')
    # Cross-check guide example receipt against pages.csv and data/plates.csv
    pg_map = {r['address']: r for r in W}
    gfits = pg_map.get('https://casdc.china-vo.org/archive/CAP-PhotometricCatalogs/vars/100010654245248128.fits')
    G = T['receipts/guide_example_100010654245248128.csv']
    if len(G) != 8 or not gfits:
        say('receipts/guide_example_100010654245248128.csv', 'rows', 'expected 8 guide rows and matching pages.csv FITS receipt')
    else:
        for r in G:
            p = P.get(r['filename'])
            if r['fits_sha256'] != gfits['sha256'] or r['fits_bytes'] != gfits['bytes'] or not p or (r['obs_date'], r['obs_start'], r['exp_time']) != (p['date_o'], p['start_o'], p['exp_o']):
                say('receipts/guide_example_100010654245248128.csv', r['filename'], 'guide FITS digest or row metadata disagrees with pages.csv / plates.csv')
                break
    # Cross-check inventory reconciliation & SD2899 source crosswalk & T1930 Horizons receipts
    phot_set = {r['filename'] for r in T['data/photometric_release.csv']}
    sq_sha = {r['filename']: r['star_list_sha256'] for r in T['data/squeeze.csv']}
    for r in T['receipts/inventory_reconciliation.csv']:
        fn = r['filename']
        if r['disposition'] == 'included_v2' and fn not in P:
            say('receipts/inventory_reconciliation.csv', fn, 'marked included_v2 but missing from plates.csv')
        if r['disposition'] == 'phot_only_exact_stem_aliased_to_BJ87003SD2899001' and (fn in P or fn not in phot_set or 'BJ87003SD2899001' not in P or 'BJ8703SD2899001-B.fits' not in r['note'] or '15679' not in r['note'] or '15680' not in r['note']):
            say('receipts/inventory_reconciliation.csv', fn, 'SD2899 alias disposition or documented join totals disagree with plates.csv / photometric_release.csv')
    cw = T['receipts/sd2899_source_crosswalk.csv']
    if len(cw) != 1 or cw[0]['image_filename'] not in P or cw[0]['photometric_filename'] not in phot_set or cw[0]['image_out_sha256'] != sq_sha.get(cw[0]['image_filename']) or int(cw[0]['exact_id_and_pos_mag_matches']) != int(cw[0]['rows_compared']) or int(cw[0]['rows_compared']) != 12114 or (cw[0]['exact_stem_join_common'], cw[0]['exact_stem_join_in_batch'], cw[0]['exposure_alias_join_common'], cw[0]['exposure_alias_join_in_batch']) != ('15679', '10718', '15680', '10719'):
        say('receipts/sd2899_source_crosswalk.csv', 'crosswalk', 'SD2899 source crosswalk or join totals disagree with squeeze.csv, plates.csv, or photometric_release.csv')
    t19 = T['receipts/t1930_horizons_check.csv']
    if len(t19) != 4 or {r['filename'] for r in t19} != {'ZT5711T1930001', 'ZT5911T1930001'}:
        say('receipts/t1930_horizons_check.csv', 'rows', 'expected 4 T1930 Horizons rows covering ZT5711T1930001 and ZT5911T1930001')
    else:
        for r in t19:
            p = P.get(r['filename'])
            want_disp = 'target_field_mismatch' if float(r['separation_deg']) > float(r['field_corner_bound_deg']) else 'in_field_match'
            if not p or r['disposition'] != want_disp or (r['recorded_date'], r['recorded_start_o']) != (p['date_o'], p['start_o']):
                say('receipts/t1930_horizons_check.csv', r['filename'], 'T1930 Horizons receipt disagrees with plates.csv or separation bound')
                break
    return bad


def _iso_to_jd(s):
    d = dt.datetime.strptime(s, '%Y-%m-%dT%H:%M:%S')
    return d.toordinal() + 1721424.5 + (d.hour * 3600 + d.minute * 60 + d.second) / 86400.0


def check_outputs(root, T, P, pub_by_plate):
    """Stream outputs/plates_checked.csv row-by-row (low memory!) to enforce strict physical column semantics,
    round-trip consistency, non-overlap on 1956-10-31, MPC role-backing on published-position claims,
    and exact VERDICT.json partition/coverage balance."""
    import table as M, published
    bad = []
    op_path = os.path.join(root, 'outputs', 'plates_checked.csv')
    v_path = os.path.join(root, 'VERDICT.json')
    if not os.path.exists(op_path) or not os.path.exists(v_path):
        return bad
    timed_count = 0
    n_rows = 0
    seen_fn = set()
    n_oct31 = []
    cov_counts = dict(
        populated_recorded_instant_ut=0,
        populated_start_ut_all=0,
        populated_middle_ut_all=0,
        usable_start_ut=0,
        usable_middle_ut=0,
    )
    with open(op_path, encoding='ascii', newline='') as f:
        rdr = csv.reader(f, strict=True)
        hdr = next(rdr)
        idx = {k: j for j, k in enumerate(hdr)}
        req_cols = (
            'filename', 'telescope', 'recorded_date', 'status', 'clock_of_START_O',
            'START_O_is', 'START_O_is_basis', 'recorded_instant_ut', 'start_ut', 'middle_ut',
            'start_ut_minus_START_O_min', 'rival_hypotheses_ut', 'date_moved_days',
            'duration_status', 'identity_status', 'usable_start_ut', 'usable_middle_ut',
        )
        if not set(req_cols) <= set(idx):
            return ['outputs/plates_checked.csv: missing required physical/evidence columns']
        i_fn, i_tel, i_rdate, i_stat = idx['filename'], idx['telescope'], idx['recorded_date'], idx['status']
        i_clk, i_is, i_isb = idx['clock_of_START_O'], idx['START_O_is'], idx['START_O_is_basis']
        i_rec, i_st, i_mid, i_sh = idx['recorded_instant_ut'], idx['start_ut'], idx['middle_ut'], idx['start_ut_minus_START_O_min']
        i_riv, i_dmov, i_dur, i_id = idx['rival_hypotheses_ut'], idx['date_moved_days'], idx['duration_status'], idx['identity_status']
        i_ust, i_umid = idx['usable_start_ut'], idx['usable_middle_ut']
        for i, row in enumerate(rdr, 2):
            n_rows += 1
            fn = row[i_fn]
            if fn not in P or fn in seen_fn:
                return [f'outputs/plates_checked.csv: line {i} ({fn}): unknown or duplicate filename']
            seen_fn.add(fn)
            p = P[fn]
            site = fn[:2]
            j0, (_, h0) = M.day(p['date_o']), M.clock(p['start_o'])
            has_pos = float(p['crval1']) >= 0 and not (float(p['crval1']) == 0 and float(p['crval2']) == 0)
            if j0 is not None and h0 is not None and has_pos:
                timed_count += 1
            rec_u, st_u, mid_u, sh_u = row[i_rec], row[i_st], row[i_mid], row[i_sh]
            ust_u, umid_u = row[i_ust], row[i_umid]
            clk_u, is_u, isb_u = row[i_clk], row[i_is], row[i_isb]
            dur_u, id_u, stat_u, riv_u = row[i_dur], row[i_id], row[i_stat], row[i_riv]
            if rec_u:
                cov_counts['populated_recorded_instant_ut'] += 1
            if st_u:
                cov_counts['populated_start_ut_all'] += 1
            if mid_u:
                cov_counts['populated_middle_ut_all'] += 1
            if ust_u == 'yes':
                cov_counts['usable_start_ut'] += 1
            if umid_u == 'yes':
                cov_counts['usable_middle_ut'] += 1
            # Invariant 1: open-event rows NEVER get asserted start_ut or middle_ut
            if is_u == 'open':
                if st_u or mid_u or sh_u or ust_u != 'no' or umid_u != 'no':
                    bad.append(f"outputs/plates_checked.csv: line {i} ({fn}): START_O_is=open must leave start_ut/middle_ut blank and usable flags 'no'")
                    break
                if clk_u and (not rec_u or not riv_u):
                    bad.append(f"outputs/plates_checked.csv: line {i} ({fn}): decided open-event row must carry recorded_instant_ut and rival_hypotheses_ut")
                    break
            # Invariant 2: unknown-duration UT/other midpoints NEVER get marked right or given start_ut
            if is_u == 'middle' and dur_u != 'parsed':
                if st_u or sh_u or stat_u == 'right' or ust_u != 'no':
                    bad.append(f"outputs/plates_checked.csv: line {i} ({fn}): unknown-duration midpoint must leave start_ut blank and never be status=right")
                    break
                if clk_u and mid_u != rec_u:
                    bad.append(f"outputs/plates_checked.csv: line {i} ({fn}): unknown-duration midpoint must keep middle_ut == recorded_instant_ut")
                    break
            # Invariant 3: exact physical round-trip on EVERY normal decided row
            if clk_u and id_u == 'normal':
                if not rec_u:
                    bad.append(f"outputs/plates_checked.csv: line {i} ({fn}): decided normal row missing recorded_instant_ut")
                    break
                t_rec = _iso_to_jd(rec_u)
                d_days = int(row[i_dmov] or '0')
                t_base = M.to_ut(clk_u, j0, h0, site) + d_days
                if 'read as UT although 12 hours too large' in stat_u:
                    t_base += 4.0 / 24.0
                if 'hour taken off by mistake' in stat_u:
                    diff_m = (t_rec - t_base) * 1440.0
                    if not (45.0 <= diff_m <= 50.0):
                        bad.append(f"outputs/plates_checked.csv: line {i} ({fn}): 2 June 1986 round-trip shift {diff_m:.2f} min out of range")
                        break
                elif abs(t_rec - t_base) * 86400.0 > 2.0:
                    bad.append(f"outputs/plates_checked.csv: line {i} ({fn}): recorded_instant_ut fails round-trip to clock/date ({abs(t_rec - t_base) * 86400.0:.1f}s)")
                    break
                exp_m = M.minutes(p['exp_o'])
                if is_u == 'start':
                    if st_u != rec_u:
                        bad.append(f"outputs/plates_checked.csv: line {i} ({fn}): start row start_ut != recorded_instant_ut")
                        break
                    if exp_m is not None:
                        if not mid_u or abs((_iso_to_jd(mid_u) - t_rec) * 1440.0 - exp_m / 2.0) > 0.05:
                            bad.append(f"outputs/plates_checked.csv: line {i} ({fn}): start row middle_ut fails round-trip to +exp/2")
                            break
                    elif mid_u:
                        bad.append(f"outputs/plates_checked.csv: line {i} ({fn}): unknown-duration start row must leave middle_ut blank")
                        break
                elif is_u == 'middle' and exp_m is not None:
                    if mid_u != rec_u:
                        bad.append(f"outputs/plates_checked.csv: line {i} ({fn}): midpoint row middle_ut != recorded_instant_ut")
                        break
                    if not st_u or abs((t_rec - _iso_to_jd(st_u)) * 1440.0 - exp_m / 2.0) > 0.05:
                        bad.append(f"outputs/plates_checked.csv: line {i} ({fn}): midpoint row start_ut fails round-trip to -exp/2")
                        break
                if st_u:
                    exp_shift = (_iso_to_jd(st_u) - (j0 + h0 / 24.0)) * 1440.0
                    if not sh_u or abs(float(sh_u) - exp_shift) > 0.15:
                        bad.append(f"outputs/plates_checked.csv: line {i} ({fn}): start_ut_minus_START_O_min fails round-trip ({sh_u} vs {exp_shift:.2f})")
                        break
            if fn == 'ZT5711T1930001' and id_u != 'target_field_mismatch':
                bad.append(f"outputs/plates_checked.csv: line {i} ({fn}): must carry identity_status=target_field_mismatch per receipts/t1930_horizons_check.csv")
                break
            if site == 'ZT' and row[i_tel] == '10' and row[i_rdate] == '1956-10-31' and st_u and mid_u:
                s_jd, m_jd = _iso_to_jd(st_u), _iso_to_jd(mid_u)
                n_oct31.append((s_jd, 2 * m_jd - s_jd, fn))
            if isb_u.startswith('published position') or 'both ends' in isb_u:
                assoc = pub_by_plate.get(fn, [])
                exp_m = M.minutes(p['exp_o'])
                if not assoc or exp_m is None or clk_u not in ('UT', 'BT'):
                    bad.append(f"outputs/plates_checked.csv: line {i} ({fn}): published-position claim without MPC association or valid clock")
                    break
                h_off = 480.0 if clk_u == 'BT' else 0.0
                dts = [(published.parse(a_row['mpc_record'])[0] - (j0 + h0 / 24.0)) * 1440.0 + h_off for a_row in assoc]
                if 'both ends' in isb_u:
                    role_ok = is_u == 'middle' and any(abs(d - exp_m / 2.0) < 0.6 for d in dts) and any(abs(d + exp_m / 2.0) < 0.6 for d in dts)
                elif is_u == 'middle':
                    role_ok = any(abs(d) < 0.6 for d in dts)
                elif is_u == 'start':
                    role_ok = any(abs(d - exp_m / 2.0) < 0.6 for d in dts)
                else:
                    role_ok = False
                if not role_ok:
                    bad.append(f"outputs/plates_checked.csv: line {i} ({fn}): no MPC association meets the exact claimed ({clk_u}, {is_u}, {isb_u}) role")
                    break
    if not bad and n_rows != len(P):
        bad.append(f'outputs/plates_checked.csv: row count ({n_rows}) disagrees with data/plates.csv ({len(P)})')
    if bad:
        return bad
    # Invariant 4: zero single-camera overlap on resolved 1956-10-31 telescope-10 plates
    n_oct31.sort()
    for (s1, e1, f1), (s2, e2, f2) in zip(n_oct31, n_oct31[1:]):
        if (e1 - s2) * 1440.0 > 1.0:
            bad.append(f"outputs/plates_checked.csv: physical single-camera overlap on 1956-10-31 between {f1} and {f2} ({(e1 - s2) * 1440.0:.1f} min)")
            break
    # Invariant 6: VERDICT.json exact partition balance and coverage parity
    with open(v_path, encoding='utf8') as vf:
        V = strict_json(vf.read())
    nb = V.get('not_in_the_batch', {})
    part_sum = V.get('batch_count', -1) + sum(nb.values())
    if V.get('archive', {}).get('records') != n_rows or V.get('archive', {}).get('with_date_and_time') != timed_count:
        bad.append(f"VERDICT.json: archive census ({V.get('archive')}) disagrees with outputs/plates_checked.csv ({n_rows} / {timed_count})")
    elif part_sum != timed_count or V.get('partition_sum_check') != timed_count:
        bad.append(f"VERDICT.json: unbalanced partition ({part_sum} != {timed_count})")
    cov = V.get('coverage', {})
    for k, val in cov_counts.items():
        if cov.get(k) != val:
            bad.append(f"VERDICT.json: coverage.{k} ({cov.get(k)}) disagrees with outputs/plates_checked.csv ({val})")
            break
    return bad


def together(root, files, T):
    """do the tables fit each other?"""
    import table as M, published
    bad = []
    P = {r['filename']: r for r in T['data/plates.csv']}

    def test(f, ok, why):
        if not ok:
            bad.append(f'{f}: {why}')
    for f in ('squeeze', 'star_years', 'star_colours', 'published_positions', 'trail_sources', 'image_test/draw', 'image_test/results'):
        out = [r['filename'] for r in T[f'data/{f}.csv'] if r['filename'] not in P]
        test(f'data/{f}.csv', not out, f'plates that are not in the archive table: {out[:3]}')
    for f in ('plates', 'squeeze', 'star_years'):
        n = [r['filename'] for r in T[f'data/{f}.csv']]
        test(f'data/{f}.csv', n == sorted(n), 'not in order')
    if bad:
        return bad
    sha = {r['filename']: r['star_list_sha256'] for r in T['data/star_years.csv']}
    q = [r['filename'] for r in T['data/squeeze.csv'] if r['star_list_sha256'] and sha.get(r['filename'], r['star_list_sha256']) != r['star_list_sha256']]
    test('data/squeeze.csv', not q, f'another star list than in star_years.csv: {q[:3]}')
    for r in T['data/squeeze.csv']:
        p = P[r['filename']]
        d = math.hypot(((float(r['ra0']) - float(p['crval1']) + 180) % 360 - 180) * math.cos(math.radians(float(r['de0']))), float(r['de0']) - float(p['crval2']))
        half = float(p['naxis1']) / 2 * math.hypot(float(p['cd1_1']), float(p['cd2_1']))
        if d > max(6., 2 * half):
            bad.append(f"data/squeeze.csv: {r['filename']} lies {d:.1f} degrees from the place in the archive")
            break
    for r in T['data/envelopes.csv']:
        p = P.get(r['filename'])
        if p and (r['archive_date'], r['archive_START_O'], r['plate']) != (p['date_o'], p['start_o'], p['cd_pla']):
            bad.append(f"data/envelopes.csv: {r['filename']} has another date, time or number than plates.csv")
            break
        if not p and (r['archive_date'] or r['archive_START_O']):
            bad.append(f"data/envelopes.csv: {r['filename']} is not in plates.csv but has a time")
            break
    # Check ALL 15,811 MPC associations (no dict overwrite on shared MPC lines!)
    pos = defaultdict(list)
    pub_by_plate = defaultdict(list)
    for r in T['data/published_positions.csv']:
        p = P[r['filename']]
        j, a, d, s = published.parse(r['mpc_record'])
        half = float(p['naxis1']) / 2 * math.hypot(float(p['cd1_1']), float(p['cd2_1'])) + .01
        q = (j - M.day(p['date_o']) - M.clock(p['start_o'])[1] / 24) * 1440
        orbit = [r[c] != '' for c in list(r)[2:]]
        why = 'the asteroid lies outside the plate' if abs((a - float(p['crval1']) + 180) % 360 - 180) * math.cos(math.radians(d)) > half or abs(d - float(p['crval2'])) > half else 'the time is outside the window' if not (-60.01 < q < 120.01 or -540.01 < q < -359.99) else \
            'another observatory' if {'330': 'ZT', '327': 'BJ', '324': 'BJ', '334': 'QD'}[s] != r['filename'][:2] else 'half a place from the orbit' if len(set(orbit)) > 1 else ''
        if why:
            bad.append(f"data/published_positions.csv: {r['filename']} {r['mpc_record'][:32]}: {why}")
            break
        pos[r['mpc_record']].append(r)
        pub_by_plate[r['filename']].append(r)
    for r in T['data/horizons_places.csv']:
        o_list, m = pos.get(r['mpc_record'], []), r['mpc_record'][:5]
        num = r['part'] != 'comets' and m and (int(m) if m.isdigit() else (ord(m[0]) - (55 if m[0].isupper() else 61)) * 10000 + int(m[1:]))
        if r['part'] == 'comets':
            ok = bool(o_list) and all(o['filename'][:2] in ('QD', 'BJ') for o in o_list) and r['horizons_target'].startswith({'0001P': '1P/', '0062P': '62P/', '    C': 'Kohoutek', 'CJ73E': 'Kohoutek'}.get(m if m.strip() else r['mpc_record'][:5], '?'))
        else:
            ok = bool(o_list) and all((r['part'] == 'orbits') == (o['orbit_ra_deg'] != '') for o in o_list) and r['horizons_target'].split(' ')[0] == str(num)
        if not ok:
            bad.append(f"data/horizons_places.csv: {r['mpc_record'][:32]} is not consistent with all matching rows in published_positions.csv")
            break
    bad += receipts(T, P)
    bad += check_outputs(root, T, P, pub_by_plate)
    star, seen = {r['source']: r for r in T['data/pulsating/stars.csv']}, Counter()
    for r in T['data/pulsating/points.csv']:
        s, p = star.get(r['source']), P.get(r['filename'])
        half = p and float(p['naxis1']) / 2 * math.hypot(float(p['cd1_1']), float(p['cd2_1']))
        if not s or not p or s['in_release'] != 'yes' or abs(float(s['dec_deg']) - float(p['crval2'])) > 1.5 * half + .1:
            bad.append(f"data/pulsating/points.csv: {r['source']} {r['filename']}: no such star, no such plate, or the star is not on it")
            break
        seen[r['source']] += 1
    test('data/pulsating/stars.csv', all((r['file_sha256'] != '') == (r['in_release'] == 'yes') for r in star.values()) and all(seen[k] for k in star if star[k]['in_release'] == 'yes'), 'a star of the release without a file or without points')
    img, lst = ({f.split('/')[-1][:-4] for f in files if f.startswith(d) and f.endswith('.npz')} for d in ('data/image_test/', 'data/star_lists/'))
    draw = {r['filename']: r for r in T['data/image_test/draw.csv']}
    test('data/image_test', img == {r['filename'] for r in T['data/image_test/results.csv']} == {n for n in draw if draw[n]['state'] == 'tested'}, 'draw.csv, results.csv and the packed plates do not name the same plates')
    test('data/star_lists', len(lst) >= 40 and lst <= {r['filename'] for r in T['data/squeeze.csv']}, 'a star list without a squeeze, or too few')
    with open(os.path.join(root, 'protocol', 'draw_9.json'), encoding='utf8') as g:
        nine = json.load(g)
    with open(os.path.join(root, 'protocol', 'draw_10.json'), encoding='utf8') as g:
        ten = json.load(g)
    where = {k: g for g, v in nine.items() for k in v}
    try:
        strips(os.path.join(root, 'data/strips.npz'), {k for v in (*nine.values(), *ten.values()) for k in v} | img, {(r['filename'], r['mpc_record']) for r in T['data/published_positions.csv'] if r['orbit_ra_deg']})
    except Exception as e:
        bad.append(f'data/strips.npz: {type(e).__name__ + ": " if not isinstance(e, Bad) else ""}{str(e)[:200]}')
    best = {f.split('/')[-1][:-4] for f in files if f.startswith('data/minute_test/')}
    line = {r['filename'] for r in T['data/trail_sources.csv']}
    test('data/minute_test', best and all('before' in where.get(k, '') or 'after' in where.get(k, '') for k in best), 'a scan that was not drawn')
    test('data/trail_sources.csv', all(where.get(k) in ('short', 'long') or k in img for k in line), 'a scan that was not drawn')
    test('data/trail_sources.csv', {(r['filename'], r['mpc_record']) for r in T['data/trail_sources.csv']} <= {(r['filename'], r['mpc_record']) for r in T['data/published_positions.csv']}, 'a position that is not in the other table')
    test('files', all(f.startswith(('data/image_test/', 'data/star_lists/', 'data/minute_test/', 'data/strips.npz')) for f in files if f.endswith('.npz')), 'arrays in the wrong place')
    for g in ('chosen for its date', 'record of another plate'):
        L = [int(r['rank']) for r in draw.values() if r['group'] == g]
        test('data/image_test/draw.csv', L == list(range(len(L))), f'{g}: ranks are not in a row')
    for g in {r['group'] for r in draw.values()} - {'chosen for its date', 'record of another plate'}:
        L = sorted((r for r in draw.values() if r['group'] == g), key=lambda r: int(r['rank']))
        h = [hashlib.sha256(r['filename'].encode()).hexdigest() for r in L]
        test('data/image_test/draw.csv', h == sorted(h) and [int(r['rank']) for r in L] == list(range(len(L))) and len({r['wanted'] for r in L}) == 1, f'{g}: not in the order of the draw')
        test('data/image_test/draw.csv', all((r['state'] == 'reserve, not needed') == (int(r['rank']) >= int(r['wanted'])) for r in L), f'{g}: a reserve plate was used or a wanted one called reserve')
    for f, one in [(f'data/image_test/{n}.npz', lambda p, n: image(p, n, P[n], draw[n]['group'])) for n in sorted(img)] + [(f'data/minute_test/{n}.npz', lambda p, n: minute(p, n, P[n])) for n in sorted(best)] + [(f'data/star_lists/{n}.npz', lambda p, n: stars(p)) for n in sorted(lst)]:
        try:
            one(os.path.join(root, f), f.split('/')[-1][:-4])
        except Exception as e:
            bad.append(f'{f}: {type(e).__name__ + ": " if not isinstance(e, Bad) else ""}{str(e)[:200]}')
    return bad
