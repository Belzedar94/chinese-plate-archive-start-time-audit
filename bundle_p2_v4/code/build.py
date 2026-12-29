"""Builds outputs/ from data/: one line per plate (15,696 full public census), orthogonal evidence columns,
strict physical time semantics (start_ut / middle_ut / recorded_instant_ut), exact partition accounting,
Protocol 3 yearly table, pre-1968 Beijing site sensitivity, and all numbers used in the report."""
import csv, json, os, re, sys
from collections import Counter, defaultdict
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import table as T, published, image_test, predictions, pulsating, refraction as F, filters, wrong_record, trails, minutes, shutter
NAMES = {'BJ': 'Beijing (Xinglong / pre-1968)', 'ZT': 'Purple Mountain', 'SH': 'Shanghai (Sheshan)', 'YN': 'Yunnan', 'QD': 'Qingdao'}
COLS = [
    'filename', 'plate', 'observatory', 'site_note', 'telescope', 'object',
    'recorded_date', 'recorded_START_O', 'recorded_EXP_O', 'recorded_filter', 'recorded_emulsion',
    'status', 'clock_of_START_O', 'clock_basis', 'START_O_is', 'START_O_is_basis',
    'recorded_instant_ut', 'start_ut', 'middle_ut', 'start_ut_minus_START_O_min', 'rival_hypotheses_ut',
    'date_moved_days', 'date_basis',
    'clock_evidence', 'event_evidence', 'date_evidence', 'duration_status', 'identity_status',
    'usable_start_ut', 'usable_middle_ut', 'confidence',
    'chi2_UT', 'chi2_BT', 'chi2_BT12', 'chi2_BT0', 'chi2_LST', 'star_time_h', 'star_time_ranges_h', 'stars',
]


def obs_label(p):
    """Accurate per-plate observatory label distinguishing pre-1968 Beijing collection / Shaho 324 from post-1968 Xinglong."""
    if p['site'] == 'BJ':
        if p['name'] in ('BJ6504DA033001', 'BJ6504DA035001', 'BJ6504DA039001'):
            return 'Beijing (station 324, Shaho)'
        if p['date'] < '1968-01-01':
            return 'Beijing (pre-1968 site uncertain)'
        return 'Xinglong'
    return NAMES[p['site']]


def write(path, cols, rows):
    with open(path, 'w', newline='', encoding='utf8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(cols)
        w.writerows(rows)


def alone(p):
    """does the plate itself accept the family of its clock and rule out every other one (refraction, or Sun up, or field below the horizon)?"""
    if p.get('ok'):
        f, w = T.family(p['d']), T.FAMILY.get(p['clock'], 'LST')
        return f.get(w, 9e9) < T.NEED and all(f[g] >= T.GONE or not any(p['can'][c] for c in p['can'] if T.FAMILY[c] == g) for g in f if g != w)
    return False


def with_proof(cache={}):
    """plates whose own envelope names an hour, or whose own scan gave the time in the asteroid test"""
    if not cache:
        cache.update({r['filename']: 1 for r in T.read('envelopes.csv') if r['written_start']})
        cache.update({r['filename']: 1 for r in image_test.results() if r['reported'] == 'yes'})
    return cache


def with_curve(cache={}):
    """plates on which the pixels along the paths of the asteroids decide between start and middle (test 8, at least 4 in ln L)"""
    if not cache:
        cache.update({r['filename']: 'middle' if r['ln_l_middle_minus_start'] > 0 else 'start' for r in shutter.results(T.plates()) if r['asteroids'] >= 3 and abs(r['ln_l_middle_minus_start']) >= 4})
    return cache


LEVELS = ('named by the archive', 'shown on the plate', 'by its series, plate agrees', 'by its series', 'only likely', 'clock as above, date open')


def confidence(p):
    """Summary tier derived strictly from clock/event/date evidence (never asserts start_ut on open-event or unknown-duration midpoints)."""
    if p['clock'] is None:
        return ''
    if p['basis'] == 'plate, against its block' or p['date_basis'] == 'order of the plate numbers' or 'disagrees' in p['basis']:
        return 'only likely'
    if p['date_basis'].startswith('open'):
        return 'clock as above, date open'
    if p['label']:
        return 'named by the archive'
    pub, mid = bool(p['published_clock']), p['meaning'] != 'start'
    if p['known']:
        return 'shown on the plate' if p['name'] in with_proof() and p['clock'] != 'LST-8' else 'by its series'
    if pub or p.get('found_on_scan') or p['name'] in with_curve() and with_curve()[p['name']] == p['meaning'] or alone(p) and not mid:
        return 'shown on the plate'
    if p['second']:
        return 'by its series, plate agrees'
    return 'by its series' + (', plate agrees' if 'plate' in p['basis'].replace('not a plate', '') and p.get('ok') and T.family(p['d']).get(T.FAMILY.get(p['clock'], 'LST'), 9e9) < T.NEED else '')


def clock_evidence(p):
    if p.get('wrong'):
        return 'record_replaced' if p.get('right') else 'open'
    if p['clock'] is None:
        return 'open'
    if p['basis'] == 'plate, against its block' or 'disagrees' in p['basis']:
        return 'likely_only'
    if p['label']:
        return 'named_by_archive'
    if p['known']:
        return 'shown_on_plate' if (p['name'] in with_proof() and p['clock'] != 'LST-8') else 'series_only'
    if bool(p['published_clock']) or p.get('found_on_scan') or alone(p):
        return 'shown_on_plate'
    if 'plate' in p['basis'].replace('not a plate', '') and p.get('ok') and T.family(p['d']).get(T.FAMILY.get(p['clock'], 'LST'), 9e9) < T.NEED:
        return 'series_plate_agrees'
    return 'series_only'


def event_evidence(p):
    if p.get('wrong'):
        return 'record_replaced' if p.get('right') else 'open'
    if p['clock'] is None:
        return 'not_applicable'
    if p['meaning'] == 'open':
        return 'open'
    if 'both ends' in p.get('meaning_basis', ''):
        return 'both_ends_published'
    if p.get('published_clock'):
        return 'published_position'
    if p['name'] in with_curve() and with_curve()[p['name']] == p['meaning']:
        return 'pixel_shutter'
    if p.get('second'):
        return 'second_exposure_series'
    return 'series'


def date_evidence(p):
    if p.get('wrong'):
        return 'record_replaced' if p.get('right') else 'open_record_wrong'
    if p['clock'] is None:
        return 'open_envelope_conflict' if p['date_basis'].startswith('open') else 'not_applicable'
    db = p['date_basis']
    if db.startswith('open, the star motions'):
        return 'open_star_motions'
    if db.startswith('open, twin plate'):
        return 'open_twin_conflict'
    if db == 'order of the plate numbers':
        return 'plate_order_likely'
    if 'twin plate' in db:
        return 'twin_plate_confirmed'
    if db == 'night read on the envelope':
        return 'envelope_confirmed'
    if db == 'asteroids on the scan':
        return 'asteroid_confirmed'
    if db == 'summer time crossed midnight':
        return 'summer_time_crossed_midnight'
    if 'not checked' in db:
        return 'after_midnight_unchecked'
    return 'unchecked_recorded'


def duration_status(p):
    if p.get('wrong'):
        return 'replaced_from_envelope_or_donor' if p.get('right') else 'record_wrong'
    return 'parsed' if p['exp'] is not None else 'missing_or_unparsed'


def t1930_mismatches(cache={}):
    if not cache:
        for r in T.read('t1930_horizons_check.csv', 'receipts'):
            if r['disposition'] == 'target_field_mismatch':
                cache[r['filename']] = 1
    return cache


def identity_status(p):
    w = p.get('wrong', '')
    if not w:
        return 'target_field_mismatch' if p['name'] in t1930_mismatches() else 'normal'
    return 'copied_record' if 'copied' in w else 'exchanged_record'


def usable_start_ut(p):
    if p['start_ut'] is None:
        return 'no'
    if p.get('wrong'):
        return 'yes' if p.get('right') else 'no'
    return 'yes' if confidence(p) in LEVELS[:4] and p['meaning'] != 'open' else 'no'


def usable_middle_ut(p):
    if p['mid_ut'] is None:
        return 'no'
    if p.get('wrong'):
        return 'yes' if p.get('right') else 'no'
    return 'yes' if confidence(p) in LEVELS[:4] and p['meaning'] != 'open' else 'no'


def partition_category(p):
    """Exact disjoint partition of all timed-and-positioned plates (with_date_and_time)."""
    if p.get('wrong'):
        return 'record_of_another_plate'
    if p['clock'] is None:
        return 'no_clock_decided'
    if p['meaning'] == 'open':
        return 'event_open_start_or_middle_undecided'
    conf = confidence(p)
    if conf == 'named by the archive':
        return 'clock_named_by_the_archive'
    if conf == 'only likely':
        return 'only_likely'
    if conf == 'clock as above, date open':
        return 'clock_known_but_date_open'
    if p['clock'] == 'UT':
        if p['meaning'] == 'start':
            return 'right_as_recorded'
        if p['exp'] is None:
            return 'ut_midpoint_duration_unknown'
        if abs(p['moved']) <= .5:
            return 'ut_midpoint_half_minute_tie'
        return 'batch_middle_stored_as_start'
    if p['moved'] is None:
        return 'batch_clock_not_ut_duration_unknown'
    if abs(p['moved']) > .5:
        return 'batch_clock_not_ut'
    return 'clock_not_ut_half_minute_tie'


def pre_1968_beijing_sensitivity(P):
    """Historical site sensitivity for pre-1968 BJ plates (Xinglong site selection 1965, operational 1968):
    compares Xinglong (117.577 E, 40.396 N, a=0.91) against Shaho (MPC 324: 116.3277 E, 40.1009917 N) at a=0.91 and a=1.00."""
    pre = [p for p in P if p['site'] == 'BJ' and p['date'] < '1968-01-01']
    timed_pre = [p for p in pre if p['j'] is not None and p['h'] is not None and p['ra'] is not None]
    usable_pre = [p for p in timed_pre if p.get('ok')]

    def eval_site(p, lon, lat, a_fac):
        f = p['fit']
        def chi_at(lst_arr):
            H, d, la = np.radians(np.asarray(lst_arr, 'f8') - f['ra0']), np.radians(f['de0']), np.radians(lat)
            cz = np.sin(la) * np.sin(d) + np.cos(la) * np.cos(d) * np.cos(H)
            te, tn = np.cos(la) * np.sin(H) / cz, (np.sin(la) * np.cos(d) - np.cos(la) * np.sin(d) * np.cos(H)) / cz
            t2 = te * te + tn * tn
            g = 2.80e-4 * a_fac * (1 - 3 * F.BB * (1 + t2) + F.BB)
            e1, e2, al = -g * (te * te - tn * tn) / 2, -g * te * tn, np.degrees(np.arcsin(cz))
            v0 = F.SYS**2 + (F.ESC * f['err'])**2
            s2 = v0 + F.REL**2 * (e1 * e1 + e2 * e2)
            return np.where(al > 8, ((f['e1'] - e1)**2 + (f['e2'] - e2)**2) / s2 + np.log(s2 / v0), 1e4)
        best = float(chi_at(F.GRID).min())
        out = {}
        for c in ('UT', 'BT'):
            t = T.to_ut(c, p['j'], p['h'], 'BJ') + p['add']
            out[c] = float(chi_at(np.array([(F.gmst(t) + lon) % 360]))[0]) - best
        return out

    scenarios = (
        ('xinglong_p091', 117.577, 40.396, 0.91),
        ('shaho324_p091', 116.3277, 40.1009917, 0.91),
        ('shaho324_p100', 116.3277, 40.1009917, 1.00),
    )
    by_sc = {}
    examples = {}
    for sname, lon, lat, af in scenarios:
        bt_only = ut_only = bt_acc = bt_rej = 0
        for p in usable_pre:
            d = eval_site(p, lon, lat, af)
            bt_acc += int(d['BT'] < T.NEED)
            bt_rej += int(d['BT'] >= T.GONE)
            if (d['BT'] < T.NEED) != (d['UT'] < T.NEED):
                bt_only += int(d['BT'] < T.NEED)
                ut_only += int(d['UT'] < T.NEED)
            if p['name'] in ('BJ6504DA030001', 'BJ6504DA031001', 'BJ6504DA033001', 'BJ6504DA035001', 'BJ6504DA039001'):
                examples.setdefault(p['plate'], {})[sname] = dict(chi2_BT=round(d['BT'], 1), chi2_UT=round(d['UT'], 1))
        by_sc[sname] = dict(bt_accepted=bt_acc, bt_rejected=bt_rej, only_BT=bt_only, only_UT=ut_only)
    return dict(
        pre_1968_entries=len(pre),
        pre_1968_timed=len(timed_pre),
        pre_1968_refraction_usable=len(usable_pre),
        scenarios=by_sc,
        key_plates=examples,
    )


NON_AST_NON_ZT_RE = re.compile(r'Degree|Coma|Virgo|Her|Leo|Z Cam|PN\(|FG\+PU|LHS\(|^7662\(\d+\)$')


def classify_numbered_object_tokens(P):
    """Single unified parser classifying every raw parenthesized integer (filename, number) in data/plates.csv
    into three mutually disjoint sets:
      - confirmed_minor_planet_target: all ZT minor-planet targets (preserving Eros(433), (201)(111)(167),
        (1020)Arcadia?(1097)Vicia, (1397)(269)(1425)(885)(1148), Po472(...), trace SN1882(1358), etc.)
        plus explicit QD minor-planet plates ((1881)shao, (545)asteroid, (3403)(3412)).
      - non_asteroid_field_annotation: explicit non-ZT field/cluster/variable/PN annotations
        (Coma Galaxies ClusTir(1), 17-Coma(4), 19-Virgo(3), 20-Her(1), Leo(2), Z Cam(22), PN(N), Degree1 (N), FG+PU(26), LHS(1), 7662(35)).
      - ambiguous_parenthesized_token: tokens whose minor-planet vs field/sequence meaning cannot be
        resolved syntactically alone (ZT 'Purple(1)', ZT 'track SN16503(001)', and bare non-ZT '(N)' strings)."""
    raw_pat = re.compile(r'\((\d+)\)')
    raw_all = set()
    by_cat = {
        'confirmed_minor_planet_target': set(),
        'non_asteroid_field_annotation': set(),
        'ambiguous_parenthesized_token': set(),
    }
    for p in P:
        fn, obj = p['name'], p['object']
        site = fn[:2]
        for m in raw_pat.finditer(obj):
            key = (fn, int(m[1]))
            raw_all.add(key)
            if site == 'ZT':
                cat = 'ambiguous_parenthesized_token' if obj in ('Purple(1)', 'track SN16503(001)') else 'confirmed_minor_planet_target'
            elif NON_AST_NON_ZT_RE.search(obj):
                cat = 'non_asteroid_field_annotation'
            elif 'asteroid' in obj.lower() or obj in ('(1881)shao', '(3403)(3412)'):
                cat = 'confirmed_minor_planet_target'
            else:
                cat = 'ambiguous_parenthesized_token'
            by_cat[cat].add(key)
    return raw_all, by_cat


def numbered_object_check(P):
    """Protocol 3 numbered-OBJECT census derived from ONE unified (filename, number) key set.
    Separates the frozen MPC-linked O-C residual subset from independent field tests, reports BOTH raw parenthesized
    tokens and the exact 3-way disjoint classification (with 0 linked minor-planet pairs lost), shows untested pairs on
    both partially linked and wholly unlinked plates, and preserves the directly verified T1930 Horizons exception."""
    alph = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
    link_min_oc = {}
    assoc_by_key = defaultdict(int)
    for r in published.load():
        if r['orbit_ra_deg']:
            code = r['mpc_record'][:5].strip()
            if re.fullmatch(r'[A-Za-z0-9][0-9]{4}', code):
                num = alph.index(code[0]) * 10000 + int(code[1:])
                key = (r['filename'], num)
                oc_deg = r['miss'] / 3600.0
                assoc_by_key[key] += 1
                if key not in link_min_oc or oc_deg < link_min_oc[key]:
                    link_min_oc[key] = oc_deg
    links = set(link_min_oc)
    raw_all, by_cat = classify_numbered_object_tokens(P)

    def summarize(ks):
        hit = ks & links
        unhit = ks - hit
        pl_all = {f for f, _ in ks}
        pl_hit = {f for f, _ in hit}
        pl_part = pl_hit & {f for f, _ in unhit}
        pl_full = pl_hit - pl_part
        pl_unlk = pl_all - pl_hit
        unlk_on_part = sum(1 for f, _ in unhit if f in pl_part)
        unlk_on_unlk = sum(1 for f, _ in unhit if f in pl_unlk)
        max_oc = max((link_min_oc[k] for k in hit), default=None)
        max_key = max(sorted(hit), key=lambda k: link_min_oc[k]) if hit else None
        return dict(
            plates=len(pl_all),
            pairs=len(ks),
            mpc_linked_plates=len(pl_hit),
            mpc_linked_pairs=len(hit),
            mpc_linked_associations=sum(assoc_by_key[k] for k in hit),
            fully_linked_plates=len(pl_full),
            partial_plates=len(pl_part),
            wholly_unlinked_plates=len(pl_unlk),
            unlinked_pairs_total=len(unhit),
            unlinked_pairs_on_partial_plates=unlk_on_part,
            unlinked_pairs_on_wholly_unlinked_plates=unlk_on_unlk,
            max_oc_deg=round(max_oc, 6) if max_oc is not None else None,
            max_oc_example=f'{max_key[0]}:({max_key[1]})' if max_key else None,
        )

    raw_sum = summarize(raw_all)
    cat_sums = {k: summarize(v) for k, v in by_cat.items()}
    lost_linked = sorted((raw_all & links) - (by_cat['confirmed_minor_planet_target'] & links))
    assert not lost_linked, f'Classifier dropped linked minor-planet pairs: {lost_linked[:5]}'
    t1930 = T.read('t1930_horizons_check.csv', 'receipts')
    return dict(
        full_protocol3_field_test_status='incomplete_delimited_to_mpc_linked_subset_plus_t1930_horizons_check',
        raw_parenthesized_tokens=raw_sum,
        confirmed_minor_planet_target=cat_sums['confirmed_minor_planet_target'],
        non_asteroid_field_annotation=cat_sums['non_asteroid_field_annotation'],
        ambiguous_parenthesized_token=cat_sums['ambiguous_parenthesized_token'],
        linked_pairs_omitted_by_classification=len(lost_linked),
        verified_horizons_field_exception=dict(
            filename='ZT5711T1930001',
            contrast_filename='ZT5911T1930001',
            field_corner_bound_deg=3.894,
            separations_deg={f"{r['filename']}_({r['asteroid_number']})": float(r['separation_deg']) for r in t1930},
            flagged_identity_status='target_field_mismatch',
        ),
    )


def horizons(P):
    """our orbits against JPL Horizons on the drawn positions, and the time error of the published positions with the places of Horizons"""
    H, d, seen = {r['mpc_record']: r for r in T.read('horizons_places.csv') if r['part'] == 'orbits'}, [], set()
    for r in published.load():
        h = H.get(r['mpc_record'])
        if h and r['mpc_record'] not in seen:
            seen.add(r['mpc_record'])
            d.append(np.hypot(((float(r['orbit_ra_deg']) - float(h['ra_deg']) + 180) % 360 - 180) * np.cos(np.radians(r['de'])), float(r['orbit_dec_deg']) - float(h['dec_deg'])) * 3600)
    out = dict(positions=len(d), median_difference_arcsec=round(float(np.median(d)), 2), largest_difference_arcsec=round(float(max(d)), 2))
    for part, k in (('orbits', 'published_times_1954_to_1985'), ('before 1953', 'published_times_1950_to_1952')):
        L = published.against_horizons(part)
        g = [x[1] for x in L if x[2] < 30 and x[3] > .25]
        m, e = published.med(g)
        out[k] = dict(asked=len(L), used=len(g), median_time_error_min=round(m, 2), error=round(e, 2))
    return out


def refraction_on_proven_plates(P):
    """how often does refraction reject the clock on plates of Purple Mountain whose own published position shows it to be right?"""
    out = {}
    for t in ('09', '10', '11'):
        v = [T.family(p['d']) for p in P if p['site'] == 'ZT' and p['tel'] == t and p.get('ok') and p['basis'] == 'published position']
        out['telescope ' + t] = dict(plates=len(v), accepted=sum(d['UT'] < T.NEED for d in v), rejected=sum(d['UT'] >= T.GONE for d in v))
    return out


def half_exposures(P):
    """how far the published asteroids moved in half an exposure on the plates whose middle is stored as the start:
    reports BOTH association-weighted and unique-MPC-line-weighted median and 90th percentile."""
    Q = {p['name']: p for p in P}
    v = []
    by_line = defaultdict(list)
    for r in published.load():
        p = Q[r['filename']]
        if r['time_error'] is not None and r['miss'] < 30 and p['status'] == 'middle stored as start' and p['exp']:
            mv = r['speed'] * p['exp'] / 2
            v.append(mv)
            by_line[r['mpc_record']].append(mv)
    u = [float(np.median(vals)) for vals in by_line.values()]
    return dict(
        associations=len(v),
        median_arcsec_by_association=round(float(np.median(v)), 2),
        p90_arcsec_by_association=round(float(np.percentile(v, 90)), 2),
        unique_mpc_lines=len(u),
        median_arcsec_by_unique_mpc_line=round(float(np.median(u)), 2),
        p90_arcsec_by_unique_mpc_line=round(float(np.percentile(u, 90)), 2),
    )


def offsets(done):
    """right start minus START_O read as universal time, minutes, and first and last date, for every kind of plate with a resolved start_ut"""
    G = defaultdict(list)
    for p in done:
        if p['status'] != 'right' and p['moved'] is not None:
            G[NAMES[p['site']] + ', ' + p['status']].append(p)
    out = {}
    for k, v in sorted(G.items()):
        m = np.array([p['moved'] - p['days'] * 1440 for p in v])
        out[k] = dict(plates=len(v), first=min(p['date'] for p in v), last=max(p['date'] for p in v), least_min=round(float(m.min()), 1), median_min=round(float(np.median(m)), 1), most_min=round(float(m.max()), 1))
    return out


def fractions(P):
    """distance of the refraction time (middle of the exposure) from START_O against half the exposure: 1 means START_O is the start, 0 the middle"""
    G = defaultdict(list)
    for p in P:
        if p['clock'] is None or p['known'] or not p.get('ok') or not p['exp'] or len(p['blind']['ranges']) != 1 or p['blind']['width'] > 45 or not p['d'] or min(p['d'].values()) > T.GONE:
            continue
        if p['days'] or 'disagree' in p['basis'] or p['basis'] == 'plate, against its block':
            continue
        add, p['add'] = p['add'], 0.
        o = T.offset(p, p['clock'])
        p['add'] = add
        s, d = p['series'], p['date']
        if p['site'] == 'ZT':
            k = 'SN, 1964 to 1986' if s == 'SN' else 'T from 2 April 1957' if s == 'T' and d >= '1957-04-02' else 'T to 6 January 1957' if s == 'T' and d <= '1957-01-06' else \
                'N from plate N604' if s == 'N' and T.middle_series(p) == 'middle' else 'N to plate N600' if s == 'N' else 'cluster series I to IV' if s in ('I', 'II', 'III', 'IV') else 'NO' if s == 'NO' else None
        elif p['site'] == 'BJ':
            k = '60/90 cm Schmidt' if p['tel'] == '03' else '40 cm astrograph'
        elif p['site'] == 'SH':
            k = {'UT': 'universal time', 'LST': 'sidereal time'}.get(p['clock'], 'Beijing time')
        elif p['site'] == 'QD':
            k = 'H series 1960 and 1961' if d < '1970' and p['meaning'] == 'middle' else 'comets with the middle, 1973 and 1985' if p['meaning'] == 'middle' else 'start, after 1970' if p['meaning'] == 'start' else 'comets, open'
        else:
            k = 'universal time' if p['clock'] == 'UT' else 'Beijing time'
        if k:
            G[NAMES[p['site']], k].append((o, p['exp'] / 2, np.hypot(p['blind']['width'] * 4 / 6, 4)))
    out = {}
    for k, v in sorted(G.items()):
        a = np.array(v)
        if len(a) < 8:
            continue
        W = np.ones(len(a))
        for _ in range(20):
            w = W / a[:, 2]**2
            z = (a[:, 0] - (w * a[:, 0]).sum() / w.sum()) / a[:, 2]
            W = 1 / np.maximum(1, abs(z) / 2)
        w = W / a[:, 2]**2
        m, h = (w * a[:, 0]).sum() / w.sum(), (w * a[:, 1]).sum() / w.sum()
        e = max(1, 1.4826 * np.median(abs(z))) / np.sqrt(w.sum())
        r = dict(plates=len(a), middle_minus_START_O_min=round(float(m), 1), error=round(float(e), 1), mean_half_exposure_min=round(float(h), 1), fraction=round(float(m / h), 2), fraction_error=round(float(e / h), 2))
        if np.ptp(a[:, 1]) > 4:
            D = np.c_[np.ones(len(a)), a[:, 1]]
            C = np.linalg.inv((D * w[:, None]).T @ D)
            c = C @ ((D * w[:, None]).T @ a[:, 0])
            r.update(slope=round(float(c[1]), 2), slope_error=round(float(np.sqrt(C[1, 1]) * max(1, 1.4826 * np.median(abs(z)))), 2))
        out[k[0] + ', ' + k[1]] = r
    return out


def robust(v):
    """weighted mean, its error and the mean half exposure of rows (offset, half exposure, error)"""
    a = np.array(v)
    W = np.ones(len(a))
    for _ in range(20):
        w = W / a[:, 2]**2
        z = (a[:, 0] - (w * a[:, 0]).sum() / w.sum()) / a[:, 2]
        W = 1 / np.maximum(1, abs(z) / 2)
    w = W / a[:, 2]**2
    return (w * a[:, 0]).sum() / w.sum(), max(1, 1.4826 * np.median(abs(z))) / np.sqrt(w.sum()), (w * a[:, 1]).sum() / w.sum()


def against_proven(P):
    """Purple Mountain, plates taken to hold the middle: refraction time minus START_O on plates whose own published position proves it, and on the others.
    A telescope with a fault of its own shifts both alike. If the others held the start, they would lie half an exposure higher"""
    G = defaultdict(list)
    for p in P:
        if p['site'] == 'ZT' and p['clock'] == 'UT' and p.get('meaning') == 'middle' and p.get('ok') and p['exp'] and len(p['blind']['ranges']) == 1 and p['blind']['width'] <= 45 and p['d'] and min(p['d'].values()) <= T.GONE and not p['days'] and p['tel'] in ('09', '10', '11'):
            G[p['tel'], p['meaning_basis'].startswith('published')].append((T.offset(p, 'UT'), p['exp'] / 2, np.hypot(p['blind']['width'] * 4 / 6, 4)))
    out = {}
    for t in ('09', '10', '11'):
        (m, e, _), (k, f, h) = robust(G[t, True]), robust(G[t, False])
        s = np.hypot(e, f)
        out['telescope ' + t] = dict(plates_with_a_position=len(G[t, True]), refraction_minus_START_O_min=round(float(m), 1), error=round(float(e), 1), other_plates=len(G[t, False]), refraction_minus_START_O_of_the_others_min=round(float(k), 1) + 0., error_of_the_others=round(float(f), 1),
                                     difference_min=round(float(k - m), 1) + 0., error_of_the_difference=round(float(s), 1), difference_if_the_others_held_the_start_min=round(float(h), 1), start_excluded_by_sigma=round(float((h - k + m) / s), 1))
    return out


def scans(P):
    """tests 6 and 7 of amendment 9: lines of asteroids on scans of telescope 09, and the best minute on scans of telescopes 10 and 11"""
    with open(os.path.join(T.HERE, 'protocol', 'draw_9.json'), encoding='utf8') as f:
        d = json.load(f)
    new = {k: g for g, v in d.items() for k in v}
    L = [dict(group='drawn, ' + new[r['filename']] + ' exposure' if r['filename'] in new else 'used before', **r) for r in trails.plates(P)]
    out = {}
    for g in sorted({r['group'] for r in L}):
        q = [r for r in L if r['group'] == g]
        two = [r for r in q if r['lines'] >= 2]
        out[g] = dict(scans=len(q), scans_with_two_lines=len(two), of_these_middle=sum(r['START_O_is'] == 'middle' for r in two), median_middle_after_START_O_min=round(float(np.median([r['middle_after_START_O_min'] for r in two])), 1) if two else None,
                      **{k: sum(r[k] for r in q) for k in ('asteroids', 'lines', 'second_marks', 'moved_places', 'lines_at_moved_places', 'second_marks_at_moved_places')})
    M, best = minutes.test(P)
    C = shutter.results(P)
    return L, M, C, dict(lines=out, median_of_the_drawn_scans_min=(lambda v: round(float(np.median(v)), 1) if v else None)([r['middle_after_START_O_min'] for r in L if r['group'] != 'used before' and r['lines'] >= 2]), best_minute=best,
                         shutter={r['plate']: {k: r[k] for k in ('filename', 'date', 'exposure_min', 'asteroids', 'middle_after_START_O_min', 'error_min', 'ln_l', 'ln_l_middle_minus_start', 'ln_l_with_minus_without_second_exposure', 'ln_l_on_paths_beside')} for r in C})


def votes(P):
    """protocol 2 C and D: which clocks do the plates accept"""
    out = {}
    for name, sel in (('Beijing (60/90 cm Schmidt)', lambda p: p['site'] == 'BJ' and p['tel'] == '03'), ('Beijing (40 cm astrograph)', lambda p: p['site'] == 'BJ' and p['tel'] == '04'), ('Purple Mountain', lambda p: p['site'] == 'ZT'),
                      ('Shanghai, V series 1962 to 1990', lambda p: p['site'] == 'SH' and p['series'] == 'V' and not p['label'] and '1962' <= p['date'] <= '1991'), ('Shanghai, S series 1986 to 1991', lambda p: p['site'] == 'SH' and p['series'] == 'S' and not p['label'] and '1986' <= p['date'] < '1992' and p['tel'] == '01'),
                      ('Shanghai, G series 1960 to 1964', lambda p: p['site'] == 'SH' and p['series'] == 'G' and '1960' <= p['date'] < '1965'), ('Shanghai, 1.56 m telescope', lambda p: p['site'] == 'SH' and p['tel'] == '02' and not p['label'])):
        v = [p for p in P if p.get('ok') and sel(p)]
        f = [T.family(p['d']) for p in v]
        want = 'BT' if 'Beijing' in name or 'G series' in name else 'UT' if 'Purple' in name or 'V series' in name else 'LST'
        dec = [d for d in f if d.get(want, 9e9) < T.NEED or d.get(want, 9e9) >= T.GONE]
        one = Counter(k[0] for d in f for k in [[g for g in d if d[g] < T.NEED]] if len(k) == 1)
        pair = Counter('BT' if d['BT'] < T.NEED else 'UT' for d in f if (d['BT'] < T.NEED) != (d['UT'] < T.NEED))
        out[name] = dict(usable=len(v), expected=want, deciding=len(dec), accept=sum(d.get(want, 9e9) < T.NEED for d in dec), accept_exactly_one=dict(sorted(one.items())), exactly_one_of_UT_and_BT=dict(sorted(pair.items())))
    return out


def labelled(P):
    """plates on which the archive itself names the clock: a control for the refraction clock"""
    out = defaultdict(Counter)
    for p in P:
        if p['label'] and p.get('ok'):
            f = T.family(p['d'])
            lab = {'ST': 'LST', 'BJ': 'BT', 'UT': 'UT', 'MT': 'BT'}[p['label']]
            acc = [g for g in f if f[g] < T.NEED]
            out[p['label']]['agrees, all other clocks fail' if acc == [lab] else 'agrees, another one possible' if lab in acc else 'disagrees, one other clock fits' if len(acc) == 1 else 'disagrees, no single other clock']  += 1
    return {k: dict(sorted(v.items())) for k, v in sorted(out.items())}


def star_years(P):
    """protocol 1: year from the proper motions against the recorded date"""
    Q = {p['name']: p for p in P}
    R = [r for r in T.read('star_years.csv') if r['filename'] in Q and Q[r['filename']]['j']]
    y = lambda p: 2000 + (p['j'] - 2451544.5) / 365.25
    G = defaultdict(list)
    for r in R:
        if float(r['err']) < 8:
            G[r['filename'][:2] + r['filename'][4:6]].append((float(r['epoch']) - y(Q[r['filename']])) / float(r['err']))
    S = {k: max(1., 1.4826 * float(np.median(abs(np.array(v) - np.median(v))))) if len(v) > 15 else 1.5 for k, v in G.items()}
    tot = ok = 0
    bad = []
    for r in R:
        p, s = Q[r['filename']], S.get(r['filename'][:2] + r['filename'][4:6], 1.5)
        e, D = float(r['err']) * s, float(r['epoch']) - y(p)
        if e > 8:
            continue
        tot += 1
        if abs(D) <= 1 or abs(D) <= 4 * e:
            ok += 1
            continue
        q = [tuple(map(float, x.split(':'))) for x in r['quarters'].split() if x != '-']
        g = sum((x - y(p)) * np.sign(D) > 2 * z * s for x, z in q)
        two = r['epoch2'] and (float(r['epoch2']) - y(p)) * np.sign(D) > 2 * float(r['err2']) * s
        if g >= 2 or (len(q) < 3 and two):
            bad.append(dict(p=p, year=float(r['epoch']), error=e, recorded=y(p), sigma=abs(D) / e, quarters=f'{g} of {len(q)}'))
    return tot, ok, sorted(bad, key=lambda b: -b['sigma'])


def midnight(P):
    """amendment 7: how often does the archive give the date of the evening to a plate that began after midnight?"""
    Q, late, n = {p['name']: p for p in P}, 0, 0
    for r in T.read('envelopes.csv'):
        if r['reading'] == 'blind, after midnight':
            m, a = r['written_date'].split('/')[0], T.day(Q[r['filename']]['date'])
            n, late = n + 1, late + (a == T.day(m))
    from math import comb
    tail = lambda x, up: sum(comb(n, i) * x**i * (1 - x)**(n - i) for i in (range(late, n + 1) if up else range(late + 1)))

    def solve(up):
        lo, hi = 0., 1.
        for _ in range(60):
            m = (lo + hi) / 2
            if (tail(m, up) < .025) == up:
                lo = m
            else:
                hi = m
        return round(100 * lo, 1)
    q = [p for p in P if p['clock'] and T.FAMILY.get(p['clock']) == 'BT' and p['h'] < 9]
    return dict(envelopes_drawn=n, date_of_the_evening=late, per_cent=round(100 * late / n, 1), per_cent_95=[solve(True), solve(False)], plates_with_beijing_time_after_midnight=len(q), night_not_checked=sum('not checked' in p['date_basis'] for p in q))


def make():
    P = T.measure(T.plates())
    years = star_years(P)
    W = wrong_record.find(P, years[2])
    for b in years[2]:                                         # flagged by the star motions and not explained: the date stays open
        if not b['p'].get('wrong'):
            b['p']['flag'] = b['year']
    B = T.assign(P)
    info = T.finish(P)
    info.update(years=years, wrong=W, filters=filters.groups(filters.measured(P), W))
    return P, B, info


def main(out):
    P, B, info = make()
    os.makedirs(out, exist_ok=True)
    r = []
    for p in sorted(P, key=lambda p: p['name']):
        d, b = p['d'], p['blind']
        g = lambda c: '' if c not in d else '%.1f' % min(d[c], 9999)
        use = p.get('ok')
        r.append([
            p['name'], p['plate'], obs_label(p), p.get('site_note', ''), p['tel'], p['object'],
            p['date'], p['start'], p['exp_text'], p['filter'], p['emulsion'],
            p['status'], p['clock'] or '', p['basis'],
            p.get('meaning', '') if p['clock'] else '', p.get('meaning_basis', '') if p['clock'] else '',
            T.iso(p['recorded_instant_ut']), T.iso(p['start_ut']), T.iso(p['mid_ut']),
            '' if p['moved'] is None else '%.1f' % p['moved'],
            p.get('rival_hypotheses_ut', ''),
            p['days'] if p['days'] else '', p['date_basis'],
            clock_evidence(p), event_evidence(p), date_evidence(p), duration_status(p), identity_status(p),
            usable_start_ut(p), usable_middle_ut(p), confidence(p),
            g('UT'), g('BT'), g('BT12'), g('BT0'), g('LST'),
            '%.2f' % (b['lst'] / 15) if use else '', ' '.join('%.2f-%.2f' % (x / 15, y / 15) for x, y in b['ranges']) if use else '',
            p['fit']['stars'] if p['fit'] else '',
        ])
    write(os.path.join(out, 'plates_checked.csv'), COLS, r)
    write(os.path.join(out, 'clock_of_blocks.csv'), ['observatory', 'telescope', 'series', 'year_or_night', 'clock', 'best_clock', 'share_of_deciding_plates', 'plates_that_accept_only_this_clock', 'deciding_plates'],
          [[NAMES[k[0]], k[1], k[2], k[3], v[0] or 'open', *((v[1][0], '%.2f' % v[1][1], v[1][2], v[1][3]) if v[1] else ('', '', 0, 0))] for k, v in sorted(B.items())])
    p3_yr = published.by_year(P)
    write(os.path.join(out, 'protocol3_by_year.csv'), list(p3_yr[0]), [list(x.values()) for x in p3_yr])
    tot, ok, bad = info['years']
    write(os.path.join(out, 'years_from_star_motions.csv'), ['filename', 'plate', 'object', 'recorded_date', 'year_from_stars', 'error_years', 'difference_years', 'sigma', 'quarters_that_agree', 'explained_by'],
          [[b['p']['name'], b['p']['plate'], b['p']['object'], b['p']['date'], '%.2f' % b['year'], '%.2f' % b['error'], '%.1f' % (b['year'] - b['recorded']), '%.1f' % b['sigma'], b['quarters'], b['p'].get('wrong', '') and b['p']['wrong'] + ', belongs to ' + b['p']['other']] for b in bad])
    write(os.path.join(out, 'records_of_other_plates.csv'), wrong_record.COLS, wrong_record.rows(info['wrong'], bad))
    write(os.path.join(out, 'filters_checked.csv'), filters.COLS, filters.rows(info['filters']))
    lines, best, curves, tests = scans(P)
    f1 = lambda v: '%.1f' % v if isinstance(v, float) else '' if v is None else v
    for name, L in (('lines_on_scans.csv', lines), ('best_minute_on_scans.csv', best), ('shutter_from_pixels.csv', curves)):
        write(os.path.join(out, name), list(L[0]), [[f1(v) for v in x.values()] for x in L])
    L_img = image_test.csv_rows(image_test.compare(P))
    write(os.path.join(out, 'asteroid_test.csv'), list(L_img[0]), [list(x.values()) for x in L_img])

    timed = [p for p in P if p['j'] is not None and p['h'] is not None and p['ra'] is not None]
    done = [p for p in timed if p['clock']]
    part = Counter(partition_category(p) for p in timed)
    batch_keys = ('batch_middle_stored_as_start', 'batch_clock_not_ut', 'batch_clock_not_ut_duration_unknown')
    batch_rows = [p for p in timed if partition_category(p) in batch_keys]
    not_batch_keys = (
        'right_as_recorded', 'ut_midpoint_duration_unknown', 'ut_midpoint_half_minute_tie',
        'event_open_start_or_middle_undecided', 'clock_named_by_the_archive', 'only_likely',
        'clock_known_but_date_open', 'record_of_another_plate', 'no_clock_decided', 'clock_not_ut_half_minute_tie',
    )
    not_batch = {k: part[k] for k in not_batch_keys if part[k] > 0 or k in (
        'right_as_recorded', 'ut_midpoint_duration_unknown', 'ut_midpoint_half_minute_tie',
        'event_open_start_or_middle_undecided', 'clock_named_by_the_archive', 'only_likely',
        'clock_known_but_date_open', 'record_of_another_plate', 'no_clock_decided',
    )}
    assert len(batch_rows) + sum(not_batch.values()) == len(timed), (len(batch_rows), sum(not_batch.values()), len(timed), dict(part))

    n = dict(
        records=len(P),
        with_date_and_time=len(timed),
        star_lists_measured=sum(p['fit'] is not None for p in P),
        usable_for_the_refraction_clock=sum(bool(p.get('ok')) for p in P),
        clock_decided=len(done),
        coverage=dict(
            populated_recorded_instant_ut=sum(p['recorded_instant_ut'] is not None for p in P),
            populated_start_ut_all=sum(p['start_ut'] is not None for p in P),
            populated_start_ut_normal_decided=sum(p['start_ut'] is not None and not p.get('wrong') for p in P),
            populated_start_ut_replaced_records=sum(p['start_ut'] is not None and bool(p.get('wrong')) for p in P),
            populated_middle_ut_all=sum(p['mid_ut'] is not None for p in P),
            populated_both_start_and_middle_all=sum(p['start_ut'] is not None and p['mid_ut'] is not None for p in P),
            populated_both_start_and_middle_normal_decided=sum(p['start_ut'] is not None and p['mid_ut'] is not None and not p.get('wrong') for p in P),
            usable_start_ut=sum(usable_start_ut(p) == 'yes' for p in P),
            usable_middle_ut=sum(usable_middle_ut(p) == 'yes' for p in P),
            batch_with_both_start_and_middle=sum(p['start_ut'] is not None and p['mid_ut'] is not None for p in batch_rows),
            batch_start_only_missing_duration=sum(p['start_ut'] is not None and p['mid_ut'] is None for p in batch_rows),
        ),
        partition_exact=dict(batch_count=len(batch_rows), not_in_the_batch=not_batch, sum_check=len(batch_rows) + sum(not_batch.values())),
    )
    big = [p for p in done if p['moved'] is not None and abs(p['moved']) > .5]
    n['start_differs_by_more_than_half_a_minute'] = len(big)
    c = Counter(confidence(p) for p in big)
    n['of_these'] = {k: c[k] for k in LEVELS}
    n['wrong_without_a_label'] = len(batch_rows)
    n['wrong_without_a_label_by_kind'] = {
        'middle stored as start': {x: 0 for x in LEVELS[1:4]},
        'clock is not universal time': {x: 0 for x in LEVELS[1:4]},
    }
    for p in batch_rows:
        k = 'middle stored as start' if p['clock'] == 'UT' else 'clock is not universal time'
        n['wrong_without_a_label_by_kind'][k][confidence(p)] += 1
    n['clock_is_not_universal_time'] = sum(p['clock'] != 'UT' for p in done)
    n['middle_stored_as_start'] = sum(p['clock'] == 'UT' and p['meaning'] == 'middle' and bool(p['exp']) for p in done)
    n['middle_stored_as_start_duration_unknown'] = sum(p['clock'] == 'UT' and p['meaning'] == 'middle' and p['exp'] is None for p in done)
    n['middle_of_these_shown_by_a_published_position'] = sum(p['clock'] == 'UT' and p['meaning'] == 'middle' and bool(p['exp']) and bool(p['published_clock']) for p in done)
    n['plates_with_a_position_on_a_second_exposure'] = dict(middle_stored_as_start=sum(p['second'] and p['status'] == 'middle stored as start' for p in done), of_these_without_another_proof=sum(p['second'] and p['status'] == 'middle stored as start' and confidence(p) != 'shown on the plate' for p in done))
    n['universal_date_differs_from_recorded_date'] = sum(p['start_ut'] is not None and int(p['start_ut'] - .5) != int(p['j'] - .5) for p in done)
    n['right_as_recorded'] = not_batch['right_as_recorded']
    n['status_right_literal'] = sum(p['status'] == 'right' for p in done)
    n['status_right_breakdown'] = dict(sorted(Counter(partition_category(p) for p in done if p['status'] == 'right').items()))
    n['labelled_by_the_archive'] = sum(bool(p['label']) for p in P)
    n['status_by_observatory'] = {NAMES[s]: dict(sorted(Counter(p['status'] for p in P if p['site'] == s).items())) for s in ('BJ', 'ZT', 'SH', 'YN', 'QD')}
    n['confidence_of_the_decided_plates'] = dict(sorted(Counter(confidence(p) for p in done).items()))
    n['shift_in_minutes'] = offsets(done)
    n['clock_votes'] = votes(P)
    n['plates_with_a_label'] = labelled(P)
    n['pre_1968_beijing_site_sensitivity'] = pre_1968_beijing_sensitivity(P)
    n['start_or_middle_from_refraction'] = fractions(P)
    n['start_or_middle_from_published_positions'] = published.summary(P)
    n['protocol3_by_year_summary'] = dict(
        total_telescope_years=len(p3_yr),
        status_counts=dict(sorted(Counter(x['status'] for x in p3_yr).items())),
        numbered_object_check=numbered_object_check(P),
    )
    n['middle_on_plates_without_a_position_of_their_own'] = against_proven(P)
    n['middle_stored_as_start_by_telescope'] = {t: dict(plates=sum(c for (u, _), c in Z.items() if u == t), with_a_published_position=Z[t, True]) for Z in [Counter((p['tel'], bool(p['published_clock'])) for p in done if p['status'] == 'middle stored as start' and p['site'] == 'ZT')] for t in sorted({u for u, _ in Z})}
    n['our_orbits_against_JPL_Horizons'] = horizons(P)
    n['refraction_on_plates_with_a_published_position'] = refraction_on_proven_plates(P)
    n['motion_of_the_asteroids_in_half_an_exposure'] = half_exposures(P)
    n['asteroid_test'] = image_test.summary(P)
    n['scans_of_amendment_9'] = tests
    n['pulsating_stars'], curve = pulsating.summary(P)
    write(os.path.join(out, 'pulsating_stars_curve.csv'), ['shift_min', *curve], [[int(g), *('%.2f' % curve[k][i] for k in curve)] for i, g in enumerate(pulsating.GRID)])
    Q, rel = {p['name']: p for p in P}, {r['filename'] for r in T.read('photometric_release.csv')}
    rel_in_img = [Q[k] for k in rel if k in Q]
    batch_set = {p['name'] for p in batch_rows}
    cw = T.read('sd2899_source_crosswalk.csv', 'receipts')
    alias_map = {r['photometric_filename']: r['image_filename'] for r in cw if int(r['exact_id_and_pos_mag_matches']) == int(r['rows_compared'])}
    exp_matched_imgs = set(k for k in rel if k in Q) | {alias_map[k] for k in rel if k not in Q and k in alias_map and alias_map[k] in Q}
    exp_unmatched_phot = sorted(k for k in rel if k not in Q and not (k in alias_map and alias_map[k] in Q))
    a, b = pulsating.copied(P)
    n['photometric_release'] = dict(
        plates_in_photometric_index=len(rel),
        exact_filename_stem_join=dict(
            common_with_15696_image_inventory=len(rel_in_img),
            image_only_without_photometry=len(P) - len(rel_in_img),
            photometry_only_exact_stem=sorted(rel - set(Q)),
            of_these_with_a_decided_clock=sum(p['clock'] is not None for p in rel_in_img),
            in_repaired_batch=sum(p['name'] in batch_set for p in rel_in_img),
        ),
        exposure_level_join_with_demonstrated_sd2899_alias=dict(
            common_exposures=len(exp_matched_imgs),
            image_only_without_photometry=len(P) - len(exp_matched_imgs),
            photometry_only=exp_unmatched_phot,
            of_these_with_a_decided_clock=sum(Q[k]['clock'] is not None for k in exp_matched_imgs),
            in_repaired_batch=sum(k in batch_set for k in exp_matched_imgs),
            demonstrated_aliases=alias_map,
            alias_matched_sources=int(cw[0]['exact_id_and_pos_mag_matches']),
            global_zero_stripping_applied=False,
        ),
        light_curve_points_compared=b,
        of_these_with_date_and_time_copied_unchanged=a,
    )
    n['night_of_2_June_1986'] = dict(zip(('shift_from_refraction_min', 'error', 'plates', 'shift_from_asteroids_min', 'plates_with_asteroids'), (round(x, 1) for x in info['night'])))
    n['twin_plates'] = dict(one_date=info['same'], two_dates=info['two'])
    n['dates_moved'] = dict(sorted(Counter(NAMES[p['site']] + ', ' + ('twin plate' if 'twin' in p['date_basis'] else p['date_basis'] or 'summer time') for p in P if p['days'] or p['known'] == 'summer time crossed midnight').items()))
    n['star_years'] = dict(usable=tot, agree=ok, flagged=len(bad), of_these_with_the_record_of_another_plate=sum(bool(b['p'].get('wrong')) for b in bad))
    n['records_of_other_plates'] = dict(
        total=len(info['wrong']),
        by_kind=dict(sorted(Counter(k for _, k, _ in info['wrong']).items())),
        supplying_replacement_start_ut=sum(bool(p.get('right')) for p, _, _ in info['wrong']),
    )
    n['filters'] = filters.summary(info['filters'])
    n['plates_after_midnight'] = midnight(P)
    n['predictions'] = predictions.evaluate(P, n, info)
    with open(os.path.join(out, 'numbers.json'), 'w', encoding='utf8', newline='') as f:
        json.dump(n, f, indent=1, allow_nan=False)
        f.write('\n')
    return n, P, info


if __name__ == '__main__':
    n, _, _ = main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), 'outputs'))
    print(json.dumps(n, indent=1))
