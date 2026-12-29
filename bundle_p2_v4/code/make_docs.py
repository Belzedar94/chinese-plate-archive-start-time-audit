"""Writes the texts of this folder from the numbers. make(n, P, info) returns {file: text}.
Revision 2:
  - Derives the official user-guide table programmatically from receipts/guide_example_100010654245248128.csv
    (zero hardcoded TUTORIAL tuple, exact -35.5 min for SN2833, repaired FITS plate IDs, FITS SHA-256).
  - Exact 100% partition balance in VERDICT.json (batch_count + sum(not_in_the_batch) == 13,975 == with_date_and_time).
  - Full coverage counts distinguishing recorded_instant_ut, start_ut, middle_ut, pairs, and usable flags.
  - Reconciled 15,696 public image census, 15,680 (15,679 common) photometric index, header_normalization_log.csv.
  - Station 324 (Peking, Shaho) 62P topocentre, pre-1968 BJ site sensitivity, N601-N603 quarantine, T1293 non-double-count.
  - Exact asteroid match/body/scan breakdown, A6 untested recorded windows, DA3718 prospective miss vs post-scan table.
  - Protocol 3 telescope-by-year table summary, numbered-OBJECT check, held-out Shanghai D4, A9.6b reconciliation, design tags.
  - Qualified root_cause, 24 suspect records by evidence tier, 22 anomalous effective colour response plates, Gaia DR2 vs DR3,
    and full attribution (Shang et al. 2024, Ma et al., Yu et al. 2025, Bloom, Barron et al., SHAO, China-VO/NADC, MPC, JPL, Gaia/DPAC, VizieR, MAST)."""
import json, os, statistics, sys
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build, published, table as T
DOI, DOI2 = 'https://doi.org/10.12149/100742', 'https://doi.org/10.12149/103032'
f0 = lambda x: f'{x:,}'


def grid(head, rows):
    return '\n'.join('| ' + ' | '.join(str(c) for c in r) + ' |' for r in [head, ['---'] * len(head), *rows])


def fmt_shift(val):
    if val is None:
        return ''
    if abs(val - round(val)) > 1e-6:
        return f'{val:+.1f}'
    return f'{val:+.0f}'


def facts(n, P):
    """everything the texts need beyond numbers.json"""
    Q = {p['name']: p for p in P}
    k, m = n['wrong_without_a_label_by_kind'], n['asteroid_test']
    clock, mid = k['clock is not universal time'], k['middle stored as start']
    rel = T.read('photometric_release.csv')
    z = [m['chosen for its date'], m['drawn, Xinglong 60/90 cm'], m['drawn, Xinglong 40 cm']]
    half = [p['exp'] / 2 for p in P if p['status'] == 'middle stored as start' and build.confidence(p) in build.LEVELS[1:4] and p.get('moved') is not None and abs(p['moved']) > .5]
    zt = [p for p in P if p['site'] == 'ZT' and p['status'] == 'middle stored as start']
    bj_brk = m['ordinary_bj_23_breakdown']
    return dict(
        half_median=round(statistics.median(half), 1),
        half_most=max(half),
        zt_own=sum(bool(p['published_clock']) for p in zt),
        both_ends=sum('both ends' in p['meaning_basis'] for p in zt),
        open09=sum(p['tel'] == '09' and p.get('meaning_basis', '').startswith('open, the published') for p in P if p['site'] == 'ZT'),
        Q=Q, clock=clock, mid=mid, n_clock=sum(clock.values()), n_mid=sum(mid.values()),
        shown=clock['shown on the plate'] + mid['shown on the plate'],
        agree=clock['by its series, plate agrees'] + mid['by its series, plate agrees'],
        series=clock['by its series'] + mid['by its series'],
        rel=len(rel),
        bj_brk=bj_brk,
        found=sum(x['reported'] for x in z),
        good=sum(x['found_within_20_min_of_the_pretest_middle'] for x in z),
        tested=sum(x['tested'] for x in z),
    )


def listed(L):
    L = list(L)
    return ', '.join(L[:-1]) + ' and ' + L[-1]


def envelopes():
    """the hour on the blind envelopes against the archive (after correcting SD2776/2777/2784 per Amendment 1)"""
    L, d = T.read('envelopes.csv'), {}
    for r in L:
        if r['written_start'] and r['archive_START_O'] not in ('', '-999'):
            d.setdefault(r['reading'], []).append(round((T.clock(r['written_start'])[1] - T.clock(r['archive_START_O'])[1]) * 60) % 1440)
    a, b = d['blind'], d['blind, after midnight']
    c = dict(all=sum(r['reading'] == 'blind' for r in L), timed=len(a), same=a.count(0), hour=a.count(60), eight=a.count(480))
    c['other'] = len(a) - c['same'] - c['hour'] - c['eight']
    return c, len(b), b.count(0), b.count(60)


def guide_rows(Q):
    """Derive the 8 official user-guide rows programmatically from receipts/guide_example_100010654245248128.csv."""
    G = T.read('guide_example_100010654245248128.csv', 'receipts')
    fits_sha = G[0]['fits_sha256']
    rows = []
    for g in G:
        p = Q[g['filename']]
        rows.append([
            p['plate'],
            T_name(p),
            p['date'],
            p['start'],
            p['exp_text'].replace('mm', 'm'),
            T.iso(p['start_ut']).replace('T', ' '),
            T.iso(p['mid_ut']).replace('T', ' '),
            fmt_shift(p['moved']),
            build.confidence(p),
        ])
    return fits_sha, G, rows


def verdict(n, P):
    q, f = facts(n, P), n['filters']
    part = n['partition_exact']
    rel = n['photometric_release']
    rel_stem = rel['exact_filename_stem_join']
    rel_exp = rel['exposure_level_join_with_demonstrated_sd2899_alias']
    rec = n['records_of_other_plates']
    p3_num = n['protocol3_by_year_summary']['numbered_object_check']
    v = {
        'target_caught': True,
        'revision': 4,
        'hunt': 'misdated-historical-images',
        'hunt_url': 'https://skydex.org/hunts/misdated-historical-images',
        'title': 'The start time in the Chinese plate archive holds four different things',
        'claim_type': 'systematic error in the records of a public plate archive, with its causes/limits, and a corrected table',
        'proposed_tier': 'S',
        'proposed_evidence': 'E2',
        'category': 'INFRA',
        'fallback_if_the_reach_is_not_accepted': 'A, E2, INFRA',
        'certified': False,
        'published': False,
        'state': 'sealed locally (revision 4), waits for the outside check',
        'archive': {
            'name': 'Digitized Data of China Astronomical Plates',
            'doi': '10.12149/100742',
            'records': n['records'],
            'with_date_and_time': n['with_date_and_time'],
            'public_inventory_reconciled': True,
            'read_on': '2026-12-29',
        },
        'batch_count': part['batch_count'],
        'batch_threshold': 'abs(start_ut_minus_START_O_min) > 0.5 min, decided clock and non-open event, confidence in {shown on the plate, by its series plate agrees, by its series}',
        'batch': {
            'middle_of_the_exposure_stored_as_its_start': q['n_mid'],
            'clock_is_not_universal_time_and_not_named': q['n_clock'],
            'shown_on_the_plate_itself': q['shown'],
            'by_its_series_and_the_plate_agrees': q['agree'],
            'by_its_series_only': q['series'],
        },
        'not_in_the_batch': part['not_in_the_batch'],
        'status_right_literal_vs_exclusive_partition': {
            'exclusive_partition_right_as_recorded': n['right_as_recorded'],
            'literal_status_eq_right': n['status_right_literal'],
            'breakdown': n['status_right_breakdown'],
        },
        'partition_sum_check': part['sum_check'],
        'coverage': n['coverage'],
        'other_errors': {
            'suspect_records_of_other_plates': rec['total'],
            'suspect_records_by_kind': rec['by_kind'],
            'suspect_records_supplying_replacement_start_ut': rec['supplying_replacement_start_ut'],
            'target_field_mismatch_flagged': ['ZT5711T1930001'],
            'protocol3_numbered_object_test_status': p3_num['full_protocol3_field_test_status'],
            'protocol3_numbered_object_census': {
                'raw_parenthesized_tokens': {
                    'plates': p3_num['raw_parenthesized_tokens']['plates'],
                    'pairs': p3_num['raw_parenthesized_tokens']['pairs'],
                    'mpc_linked_plates': p3_num['raw_parenthesized_tokens']['mpc_linked_plates'],
                    'mpc_linked_pairs': p3_num['raw_parenthesized_tokens']['mpc_linked_pairs'],
                    'fully_linked_plates': p3_num['raw_parenthesized_tokens']['fully_linked_plates'],
                    'partial_plates': p3_num['raw_parenthesized_tokens']['partial_plates'],
                    'wholly_unlinked_plates': p3_num['raw_parenthesized_tokens']['wholly_unlinked_plates'],
                    'unlinked_pairs_on_partial_plates': p3_num['raw_parenthesized_tokens']['unlinked_pairs_on_partial_plates'],
                    'unlinked_pairs_on_wholly_unlinked_plates': p3_num['raw_parenthesized_tokens']['unlinked_pairs_on_wholly_unlinked_plates'],
                    'max_oc_deg': p3_num['raw_parenthesized_tokens']['max_oc_deg'],
                },
                'confirmed_minor_planet_target': {
                    'plates': p3_num['confirmed_minor_planet_target']['plates'],
                    'pairs': p3_num['confirmed_minor_planet_target']['pairs'],
                    'mpc_linked_plates': p3_num['confirmed_minor_planet_target']['mpc_linked_plates'],
                    'mpc_linked_pairs': p3_num['confirmed_minor_planet_target']['mpc_linked_pairs'],
                    'fully_linked_plates': p3_num['confirmed_minor_planet_target']['fully_linked_plates'],
                    'partial_plates': p3_num['confirmed_minor_planet_target']['partial_plates'],
                    'wholly_unlinked_plates': p3_num['confirmed_minor_planet_target']['wholly_unlinked_plates'],
                    'unlinked_pairs_on_partial_plates': p3_num['confirmed_minor_planet_target']['unlinked_pairs_on_partial_plates'],
                    'unlinked_pairs_on_wholly_unlinked_plates': p3_num['confirmed_minor_planet_target']['unlinked_pairs_on_wholly_unlinked_plates'],
                },
                'non_asteroid_field_annotation_plates': p3_num['non_asteroid_field_annotation']['plates'],
                'ambiguous_parenthesized_token_plates': p3_num['ambiguous_parenthesized_token']['plates'],
                'linked_pairs_omitted_by_classification': p3_num['linked_pairs_omitted_by_classification'],
            },
            'plates_of_two_nights_with_anomalous_effective_colour': sum(f['groups'][k]['plates'] for k in f['groups'] if k.startswith('stretch')),
            'single_plates_with_anomalous_effective_colour': f['groups']['single plate']['plates'],
        },
        'also_affected': {
            'name': 'Photometric Catalogs of Single-exposure Plates and Variable Candidates',
            'doi': '10.12149/103032',
            'plates_in_photometric_index': rel['plates_in_photometric_index'],
            'exact_filename_stem_join': {
                'common': rel_stem['common_with_15696_image_inventory'],
                'image_only': rel_stem['image_only_without_photometry'],
                'photometry_only': len(rel_stem['photometry_only_exact_stem']),
                'photometry_only_keys': rel_stem['photometry_only_exact_stem'],
                'in_repaired_batch': rel_stem['in_repaired_batch'],
            },
            'exposure_level_join_with_demonstrated_sd2899_alias': {
                'common': rel_exp['common_exposures'],
                'image_only': rel_exp['image_only_without_photometry'],
                'photometry_only': len(rel_exp['photometry_only']),
                'in_repaired_batch': rel_exp['in_repaired_batch'],
                'demonstrated_alias': rel_exp['demonstrated_aliases'],
                'alias_matched_sources': rel_exp['alias_matched_sources'],
                'global_zero_stripping_applied': False,
            },
        },
        'root_cause': (
            'Measured pattern: START_O holds unlabelled Beijing time, 12-hour Beijing time, sidereal time, or universal time '
            '(with TIMESYS = -999), and on Purple Mountain asteroid series and Qingdao comet series holds exposure midpoints '
            'instead of starts. Inferred history (no archive data-entry logs are available, and public envelope images are '
            'absent for Purple Mountain telescopes 09 and 10): envelope times appear to have been transcribed without a clock '
            'tag and converted to universal time only on some nights or series, while midpoints entered START_O at an '
            'unrecorded stage.'
        ),
        'earlier_reports_found': 0,
        'overlap_with_bloom_2026': 0,
        'overlap_with_skydex': 0,
        'novelty_scope_note': 'provisional negative screen on 2026-12-29 UTC across SkyDex (all 10 hunt entries), arXiv, Crossref, DataCite, Zenodo, GitHub, and targeted English/Chinese web searches; does not prove absolute priority or nonpublic knowledge',
        'predictions': dict(sorted(Counter(p['result'] for p in n['predictions']).items())),
    }
    return json.dumps(v, indent=1, allow_nan=False, ensure_ascii=True) + '\n'


def report(n, P):
    q, f, st, o = facts(n, P), n['filters'], n['status_by_observatory'], n['start_or_middle_from_published_positions']
    Q, sh, ph, a = q['Q'], n['shift_in_minutes'], n['pulsating_stars'], n['asteroid_test']
    v, rel, cp, mn = n['clock_votes'], n['photometric_release'], n['middle_on_plates_without_a_position_of_their_own'], n['plates_after_midnight']
    h, pub, hz = n['start_or_middle_from_refraction'], ph['published_light_curves'], n['our_orbits_against_JPL_Horizons']
    cov, part = n['coverage'], n['partition_exact']
    pm = 'Purple Mountain, middle stored as start'
    bj_obs = 'Beijing (Xinglong / pre-1968)'
    moved = n['motion_of_the_asteroids_in_half_an_exposure']
    c09, before, after = (
        [x for x in n['scans_of_amendment_9']['shutter'].values() if k(x)]
        for k in (
            lambda x: Q[x['filename']]['tel'] == '09' and x['filename'] != 'ZT8409SN3474001',
            lambda x: Q[x['filename']]['tel'] == '11' and x['date'] < '1957-02',
            lambda x: Q[x['filename']]['tel'] == '11' and x['date'] > '1957-02',
        )
    )
    before, after, bm = [x['ln_l_middle_minus_start'] for x in before], [x['ln_l_middle_minus_start'] for x in after], n['scans_of_amendment_9']['best_minute']
    w, ov, co = o['second_exposures_on_telescope_09'], o['two_fields_at_once_on_telescope_09'], o['comets_of_Qingdao_and_Xinglong_against_JPL_Horizons']
    s83, s80 = f['groups']['stretch of the night 1983-01-21/22'], f['groups']['stretch of the night 1980-09-11/12']
    rec_meta = n['records_of_other_plates']
    wrong = rec_meta['total']
    pre68 = n['pre_1968_beijing_site_sensitivity']
    p3_sum = n['protocol3_by_year_summary']
    show = lambda k: (lambda r: f"{r['first']} to {r['last']}")(sh[k])
    rows = [
        ['Beijing (Xinglong / pre-1968)', 'Beijing time (8 hours ahead of UT)', f0(st[bj_obs]['Beijing time']), show(f'{bj_obs}, Beijing time'), '-480 min (net +960 on 28 day-shifted rows)'],
        ['Purple Mountain', 'middle of the exposure, in UT', f0(st['Purple Mountain']['middle stored as start']), show(pm), f"-0.5 to {sh[pm]['least_min']:g} min, median {sh[pm]['median_min']:g}"],
        ['Shanghai', 'sidereal time', f0(st['Shanghai (Sheshan)']['sidereal time']), show('Shanghai (Sheshan), sidereal time'), f"{sh['Shanghai (Sheshan), sidereal time']['least_min']:g} to {sh['Shanghai (Sheshan), sidereal time']['most_min']:+g} min"],
        ['Shanghai', 'Beijing time', f0(st['Shanghai (Sheshan)']['Beijing time']), show('Shanghai (Sheshan), Beijing time'), '-480 min'],
        ['Shanghai', 'Beijing time on a 12-hour dial', f0(st['Shanghai (Sheshan)']['Beijing time, evening hour without + 12'] + st['Shanghai (Sheshan)']['Beijing time, 12 for 0 hours']), show('Shanghai (Sheshan), Beijing time, evening hour without + 12'), '+240 min'],
        ['Yunnan', 'Beijing time, on some nights', f0(st['Yunnan']['Beijing time']), show('Yunnan, Beijing time'), '-480 min'],
        ['Qingdao', 'Beijing time, from 1983', f0(st['Qingdao']['Beijing time']), show('Qingdao, Beijing time'), '-480 min'],
        ['Qingdao', 'middle of the exposure, in UT (H series, comets)', f0(st['Qingdao']['middle stored as start']), show('Qingdao, middle stored as start'), f"median {sh['Qingdao, middle stored as start']['median_min']:g} min"],
    ]
    fits_sha, _, tut = guide_rows(Q)
    miss = [p for p in n['predictions'] if p['result'] == 'missed']
    env, late_timed, late0, late1 = envelopes()
    fresh = [p['found'] for p in n['predictions'] if p['protocol'] == '6, 5'][0].split()[-1]
    _, _, bad = INFO['years']
    open_years = [b for b in bad if not b['p'].get('wrong')]
    brk = q['bj_brk']
    ast_rows = [
        ['Recorded time as UT start + E/2 (+/-15 min)', brk['recorded_ut_pm15']['scans'], brk['recorded_ut_pm15']['object_scan_matches'], brk['recorded_ut_pm15']['distinct_objects'], brk['recorded_ut_pm15']['scans_with_matches']],
        ['Pretest comparison midpoints (+/-15 min)', brk['proposed_pretest_pm15']['scans'], brk['proposed_pretest_pm15']['object_scan_matches'], brk['proposed_pretest_pm15']['distinct_objects'], brk['proposed_pretest_pm15']['scans_with_matches']],
        ['Pretest comparison midpoints (exact)', brk['proposed_pretest_exact']['scans'], brk['proposed_pretest_exact']['object_scan_matches'], brk['proposed_pretest_exact']['distinct_objects'], brk['proposed_pretest_exact']['scans_with_matches']],
        ['+/-15 min, excluding shift calibrators (SD2776/SD2777)', brk['excluding_shift_calibrators_pm15']['scans'], brk['excluding_shift_calibrators_pm15']['object_scan_matches'], brk['excluding_shift_calibrators_pm15']['distinct_objects'], brk['excluding_shift_calibrators_pm15']['scans_with_matches']],
        ['+/-15 min, excluding entire 2/3 June 1986 night', brk['excluding_june_2_3_1986_pm15']['scans'], brk['excluding_june_2_3_1986_pm15']['object_scan_matches'], brk['excluding_june_2_3_1986_pm15']['distinct_objects'], brk['excluding_june_2_3_1986_pm15']['scans_with_matches']],
        ['Exact, excluding entire 2/3 June 1986 night', brk['excluding_june_2_3_1986_exact']['scans'], brk['excluding_june_2_3_1986_exact']['object_scan_matches'], brk['excluding_june_2_3_1986_exact']['distinct_objects'], brk['excluding_june_2_3_1986_exact']['scans_with_matches']],
        ['+/-15 min, reporting scans only', brk['only_reporting_scans_pm15']['scans'], brk['only_reporting_scans_pm15']['object_scan_matches'], brk['only_reporting_scans_pm15']['distinct_objects'], brk['only_reporting_scans_pm15']['scans_with_matches']],
    ]
    part_rows = [
        ['In repaired batch (abs shift > 0.5 min, decided clock & non-open event)', f0(part['batch_count'])],
        ['Right as recorded (UT start)', f0(part['not_in_the_batch']['right_as_recorded'])],
        ['UT midpoint with unknown/unparsed duration (middle_ut kept, start_ut blank)', f0(part['not_in_the_batch']['ut_midpoint_duration_unknown'])],
        ['UT midpoint with shift exactly 0.5 min (1m exposure tie)', f0(part['not_in_the_batch']['ut_midpoint_half_minute_tie'])],
        ['Event open (start or middle undecided, incl. N601-N603 & T1293)', f0(part['not_in_the_batch']['event_open_start_or_middle_undecided'])],
        ['Clock named by the archive itself', f0(part['not_in_the_batch']['clock_named_by_the_archive'])],
        ['Only likely (e.g. date moved by plate-number order only)', f0(part['not_in_the_batch']['only_likely'])],
        ['Clock known, date open', f0(part['not_in_the_batch']['clock_known_but_date_open'])],
        ['Suspect record of another plate (timed subset of 24 total)', f0(part['not_in_the_batch']['record_of_another_plate'])],
        ['No clock decided', f0(part['not_in_the_batch']['no_clock_decided'])],
        ['Total timed-and-positioned universe', f0(part['sum_check'])],
    ]
    bj_com = co['Beijing (station 324, Shaho), start, or end of the line']
    qd_com = co['Qingdao, middle']
    rel_stem = rel['exact_filename_stem_join']
    rel_exp = rel['exposure_level_join_with_demonstrated_sd2899_alias']
    p3_num = p3_sum['numbered_object_check']
    t19_sep = p3_num['verified_horizons_field_exception']['separations_deg']
    bj_bp = bj_com['by_plate']
    bj_indiv_str = f"{bj_bp['DA33']:+.2f}, {bj_bp['DA35']:+.2f}, and {bj_bp['DA39']:+.2f} min"
    return f"""# The start time in the Chinese plate archive holds four different things: on {f0(q['n_mid'])} plates it is the middle of the exposure, on {f0(q['n_clock'])} it runs on a clock that nobody named

**Proposed class:** S · E2 · [INFRA] for the SkyDex hunt `misdated-historical-images`. If the outside check does not see the reach that S needs, we propose A · E2 · [INFRA]. **State:** sealed locally (revision 4), waiting for the outside check. Nothing has been published or sent, and nobody has been told.

**Core verified claim:** A consumer of the two NADC releases ({DOI} and {DOI2}) must resolve both the clock and the exposure event separately before predicting moving-object positions or folding multi-observatory light curves. Treating the Beijing (Xinglong / pre-1968) Schmidt and astrograph series uniformly as universal time, or adding half an exposure to the late Purple Mountain asteroid series, produces demonstrably wrong epochs. We do **not** claim {f0(part['batch_count'])} individually proven replacement start times: the table separates per-plate evidence from series-level assignments and keeps unresolved durations and events explicitly open.

**Block, inventory reconciliation, and the `SD2899` source-level crosswalk:** "Digitized Data of China Astronomical Plates" ({DOI}) has **{f0(n['records'])}** public scanned plates in both the live FITS and star-list indexes (1901 to 1998, taken at Shanghai, Purple Mountain, Beijing [Xinglong and pre-1968 sites], Yunnan and Qingdao), matching the SHAO release announcement and Protocol 1. Four public keys absent from revision 1 (`BJ8203SD1404001`, `YN8105Y2001`, `YN8105Y5001`, `YN8105Y6001`) are reconciled in `receipts/inventory_reconciliation.csv`. `BJ8203SD1404001` has a refraction minimum chi2 of 49.45 (> 9 quality cut), so it is refraction-unusable and enters as series-only Beijing time without inflating proven counts; the three Yunnan keys are untimed (`-999`). In the photometric release ({DOI2}), the live index holds **{f0(rel['plates_in_photometric_index'])}** single-exposure tables. Under an **exact filename-stem join**, **{f0(rel_stem['common_with_15696_image_inventory'])}** match the image census, **{rel_stem['image_only_without_photometry']}** image plates lack a photometric stem, **1** photometric key (`BJ8703SD2899001`, whose short-key FITS endpoint returns an HTTP 200 NADC HTML warning page) is unmatched by exact string, and **{f0(rel_stem['in_repaired_batch'])}** fall in the repaired batch. However, source-level comparison (`receipts/sd2899_source_crosswalk.csv`) between photometric `BJ8703SD2899001-B.fits` (SHA-256 `0174dbc9f9f849074045bd46ee506d5da9bd60893dc1274e2bd3ef22a3e54f5f`) and image `BJ87003SD2899001.out` (SHA-256 `ee1f02c621313206aff3c0f578ceefa8d9e23896ddb94e48b7c7ff20dc36208e`) proves **12,114/12,114 identical Gaia DR2 IDs and `(RA, Dec, X, Y, mag)` rows** (12,114 distinct IDs, max numeric diff `0.0`). Counting that single demonstrated exposure alias once (with **no** global zero-stripping rule applied), the **exposure-level join** yields **{f0(rel_exp['common_exposures'])}** common exposures, **{rel_exp['image_only_without_photometry']}** image-only plates, **0** photometry-only plates, and **{f0(rel_exp['in_repaired_batch'])}** exposures in the repaired batch. In total, **{f0(n['with_date_and_time'])}** plates have a usable date, time and sky position. Read on 28 December 2026.

**FITS header reconciliation and filter normalization:** In revision 1, comma-shifted CSV extraction corrupted 965 `CD_PLA` and 965 `OBJECT` fields (including 616 telescope 09 rows starting with a parenthesized asteroid number, turning `SN2339`, `SN2893`, `SN3096` into `(1755)`, `(1564)`, `(245)` and `SN2771`, `SN2772`, `T2231` into `1`) and flattened compound exposure/filter fields (such as `SD2024` `10.0,100.0m` / `GG13,UG2`). Checking 1,158 live China-VO FITS primary headers restored exact FITS card values across 1,025 files (`receipts/header_normalization_log.csv`, 2,014 logged entries), while preserving genuine upstream FITS header faults such as `BJ8104DA2923001` (`CD_PLA = DA2993`). Note also that in the original CSV extraction some plates whose primary FITS `FILTER_O`/`FILTER` card literally says `none` (including 34 sampled controls such as `DA30`, `DA31`, `DA33`, `DA35`, and `DA39`) were normalized to blank in `data/plates.csv`; we document this extraction convention rather than extrapolating it to all blank filters.

**Result.** Every scan carries `START_O`, described in sampled primary headers as "Beginning time of the first observation", while `TIMESYS` is `-999` (empty). Asking the stars and asteroids on the plates what `START_O` holds reveals four regimes (figure 1): Beijing time, sidereal time, universal time, and on most Purple Mountain asteroid plates (plus one Qingdao comet series) the **middle** of the exposure rather than its beginning. For **{f0(part['batch_count'])} plates** (strict threshold `|start_ut - START_O| > 0.5 min`, decided clock, non-open event, confidence shown / series+agrees / series), the time is not the start in universal time and nothing in the archive says so:

- On **{f0(q['n_mid'])} plates** the field holds the middle of the exposure in universal time, contradicting the header comment. The true start is half an exposure earlier ({q['half_median']:g} minutes in the median, up to {q['half_most']:g}). An additional {n['middle_stored_as_start_duration_unknown']} decided UT midpoint plates lack a parsed exposure duration: `outputs/plates_checked.csv` keeps their known `middle_ut` and leaves `start_ut` blank rather than treating them as `right`.
- On **{f0(q['n_clock'])} plates** the clock is Beijing time, a 12-hour Beijing dial, or sidereal time. Leaving `TIMESYS` empty does not assert universal time, but reading the unlabelled number as universal time errs by 8 hours on most of them and by up to ~17 hours on a fixed date for sidereal time (up to -1,920 min net when a day shift crosses midnight, as on `SD2800`).

We found no earlier public report of this in our provisional 28 December 2026 search (`GATE_V0_REPORT.md`). We do not claim absolute priority or that nobody knew.

**Exact partition of all {f0(n['with_date_and_time'])} timed-and-positioned plates** (zero deficit):

{grid(['Category', 'Plates'], part_rows)}

**Coverage and orthogonal evidence columns in `outputs/plates_checked.csv`:** Every decided row preserves the clock-converted recorded instant in `recorded_instant_ut` ({f0(cov['populated_recorded_instant_ut'])} plates) separately from the physical instants `start_ut` ({f0(cov['populated_start_ut_all'])} populated: {f0(cov['populated_start_ut_normal_decided'])} normal + {cov['populated_start_ut_replaced_records']} replaced records; {f0(cov['usable_start_ut'])} flagged `usable_start_ut = yes`) and `middle_ut` ({f0(cov['populated_middle_ut_all'])} populated; {f0(cov['usable_middle_ut'])} flagged `usable_middle_ut = yes`). Both `start_ut` and `middle_ut` are populated together on **{f0(cov['populated_both_start_and_middle_all'])}** rows ({f0(cov['batch_with_both_start_and_middle'])} inside the repaired batch, plus {cov['batch_start_only_missing_duration']} batch rows with `start_ut` only and unknown duration). On all {part['not_in_the_batch']['event_open_start_or_middle_undecided']} open-event rows (`START_O_is = open`), disputed physical `start_ut` and `middle_ut` are left blank and both rival intervals are listed in `rival_hypotheses_ut`. Orthogonal columns `clock_evidence`, `event_evidence`, `date_evidence`, `duration_status`, and `identity_status` separate the evidence dimensions that the summary `confidence` column compresses:

{grid(['Summary confidence in batch', 'Middle stored as start', 'Clock not named', 'Together'], [[k, f0(q['mid'][k]), f0(q['clock'][k]), f0(q['mid'][k] + q['clock'][k])] for k in build.LEVELS[1:4]])}

"Shown on the plate" requires per-plate evidence (a qualifying published asteroid position of this plate, blind asteroid recovery on its scan, a direct envelope clock reading on special nights, or a refraction fit accepting one clock and rejecting all modeled alternatives). Note that uniqueness is relative to the modeled alternatives (e.g., on 71 summer 1986 to 1991 BJ plates marked shown as BT, 3 also fit a 1-hour daylight-saving alternative and 5 fail to reject it). "By its series" is a series-level assignment from other plates of the same telescope and years. At Purple Mountain, {f0(q['zt_own'])} of {f0(st['Purple Mountain']['middle stored as start'])} UT midpoint plates with parsed durations have a direct published position of their own supporting the middle.

## In plain words

The observatories wrote the time of each photograph on its paper envelope: some wrote Beijing time, some sidereal time, some universal time. When the envelopes were digitized into one table, the clock was not recorded in `TIMESYS` (`-999`). On some nights Beijing time appears to have been converted to universal time, on most nights not, with no field indicating which. On most asteroid plates of Purple Mountain the recorded instant is the exposure midpoint rather than the opening of the shutter, yet it occupies `START_O`.

The atmosphere keeps time independently of headers. Differential refraction compresses every plate slightly toward the zenith; the orientation and amplitude of that shear give the local sidereal time of the exposure midpoint from star positions alone, without reading the recorded date or hour (though testing a candidate clock still requires a site, calendar date, and exposure model).

## The archive's own example

The archive's user guide (https://nadc.china-vo.org/article/20251208154507) walks users through plotting the B-band light curve of source `100010654245248128` (`100010654245248128.fits`, SHA-256 `{fits_sha}`, all 8 rows extracted programmatically in `receipts/guide_example_100010654245248128.csv`). **All eight timestamps lie inside the repaired batch** (3 marked `shown on the plate`, 5 `by its series, plate agrees`). The table below lists reconstructed UT starts and midpoints (for light-curve phase folding, use `middle_ut`). These eight timestamps demonstrate direct exposure of the official worked example to both faults, though the example alone does not establish a changed variability classification:

{grid(['Plate', 'Collection', 'Date', 'START_O', 'Exp', 'Reconstructed start (UT)', 'Reconstructed middle (UT)', 'Start shift (min)', 'Confidence'], tut)}

Look at the three Purple Mountain double-tube pairs (`SN0014`/`SN0013`, `SN2772`/`SN2771`, `SN2834`/`SN2833`): the recorded times sit 15.0, 15.0, and 15.5 minutes apart, yet in every pair the reconstructed shutter openings coincide (`16:06:00`, `14:49:48`, `11:19:55`), with `SN2833` shifted by **-35.5 minutes** (exact half of 71m, not truncated -35). Meanwhile `DA30` and `DA31` (January 1965, pre-1968 Beijing site) are in Beijing time (-480 minutes).

## The faults, with start and end

{grid(['Observatory', 'START_O holds', 'Plates', 'First and last', 'Right start minus START_O'], rows)}

The smaller groups (11 plates of 2 June 1986, 6 of 3 May 1986, 8 of November 1990 and others) stand below and in `outputs/plates_checked.csv`. In the exclusive partition above, **{f0(n['right_as_recorded'])}** plates are `right_as_recorded` (eligible UT starts after excluding archive-named, only-likely, and open-date rows); a literal `status == 'right'` filter on `outputs/plates_checked.csv` returns **{f0(n['status_right_literal'])}** rows (`{f0(n['right_as_recorded'])}` eligible + `{n['status_right_breakdown'].get('only_likely', 0)}` only likely + `{n['status_right_breakdown'].get('clock_named_by_the_archive', 0)}` named clock + `{n['status_right_breakdown'].get('clock_known_but_date_open', 0)}` open star-motion dates).

**Where the middle begins.** At Purple Mountain the convention changed telescope by telescope:

- **Telescope 10 (`N` series):** on the night of 31 October 1956. Through plate `N600` the field holds the start ({o['10']['START_is_start']['plates']} direct plates); from `N604` of the same night onward it holds the middle ({o['10']['START_is_middle']['plates']} direct plates; figure 4). One later plate, `N1091` (December 1958), shares its MPC line with the middle of `N1092` and is excluded. **Quarantine of `N601` to `N603`:** in revision 1, assigning `N603` (`13:23:13`, 20m) as a start made it end at `13:43:13`, physically overlapping `N604` (`13:44:43`, 11m midpoint -> begins `13:39:13`) by 4 minutes on the single 60 cm refractor. Revision 2 quarantines `N601`, `N602`, and `N603` as `START_O_is = open` with both rival hypotheses documented until observing logs can resolve the sequence.
- **Telescope 11 (`T` series):** between 6 January and 2 April 1957. There are **357** direct start matches through `T1126` (6 January 1957) and **{f0(o['11']['START_is_middle']['plates'])}** direct midpoint matches starting with `T1132` (2 April 1957). One later plate, `T1293` (13 November 1957, bringing the raw half-later match count to {o['11']['START_is_start']['plates']}), has a position half an exposure after `START_O`, which fits either a start or the end of a trail; `T1293` is kept `open` (leaving `start_ut` and `middle_ut` blank with rival hypotheses `12:37/12:47` vs `12:27/12:37`) and is never double-counted as both an established start and an extra open case.
- **Double 40 cm telescope 09 (`SN` series):** direct midpoint matches run from 8 October 1964 to 8 November 1985 (extension to 1988 relies on the series). {q['both_ends']} plates have positions at both ends of the asteroid trail, pinning `START_O` to the middle; {q['open09']} plates with a solitary half-later match remain `open`. The 18 raw half-later matches are not 18 secure starts. Cluster plates of telescope 09 (series I to IV) hold the start.
- **Qingdao (`H` series & comets):** comet Halley 1985 holds the start through 24 September (3 plates) and the middle from 25 September (8 plates); comet Kohoutek 1973/1974 and H-series plates also hold the middle.

## Historical observing site for Beijing (`BJ`) plates and station `324` vs `327`

The prefix `BJ` identifies the institutional Beijing Astronomical Observatory (now NAOC) collection rather than a single dome. NAOC station history dates Xinglong (`MPC 327`) site selection to 1965 and operation to 1968. All 3 Beijing MPC comet records in the archive (`DA33`, `DA35`, `DA39`, comet `62P/Tsuchinshan 1`, January 1965) carry **MPC station code `324` (Peking Observatory, Shaho Station: `116.3277 E, 40.1009917 N, 0.0396901 km`)**, not `327` (Xinglong). Recomputing `62P` with JPL Horizons `CENTER='324@399'` changes the three time residuals by at most 0.222 min: evaluated directly from `data/horizons_places.csv` (5-decimal coordinates), `DA33`, `DA35`, and `DA39` give **{bj_indiv_str}** (median **{bj_com['median_time_error_min']:+.2f} min**, max {bj_com['largest_time_error_min']:.2f} min against a 30 min half-exposure; unrounded live Horizons ephemerides give `+4.45, -2.93, and +2.96 min`, median `+2.96 min`, differing by `<= 0.009 min` from 5-decimal coordinate rounding), confirming Beijing time and start.

Across the archive there are **{pre68['pre_1968_entries']}** dated `BJ` entries before 1968 ({pre68['pre_1968_timed']} with usable times, {pre68['pre_1968_refraction_usable']} refraction-usable, including guide plates `DA30` and `DA31`). Because plate-by-plate historical dome transfers before 1968 are not encoded in the FITS headers, `outputs/plates_checked.csv` explicitly flags these rows in `site_note` rather than blindly reassigning all `BJ` plates to Shaho. Across three site/pressure sensitivity models (`Xinglong p=0.91`, `Shaho 324 p=0.91`, `Shaho 324 p=1.00`), the pre-1968 exclusive refraction vote stays unchanged at **15 only-BT vs 10 only-UT**: `DA30` gives BT chi2 `2.2 / 4.4 / 1.4` and `DA31` gives `0.4 / 0.6 / 0.4` (UT rejected at `> 9,999` throughout), while `DA39` gives `16.1 / 32.7 / 12.4`, crossing the rejection threshold (`25`) under one pressure assumption without historical meteorology.

## Root cause and what remains inferential

1. **Envelopes (blinding corrected):** In revision 1, three envelopes already viewed in Amendment 1 (`SD2776`, `SD2777`, `SD2784`) were mislabelled `blind` in `data/envelopes.csv`; revision 2 relabels them `later, archive value in sight`. Of the **{env['all']}** genuinely blind general envelopes, **{env['timed']}** have a readable hour and archive time: **{env['same']}** match the archive number literally, **{env['hour']}** (May/June 1986) remove 1 hour of summer time while remaining in Beijing time, **{env['eight']}** remove 8 hours (yielding UT), and **{env['other']}** differ for other reasons. Purple Mountain envelopes write "U.T." and sometimes give one time without stating start vs middle. Crucially, the public archive provides **no envelope images for Purple Mountain asteroid telescopes 09 and 10**, and **no archive data-entry logs** exist publicly; hence we cannot prove which transcription step introduced the midpoints or who converted specific nights.
2. **Header design:** `TIMESYS` is `-999` across sampled primary headers. In the sister archive of Ulugh Beg Astronomical Institute plates scanned by the same laboratory with the same header schema, `TIMESYS` reads `"UT"` (`MNRAS 547, stag335`, Table A1), confirming that the header field was intended to carry the time system.
3. **Downstream propagation:** The photometric release ({DOI2}) propagates the exact same date and time information across all {f0(rel['light_curve_points_compared'])} compared source-plate pairs (350 stars, 3,969 plates: 13,458 literal matches plus 1,421 `-999` values normalized to blanks). Joining the inventories places **{f0(rel_stem['in_repaired_batch'])}** of {f0(rel_stem['common_with_15696_image_inventory'])} exact-stem matches (**{f0(rel_exp['in_repaired_batch'])}** of {f0(rel_exp['common_exposures'])} exposures once the demonstrated `SD2899` alias is counted once) inside the repaired batch.

## Five kinds of evidence

**1. Differential refraction (the air).** From each plate's `.out` star list we fit the sky shear and infer the sidereal time of the exposure midpoint without using the recorded date or time (retaining site and filename-year astrometric propagation). {f0(n['star_lists_measured'])} timed plates were measured and {f0(n['usable_for_the_refraction_clock'])} pass quality cuts (`>= 60` stars, `min chi2 <= 9`, allowed width `< 180 deg`).

{grid(['Group', 'Accept exactly one of BT family and UT', 'Of these BT family', 'Of these UT'], [[k, f0(sum(v[k]['exactly_one_of_UT_and_BT'].values())), f0(v[k]['exactly_one_of_UT_and_BT'].get('BT', 0)), f0(v[k]['exactly_one_of_UT_and_BT'].get('UT', 0))] for k in list(v)[:3]])}

Beijing and Purple Mountain act as each other's control: one column, one program, two opposite peaks (figure 3). In Shanghai (held-out from `protocol/dev_list.json` per Protocol 2 D4), the V series accepts UT (`163/165`, `210/214` all), the S series (`27/27`, `35/35` all) and 1.56 m telescope (`40/44`, `56/60` all) accept sidereal time, and the G series (`118/118`, `148/148` all) accepts Beijing time. Do not generalize a single clock across Shanghai, Qingdao, or Yunnan.

**2. Published asteroid and comet positions (MPC + JPL Horizons).** Purple Mountain, Qingdao, and Beijing sent astrometric positions in universal time to the Minor Planet Center.

- *At `START_O` itself:* {o['09']['START_is_middle']['plates']} plates on telescope 09, {o['10']['START_is_middle']['plates']} on telescope 10, and {f0(o['11']['START_is_middle']['plates'])} on telescope 11 match `START_O` within 0.6 min. Protocol 3's telescope-by-year breakdown (`outputs/protocol3_by_year.csv`, {p3_sum['total_telescope_years']} telescope-years) and unified delimited numbered-`OBJECT` census (`{f0(p3_num['confirmed_minor_planet_target']['plates'])}` confirmed minor-planet plates / `{f0(p3_num['confirmed_minor_planet_target']['pairs'])}` pairs out of `{f0(p3_num['raw_parenthesized_tokens']['plates'])}` raw plates / `{f0(p3_num['raw_parenthesized_tokens']['pairs'])}` pairs, with `{f0(p3_num['confirmed_minor_planet_target']['mpc_linked_plates'])}` linked plates / `{f0(p3_num['confirmed_minor_planet_target']['mpc_linked_pairs'])}` linked pairs, `0` linked pairs omitted, plus the directly verified JPL Horizons field mismatch on **`ZT5711T1930001`** at `{t19_sep['ZT5711T1930001_(171)']:.2f}` and `{t19_sep['ZT5711T1930001_(598)']:.2f} deg` vs `3.894 deg` bound, flagged `identity_status = target_field_mismatch`) are documented in `RED_TEAM_AUDIT.md`.
- *Second exposures on telescope 09:* Most telescope 09 MPC times sit `E/2 + 25` min after `START_O` for `E <= 45` min and `E/2 - 5` min for longer plates (corresponding to a 10m trailing mark opened 20m after the shorter tube closed). Under the midpoint hypothesis, {f0(w['START_O_is_the_middle']['positions'])} distinct MPC lines on {f0(w['START_O_is_the_middle']['plates'])} plates fit this schedule (`{w['START_O_is_the_middle']['median_time_error_min']:+.2f} +/- {w['START_O_is_the_middle']['error']} min`), vs {w['START_O_is_the_start']['positions']} under the start hypothesis. `MULTIEXP` is `-999` in sampled headers. This retrospective schedule does not prove a second mark on every long plate.
- *Accuracy of published times:* Orbit residuals are {o['09']['START_is_middle']['median_time_error_min']:+.2f} +/- {o['09']['START_is_middle']['error']} min (09), {o['10']['START_is_middle']['median_time_error_min']:+.2f} +/- {o['10']['START_is_middle']['error']:.2f} min (10), and {o['11']['START_is_middle']['median_time_error_min']:+.2f} +/- {o['11']['START_is_middle']['error']} min (11), against 10 to 15 min half-exposures. Independent JPL Horizons queries give {hz['published_times_1954_to_1985']['median_time_error_min']:+.2f} +/- {hz['published_times_1954_to_1985']['error']} min (40/40 drawn 1954 to 1985 positions) and {hz['published_times_1950_to_1952']['median_time_error_min']:+.2f} +/- {hz['published_times_1950_to_1952']['error']} min (50/60 usable 1950 to 1952 positions).
- *Comets (qualifying direct links only):* On Qingdao, **{qd_com['positions']}** qualifying direct fast comet midpoints (on 10 plates; `Ha16` contributes twice) match `START_O` with median Horizons residual **{qd_com['median_time_error_min']:+.3f} min** (two Kohoutek lines on `73f-004` and `73f-008` at `-10.00` and `-24.50 min` do not match directly and are excluded from this direct count). On Beijing station `324` (Shaho), the **3** `62P` plates (`DA33`, `DA35`, `DA39`) give `{bj_indiv_str}` from `data/horizons_places.csv` (median `{bj_com['median_time_error_min']:+.2f} min`; unrounded Horizons `+4.45, -2.93, +2.96 min`, median `+2.96 min`).

**Shutter timing from pixels** (figure 7, `outputs/shutter_from_pixels.csv`). Along each known asteroid track, pixel brightness directly shows when the shutter was open. On the {len(c09)} blind test scans of telescope 09 (`SN3474` is development material and excluded from the test count), best midpoints lie at {listed(f"{x['middle_after_START_O_min']:+}" for x in c09)} min from `START_O`, with `ln L(middle - start)` of {listed(f"{x['ln_l_middle_minus_start']:.0f}" for x in c09)} (note `ln L` is a profile contrast, not a calibrated global detection significance). On the 3 short test scans (`SN0595`, `SN1034`, `SN3096`), the 10m second exposure appears directly (`+50, +44, +21`). On telescope 11, summed `ln L(middle - start)` is {sum(before):+.1f} on {len(before)} scans before 1957 and {sum(after):+.1f} on {len(after)} scans after. Two frozen limits were missed: `SN2339` sits at `+6 min` (> 5 min limit, keeping {f0(n['plates_with_a_position_on_a_second_exposure']['of_these_without_another_proof'])} second-exposure-only plates at `by its series, plate agrees`), and `T2249` has a side-path score of `24.1` exceeding its on-path score of `17.8` (10 of 11 test scans beat all 4 side paths).

**Telescope 10, best minute (`outputs/best_minute_on_scans.csv`):** After `N604`, {bm['N after the change']['plates']} plates give fraction {bm['N after the change']['fraction']} +/- {bm['N after the change']['error']} (0 = middle, 1 = start), vs {bm['N before the change']['fraction']} +/- {bm['N before the change']['error']} (1 plate) and {bm['T before the change']['fraction']} +/- {bm['T before the change']['error']} (3 plates) before the change.

**Plates without a published position of their own:** Using exact integer-second comparisons on telescope 09 double-tube pairs with different exposures, **{o['two_tubes_of_telescope_09']['middle']}** pairs share their middle, **{o['two_tubes_of_telescope_09']['start']}** share their start, and **{o['two_tubes_of_telescope_09']['neither']}** neither. Among {ov['all']['pairs']} consecutive different-field pairs within 100 min, **{ov['all']['overlap_if_start']}** physically overlap as starts vs **{ov['all']['overlap_if_middle']}** as middles. Differential refraction likewise shows consistent offsets between plates with and without published positions:

{grid(['Telescope', 'Refraction - START_O (with position)', 'Plates without position', 'Difference', 'Expected diff if others held start', 'Formal exclusion'], [[t[-2:], f"{r['refraction_minus_START_O_min']:+.1f} +/- {r['error']} ({r['plates_with_a_position']})", f"{r['refraction_minus_START_O_of_the_others_min']:+.1f} +/- {r['error_of_the_others']} ({f0(r['other_plates'])})", f"{r['difference_min']:+.1f} +/- {r['error_of_the_difference']} min", f"{r['difference_if_the_others_held_the_start_min']:+.1f} min", f"{r['start_excluded_by_sigma']} sigma"] for t, r in cp.items()])}

**3. Blind asteroid searches on scans (`outputs/asteroid_test.csv`).** We searched {sum(x['tested'] for x in a.values() if isinstance(x, dict) and 'tested' in x)} scans: 23 ordinary Beijing scans, 6 Purple Mountain controls, and 4 targeted identity scans. On the 23 ordinary BJ and 6 ZT scans, the search window is 2 years shifted randomly around the recorded date; on the 4 targeted identity scans (Amendment 6), the search window used a star-year prior (so `DA4138`, `DA2093`, and `SD1454` have recorded times outside the search window and are explicitly marked **untested** at the recorded time rather than zero-match controls). The scoring rule follows Color Blind Date++ (Bloom 2026), implemented independently.

On the 23 ordinary BJ scans, {q['found']} report a best night, {q['good']} lie within 20 min of the pretest midpoint ({q['good'] - 2} independent after excluding shift calibrators `SD2776`/`SD2777`), and 0 match the recorded time as UT. On `DA3718`, the search recovers 14 May (`+1,442.5 min` from the 13 May pretest target): the prospective miss is retained in `found_minus_pretest_min`, separate from the final post-scan table value (`final_table_middle_ut`). All {a['drawn, Purple Mountain']['reported']} Purple Mountain controls recover the recorded midpoint. Because multiple scans can contain the same asteroid (e.g., 674 Rachele appears 8 times) and non-reporting scans can still contain matches, we report **object-scan matches**, **distinct bodies**, and **scans with matches** separately:

{grid(['Ordinary BJ 23-scan comparison', 'Scans', 'Object-scan matches', 'Distinct bodies', 'Scans with matches'], ast_rows)}

Even after excluding the entire fitted 2/3 June 1986 night (all 4 scans) and evaluating exact timestamps, **48 object-scan matches of 41 distinct bodies on 14 scans** appear at the proposed epochs versus **0** at the recorded times read as UT.

**4. Pulsating stars (RR Lyrae, figure 5, `outputs/pulsating_stars_curve.csv`).** Using Gaia DR3 periods and epochs on released B-band photometry across the full `-720` to `+720` min grid (289 five-minute steps):

- **Beijing (206 stars, 6,645 points, 1,514 plates):** grid maximum at **-500 min** (conditional local likelihood-weighted mean `{ph['Xinglong']['best_shift_min']:g} +/- {ph['Xinglong']['error_min']} min`), model likelihood contrast `{ph['Xinglong']['ln_l_over_universal_time']:g}` over UT (`1.996` over `-480 min`; a secondary feature at `+265 min` reaches `+54.6` vs `+125.5` above the curve mean). We treat `+205.0` as a model likelihood contrast rather than a calibrated global Gaussian sigma.
- **Purple Mountain (97 stars, 1,267 points, 997 plates):** grid maximum at **+25 min** (local mean `{ph['Purple Mountain']['best_shift_min']:+g} +/- {ph['Purple Mountain']['error_min']} min`), `{ph['Purple Mountain']['ln_l_over_beijing_time']:g}` over BT (missed the 20 min and 50 log-unit predictions).
- **Multi-observatory overlap ({pub['stars']} stars, {pub['points']} points):** applying corrected BT starts and ZT midpoints improves the joint fit by `{pub['sum_of_ln_l_corrected_minus_published']:g}` in ln L, improving **{pub['stars_for_which_the_corrected_times_are_better']} of {pub['stars']}** stars ({pub['of_these_for_the_corrected_times']} of {pub['stars_with_a_clear_answer']} with `|delta ln L| > 2`).

**5. After-midnight envelopes.** Of {mn['envelopes_drawn']} drawn post-midnight Xinglong envelopes, {late_timed} have a readable hour: {late0} match the archive hour literally and {late1} (summer 1986) show that hour plus 1 hour of summer time, confirming civil clock recording after midnight.

## Smaller faults with causes of their own

**{wrong} suspect records of other plates** (`outputs/records_of_other_plates.csv`; **{rec_meta['supplying_replacement_start_ut']} of {wrong}** supply a replacement `start_ut`, organized by evidence tier rather than claiming 24 uniform whole-record transfers):

- *Crossed star-motion epoch pairs ({rec_meta['by_kind']['exchanged, seen in the star motions']} plates, 4 pairs):* `DA2093`/`DA4138` (TT Ari, 1979/1985; blind asteroid search on `DA4138` recovers 4 asteroids at 1979-10-29 16:44:41 UT, `+0.7 min` from the `DA2093` prediction, while its recorded 1985 night is outside the A6 window), the two `SD2891` files (1987/1990), and Shanghai pairs `G56018`/`G59038` and `56051`/`G57035` (Shanghai epochs support transposition, while their hours stay open).
- *Copied metadata / duplicate records ({rec_meta['by_kind']['copied']} plates):* `SD1454` to `SD1457` are exact metadata copies of `SD1854` to `SD1857` (strong field, star-year ~1982.3, refraction, and envelope support). `SD1458` shares the 1983-06-06 night and 1982.4 star epoch but has no envelope image and no `SD1858` counterpart in the archive, so its donor label is an extrapolation and no replacement time is assigned. `BJ8104DA2923001` carries FITS header `CD_PLA = DA2993` and mismatches its field/object (`M3` on envelope vs `NGC 6633`); identical metadata also appears on `DA2992` with no separate `DA2993` key, so the exact copy path is not proven even though the envelope yields the replacement time.
- *Reciprocal colour/emulsion pairs ({rec_meta['by_kind']['exchanged, seen in the star colours']} plates, 5 pairs):* `SD629`/`SD630`, `SD875`/`SD876`, `SD877`/`SD878`, `SD2854`/`SD2855`, plus the explicitly exceptional pair `SD1642`/`BJ8204DA1643001` (repaired FITS plate `SD1643`, outside the standard telescope rule). Time exchange is supported by refraction on `SD877`/`SD878` (summed chi2 `90.8 -> 3.5`) and `SD1642`/`SD1643` (`46.9 -> 1.1`). The other three pairs remain colour/emulsion discrepancies with unresolved timing.

**Two nights and 15 single plates with anomalous effective colour response** (`outputs/filters_checked.csv`, figure 6). Across {f0(f['plates_with_a_class_and_a_colour_term'])} Xinglong 60/90 cm plates with a class and colour term, 50 of 52 whole-plate outliers pass the four-quarter consistency check (13 overlap the suspect-record table above, leaving 22 in two runs and {f['groups']['single plate']['plates']} single plates). On 21/22 January 1983 ({s83['plates']} plates, 22:50 to 02:59, `k = 0.58..0.66`, all 4 quarters `< 0.69`; 14/14 comparison plates on neighboring dates on both sides pass) and 11/12 September 1980 ({s80['plates']} plates, 23:05 to 02:19, `k = 0.65..0.73`, all 4 quarters `< 0.75`; 4/4 **preceding** comparison plates pass, with no following controls on that night), plates recorded as blue (`GG13` + `103a-O`, central 90% `1.01..1.39`, envelopes matching archive) show intermediate effective colour response across all four quarters. Star colours establish anomalous effective passband/response but cannot uniquely distinguish a misloaded filter, emulsion box, processing, or calibration change.

**Special dates and smaller groups:**

- 2 June 1986 ({st[bj_obs]['Beijing time, hour taken off by mistake']} BJ plates): summer-time 1-hour subtraction disagrees with the sky; `SD2776` and `SD2777` set a measured shift of `{n['night_of_2_June_1986']['shift_from_asteroids_min']:+} min` (net `-432.5 min`), checked independently by `SD2783`/`SD2784` (`-0.2` and `+1.6 min`) and refraction (`+48.2 +/- 6.0 min`); the 12.5-minute residual from 60 min remains unexplained.
- 3 May 1986 ({st[bj_obs]['Beijing time, read as UT although 12 hours too large']} BJ plates): 15h written for 3h at night, converted as UT into BT (-240 min net, confirmed by refraction on 3 scans).
- November 1990 ({st['Shanghai (Sheshan)']['sidereal time minus 8 hours']} Shanghai plates): 8 hours subtracted from sidereal time.
- {sum(bool(p['days']) for p in P)} machine-readable date shifts in `date_moved_days` (29 by plate-number order marked `only likely`, 8 by twins, 3 by envelope, 1 by asteroid recovery, and 1 on `BJ8603SD2800001` with `date_moved_days = -1`, `date_basis = summer time crossed midnight`, applied once so `SD2800` round-trips directly from clock and calendar columns).
- `ZT5711T1930001` (`T1930`, `1959-12-21`, `(598)Octavia / (171)Ophelia`): verified against JPL Horizons (`receipts/t1930_horizons_check.csv`) at `{t19_sep['ZT5711T1930001_(171)']:.2f}` and `{t19_sep['ZT5711T1930001_(598)']:.2f} deg` from header centre `(160.608, -6.490)` vs `3.894 deg` max SIP field corner bound (contrasting with `ZT5911T1930001` at `{t19_sep['ZT5911T1930001_(171)']:.2f}` and `{t19_sep['ZT5911T1930001_(598)']:.2f} deg`). Its time was already withheld as impossible; revision 3 flags `identity_status = target_field_mismatch` without asserting a swap, new date, or 25th proven transfer.
- `sn255` (`ZT6511SN255001`): archive says 1 April 1965 (field 16 deg below horizon), envelope says `1 VI` (June, accepted by refraction).
- {len(open_years)} plates with unexplained star-motion epoch discrepancies (`{', '.join(b['p']['plate'] for b in open_years)}`).

**Swapped colour columns in the `.out` star lists.** Archive `.out` star lists use Gaia DR2 astrometry (reference epoch `2015.5`). Comparing {len(T.read('gaia_colour_columns.csv', 'receipts'))} stars from `BJ8203SD1460001` against live Gaia DR3 via VizieR `I/355` (`receipts/gaia_colour_columns.csv`) as an external cross-check shows median `|archive phot_r_mean_mag - Gaia DR3 BP| = 0.021 mag` and `|archive phot_b_mean_mag - Gaia DR3 RP| = 0.010 mag`, versus `0.821` and `0.790 mag` under the literal column names, demonstrating that `phot_r_mean_mag` and `phot_b_mean_mag` are swapped (while real DR2-to-DR3 inter-release differences remain, e.g. `G = 12.5335` vs `12.7528` on source `627840621431774080`).

## What does not fit

Our audit ledger (`RED_TEAM_AUDIT.md`) records {len(n['predictions'])} frozen entries: **{sum(p['result'] == 'held' for p in n['predictions'])} held, {len(miss)} missed, {sum(p['result'] == 'not tested' for p in n['predictions'])} not tested** (separating prospective tests, mixed/post-hoc rules, and questions; dependent tests preclude a binomial success rate). Key misses and caveats:

- **`DA1885` false dating:** passed the blind search rule on 1 asteroid (`476 Hedwig`, 312 days off). Single-asteroid reports are unsafe; we rest no claim on a single asteroid.
- **Purple Mountain refraction:** deciding acceptance is {100 * v['Purple Mountain']['accept'] / v['Purple Mountain']['deciding']:.1f}% (below 95%); {st['Purple Mountain']['refraction contradicts the clock of the telescope, open']} contradicting plates remain open.
- **Telescope 10 (`N`) and early `T` refraction:** both `N` groups have formal errors exceeding `0.20` before rounding (`0.92 +/- 0.201` early, `0.76 +/- 0.202` late), and early `T` overshoots `1.0` (`1.61 +/- 0.16`); published positions and pixels, not refraction alone, decide those transitions (figure 2).
- **Merged-spot failure & polarity bug:** Amendment 9's initial spot-based trail test failed (`6a` missed at 3/4, `6b` missed at 4/11 short and 0/0 untested long), and a light/dark polarity bug affected the initial pixel cut before `strips.py` was fixed and re-run on new scans.
- **Pixel shutter exceptions:** `SN2339` (`+6 min` > 5 min limit) and `T2249` (side score `24.1` > on-path `17.8`).
- **Telescope 10/11 MPC residuals (-1.23 to -2.20 min)** exceed the 1-min prediction, and Purple Mountain RR Lyrae (`+27.6 +/- 23.6 min`, `+48.7` over BT) missed both the 20-min and 50-log-unit thresholds.

## What we do not claim

- Not every line of `outputs/plates_checked.csv` is individually proven; {f0(q['series'])} batch rows rest on series-level assignment alone and {f0(q['agree'])} on series plus plate agreement.
- For {f0(q['n_clock'])} unlabelled-clock rows, the archive omits `TIMESYS` rather than writing a false label.
- About 3.7% of post-midnight plates may carry the evening date ({mn['date_of_the_evening']}/{mn['envelopes_drawn']} envelopes, exact 95% CI {mn['per_cent_95'][0]}% to {mn['per_cent_95'][1]}%); {f0(mn['night_not_checked'])} such plates are flagged unchecked in `date_basis` and `date_evidence`.
- {f0(part['not_in_the_batch']['no_clock_decided'])} timed plates have no decided clock, {part['not_in_the_batch']['event_open_start_or_middle_undecided']} have open start/middle semantics, and {n['middle_stored_as_start_duration_unknown']} UT midpoints lack a parsed exposure duration.
- Published MPC positions are accurate; the convention fault sits in the digitized plate archive and its photometric derivative.
- Protocol 6's colour rule was frozen after inspecting ~7,700 colour terms (the 4-quarter check, surrounding controls, envelopes, and {fresh} reserved plates came after).
- `code/second_count.py` is an independent internal re-count in this bundle, not an external replication.

## What it is good for

Before: searching for a moving body or transient on a Beijing plate at `START_O` looks 8 hours off; folding multi-observatory light curves (as in the archive's own worked example) mixes two clocks and two exposure events. At Purple Mountain, an asteroid moves **{moved['median_arcsec_by_association']} arcsec** (median) and **{moved['p90_arcsec_by_association']} arcsec** (~18 arcsec, 90th percentile) in half an exposure across {f0(moved['associations'])} qualifying associations (**{moved['median_arcsec_by_unique_mpc_line']}** and **{moved['p90_arcsec_by_unique_mpc_line']} arcsec** weighted once per {f0(moved['unique_mpc_lines'])} unique MPC line), far larger than the archive's 0.3 to 1.0 arcsec astrometry. After: `outputs/plates_checked.csv` provides {f0(cov['populated_recorded_instant_ut'])} clock-converted recorded instants, {f0(cov['usable_start_ut'])} usable UT starts, and {f0(cov['usable_middle_ut'])} usable UT midpoints with explicit orthogonal evidence columns and zero silent fabrication on open events or missing durations.

**Why we propose S (with A fallback):** These {f0(n['records'])} plates are the entire public star-list and photometric plate release of China-VO (`10.12149/100742` & `10.12149/103032`). The time-convention fault directly changes moving-object recovery (`48` exact matches of `41` distinct bodies on `14` independent scans excluding the entire 2/3 June 1986 night vs `0` at recorded UT), improves `26/29` shared RR Lyrae light curves, and affects all 8 points of the official worked example. What argues against S: {f0(q['n_clock'])} plates omit the clock rather than misnaming it, {f0(q['series'])} rely on series assignment alone, and no external team or archive operator has yet deployed the repair.

**Smallest archive-side repair:** Populate `TIMESYS` explicitly, record exposure midpoint vs start unambiguously for Purple Mountain (`09`, `10` from `N604`, `11` from 2 April 1957) and Qingdao comet series, fix the `phot_r_mean_mag`/`phot_b_mean_mag` header swap in `.out` star lists, reconcile the `BJ8703SD2899001` vs `BJ87003SD2899001` filename alias, and fix CSV header-extraction workflows so comma-bearing `CD_PLA`/`OBJECT`/`EXP_O`/`FILTER_O` FITS cards are not column-shifted (the primary FITS cards themselves already hold the unshifted values).

## Thanks and sources

- The observers, Shanghai Astronomical Observatory (SHAO), Sheshan Plate Archive, and the National Astronomical Data Center (China-VO / NADC) for digitizing and publicly releasing the plates, star lists, photometry, and envelope scans: Shang et al. (2024, RAA 24, 055010, `arXiv:2403.09094`), **Ma et al.** (`arXiv:2507.10270`, single-exposure photometric calibration and catalogues), Yu et al. (2025, `arXiv:2510.08643`), and Xu et al. (`arXiv:2604.04714`, astrometric registration).
- Joshua S. Bloom (`Color Blind Date++`, https://github.com/profjsb/blinddate) for the hunt and moving-object plate-dating framework, building on earlier image-dating work including Barron et al. All code in this bundle was written independently; no file was copied.
- Minor Planet Center (MPC) for published historical observations (separate from orbital ephemerides), JPL Horizons for topocentric ephemerides (including station `324` Shaho), ESA/Gaia and DPAC (Gaia DR2 astrometric reference epoch `2015.5` in the archive star lists, separate from Gaia DR3 comparison photometry and RR Lyrae parameters), VizieR (`I/355`), and MAST. None of these data providers has reviewed or endorsed the repairs proposed here.

## Files

`README.md` explains offline verification, `COLUMNS.md` documents every table and column, `RED_TEAM_AUDIT.md` holds objections, Protocol 3 yearly and unified delimited numbered-OBJECT results, Revision 2 through 4 repairs, and the 72-row prediction ledger, and `GATE_V0_REPORT.md` documents the live novelty screen.
"""


def T_name(p):
    if p['site'] == 'BJ':
        return 'Beijing (pre-1968 site uncertain)' if p['date'] < '1968-01-01' else 'Beijing (Xinglong)'
    return {'ZT': 'Purple Mountain', 'SH': 'Shanghai (Sheshan)', 'YN': 'Yunnan', 'QD': 'Qingdao'}[p['site']]


def image(name):
    import image_test
    return {r['filename']: r for r in image_test.results()}[name]


INFO = {}


def readme(n, P):
    cov = n['coverage']
    part = n['partition_exact']
    return f"""# Clocks of the Chinese plate archive (Revision 4)

{f0(part['batch_count'])} plates of the archive "Digitized Data of China Astronomical Plates" ({DOI}, full {f0(n['records'])}-plate public census) have a `START_O` time that is not the start of the exposure in universal time, and nothing in the archive says so. This folder holds the repaired table, orthogonal evidence flags, receipts (including the `SD2899` 12,114-source crosswalk and `T1930` Horizons field check), and offline verification programs. Read `REPORT.md` first.

**The table you want** is `outputs/plates_checked.csv`: one line per plate with `recorded_instant_ut` ({f0(cov['populated_recorded_instant_ut'])} decided clocks), physical `start_ut` ({f0(cov['usable_start_ut'])} usable), physical `middle_ut` ({f0(cov['usable_middle_ut'])} usable), and explicit orthogonal evidence columns (`clock_evidence`, `event_evidence`, `date_evidence`, `duration_status`, `identity_status`). Open-event rows leave disputed physical instants blank (listing rival hypotheses), and unknown-duration UT midpoints retain `middle_ut` while leaving `start_ut` blank.

## How to check this folder

Python 3.10 or newer with numpy and scipy. No network is needed.

    python -I -B verify_offline.py --pin SHA256_OF_SHA256SUMS.txt

The pin comes from whoever gave you this folder, by another channel. Without `--pin`, the script proves internal consistency only, not custody or origin. The verifier checks `SHA256SUMS.txt`, copies the verified files from memory to a private temporary directory, re-verifies the snapshot, and runs `code/checks.py` with single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`). That validates all table schemas, cross-table joins (checking all 15,811 MPC associations), physical output invariants and round-trips, plants damaged copies and semantic violations, repeats measurements on {len(LISTS())} star lists, replays all {sum(x['tested'] for x in n['asteroid_test'].values() if isinstance(x, dict) and 'tested' in x)} blind asteroid searches, rebuilds all tables, figures, and texts byte-for-byte, runs `code/second_count.py` with matched definitions and discordant-key reporting, and verifies all frozen `protocol/*.sha256` digests.

## What can be repeated here and what cannot

- Repeated in full: every table in `outputs/` (including `outputs/protocol3_by_year.csv`), every figure in `figures/`, every document, all 33 blind asteroid searches from saved spot/ephemeris arrays, and the pixel shutter test from `data/strips.npz`.
- Repeated on a sample: shear, star-motion epoch, and colour term on {len(LISTS())} saved star lists (`data/star_lists/`). Full `.out` star lists across the archive total ~60 GB; `data/squeeze.csv` and `data/star_years.csv` record every star-list SHA-256.
- Not repeatable offline here: handwritten envelope readings (`data/envelopes.csv` records every JPEG SHA-256), upstream FITS scanning/extraction (`receipts/header_normalization_log.csv` logs all 1,158 live FITS primary header reconciliations), strip cutting (`provenance_code/`), and live Gate V0 queries (`receipts/pages.csv` & `receipts/searches.csv`). The offline verifier checks internal consistency and contradictions on these inputs, not upstream acquisition.
- Informational fields unused by core calculations: `rms_arcsec` in `data/squeeze.csv`, `g_mag`, `plates_xinglong` and `plates_purple_mountain` in `data/pulsating/stars.csv`, `horizons_target`, and free-text remarks in `receipts/searches.csv`.

## Folders

`data/` frozen inputs, `code/` pipeline and verifier modules, `outputs/` derived tables and `numbers.json`, `figures/` seven plain SVGs, `protocol/` frozen rules and digests (unchanged from revision 1), `receipts/` live Gate V0, Gaia colour swap, user-guide FITS extraction, inventory reconciliation, and FITS header normalization receipts, `provenance_code/` upstream acquisition scripts.

Archive data: China-VO / National Astronomical Data Center / SHAO. Text and tables of this folder: CC BY 4.0. Programs: MIT.
"""


def LISTS():
    d = os.path.join(os.path.dirname(HERE), 'data', 'star_lists')
    return [x for x in os.listdir(d) if x.endswith('.npz')]


def redteam(n, P):
    q = facts(n, P)
    cp, ex = n['middle_on_plates_without_a_position_of_their_own'], n['start_or_middle_from_published_positions']['second_exposures_on_telescope_09']
    lab = n['plates_with_a_label']
    st = lab['ST']
    fresh = [p['found'] for p in n['predictions'] if p['protocol'] == '6, 5'][0].split()[-1]
    p3 = n['protocol3_by_year_summary']
    p3_num = p3['numbered_object_check']
    p3_raw = p3_num['raw_parenthesized_tokens']
    p3_mp = p3_num['confirmed_minor_planet_target']
    p3_na = p3_num['non_asteroid_field_annotation']
    p3_amb = p3_num['ambiguous_parenthesized_token']
    rel_s = n['photometric_release']['exact_filename_stem_join']
    rel_e = n['photometric_release']['exposure_level_join_with_demonstrated_sd2899_alias']
    p3_census_rows = [
        ['All raw parenthesized integers', f0(p3_raw['plates']), f0(p3_raw['pairs']), f0(p3_raw['mpc_linked_plates']), f0(p3_raw['mpc_linked_pairs']), f0(p3_raw['fully_linked_plates']), f0(p3_raw['partial_plates']), f0(p3_raw['wholly_unlinked_plates']), f"{f0(p3_raw['unlinked_pairs_total'])} ({f0(p3_raw['unlinked_pairs_on_partial_plates'])} + {f0(p3_raw['unlinked_pairs_on_wholly_unlinked_plates'])})"],
        ['Confirmed minor-planet target', f0(p3_mp['plates']), f0(p3_mp['pairs']), f0(p3_mp['mpc_linked_plates']), f0(p3_mp['mpc_linked_pairs']), f0(p3_mp['fully_linked_plates']), f0(p3_mp['partial_plates']), f0(p3_mp['wholly_unlinked_plates']), f"{f0(p3_mp['unlinked_pairs_total'])} ({f0(p3_mp['unlinked_pairs_on_partial_plates'])} + {f0(p3_mp['unlinked_pairs_on_wholly_unlinked_plates'])})"],
        ['Non-asteroid field annotation', f0(p3_na['plates']), f0(p3_na['pairs']), f0(p3_na['mpc_linked_plates']), f0(p3_na['mpc_linked_pairs']), f0(p3_na['fully_linked_plates']), f0(p3_na['partial_plates']), f0(p3_na['wholly_unlinked_plates']), f"{f0(p3_na['unlinked_pairs_total'])} ({f0(p3_na['unlinked_pairs_on_partial_plates'])} + {f0(p3_na['unlinked_pairs_on_wholly_unlinked_plates'])})"],
        ['Ambiguous parenthesized token', f0(p3_amb['plates']), f0(p3_amb['pairs']), f0(p3_amb['mpc_linked_plates']), f0(p3_amb['mpc_linked_pairs']), f0(p3_amb['fully_linked_plates']), f0(p3_amb['partial_plates']), f0(p3_amb['wholly_unlinked_plates']), f"{f0(p3_amb['unlinked_pairs_total'])} ({f0(p3_amb['unlinked_pairs_on_partial_plates'])} + {f0(p3_amb['unlinked_pairs_on_wholly_unlinked_plates'])})"],
    ]
    p3_rows = [
        [r['telescope'], r['year'], f"{r['plates_A_middle']}:{r['plates_B_start']}", f"{r['associations_A_middle']}:{r['associations_B_start']}",
         r['qualifying_residuals_A'], f"{r['median_time_error_A_min']} +/- {r['error_A_min']}" if r['median_time_error_A_min'] else '-',
         r['passes_10to1_by_plate'], r['passes_10to1_by_assoc'], r['status']]
        for r in published.by_year(P)
    ]
    rows = [
        ['The archive never says that the times are universal time, so nothing is wrong.', f"For {f0(q['n_mid'])} plates (+ {n['middle_stored_as_start_duration_unknown']} unknown-duration midpoints) the header comment itself is contradicted: `START_O` is the midpoint, not the beginning. For the other {f0(q['n_clock'])} plates the archive omits `TIMESYS`. We count both apart, and the archive's own worked example and photometric release mix both regimes on one time axis."],
        ['The refraction clock was invented here; maybe it always outputs Beijing time.', f"The exact same routine yields universal time on Purple Mountain and sidereal time on Shanghai S and 1.56 m series. On {sum(st.values())} usable Shanghai plates labelled `(ST)` by the archive itself, refraction agrees uniquely on {st['agrees, all other clocks fail']}, agrees with an alternative on {st['agrees, another one possible']}, and disagrees without a single alternative on {st.get('disagrees, no single other clock', 0)}."],
        ['Most plates are assigned by series rather than proven individually.', f"Yes: {f0(q['agree'] + q['series'])} of {f0(n['wrong_without_a_label'])} batch rows (`{f0(q['agree'])}` with plate agreement, `{f0(q['series'])}` series-only). Orthogonal columns `clock_evidence` and `event_evidence` separate per-plate proof from series assignment explicitly, and we do not claim {f0(n['wrong_without_a_label'])} individually proven timestamps."],
        ['The published MPC positions could have been computed from the same wrong times.', 'Then the asteroids would not match independent orbits. Our orbits and JPL Horizons recover the published times within ~2 min (against 10 to 15 min half-exposures), and the pixel shutter profiles show the shutter open around `START_O` (figure 7).'],
        ['Matching thousands of MPC positions with plates produces chance hits.', f"Shifting the clock by -31, -17, +23, or +41 min leaves at most {', '.join(str(v) for v in n['start_or_middle_from_published_positions']['most_chance_plates_with_the_clock_moved'].values())} midpoint plates on telescopes 09, 10, and 11, versus {n['start_or_middle_from_published_positions']['09']['START_is_middle']['plates']}, {n['start_or_middle_from_published_positions']['10']['START_is_middle']['plates']}, and {f0(n['start_or_middle_from_published_positions']['11']['START_is_middle']['plates'])}. Note these controls are conditional on the supplied candidate association windows."],
        ['Most published times of telescope 09 fit neither START_O nor START_O + E/2.', f"True: they belong to a 10m trailing mark opened 20m after the shorter tube closed. Under the midpoint hypothesis {f0(ex['START_O_is_the_middle']['positions'])} distinct MPC lines on {f0(ex['START_O_is_the_middle']['plates'])} plates fit this schedule versus {ex['START_O_is_the_start']['positions']} under the start hypothesis. The schedule was formulated retrospectively and then confirmed in pixels on drawn short scans (figure 7)."],
        ['The asteroid test used hand-picked plates or inflated object counts.', 'One group was targeted by date and one by star-motion epoch (A6, using a star-year prior rather than a recorded-date window); the remaining 15 BJ and 6 ZT scans were drawn by filename SHA-256 (`data/image_test/draw.csv`, including excluded `SD1890` and `SD306`). `REPORT.md` distinguishes object-scan matches (66) from distinct bodies (45) and scans with matches (18), and shows 48 exact matches of 41 distinct bodies on 14 scans after excluding the entire fitted 2/3 June 1986 night.'],
        ['DA1885 gave a false blind date.', 'Yes: 1 asteroid (`476 Hedwig`) passed the rule 312 days off. We preserve the miss and rest no claim on any single-asteroid report.'],
        ['Pre-1968 Beijing plates were not taken at Xinglong.', 'Correct: Xinglong (`327`) opened in 1968, and `62P` (`DA33`, `DA35`, `DA39`) carries MPC code `324` (Peking, Shaho). Revision 2 recomputes `62P` at station `324`, flags all 216 pre-1968 BJ rows in `site_note`, and reports site/pressure sensitivity (`15` only-BT vs `10` only-UT across all 3 scenarios).'],
        ['The filter rule was frozen after inspecting ~7,700 colour terms.', f'Yes, disclosed in Protocol 6. Prospective post-freeze checks are the 4-quarter uniformity test, neighboring controls (Jan both sides, Sep preceding only), envelope readings, refraction of exchanged pairs, and {fresh} reserved plates (0 flagged). We claim anomalous effective colour response, not a uniquely proven emulsion/filter cause.'],
        ['Protocol timestamps come from one local machine.', 'True. Local `.sha256` files prove internal consistency against the stored protocol text, not an independent external timestamp; we label each ledger row by design (`prospective`, `mixed / post-hoc rule`, or `question`).'],
    ]
    pr = [[p['protocol'], p['design'], p['prediction'].replace('|', '/'), p['found'].replace('|', '/'), p['result']] for p in n['predictions']]
    return f"""# Red team audit

We tried to break our own result. What broke is documented here and in `REPORT.md` under "What does not fit".

## Objections

{grid(['Objection', 'Answer'], rows)}

## Revision 4 repairs (addressing ASTRA_R3 Section 10 bounded conditions)

1. **Unified zero-loss numbered-`OBJECT` census & zero hardcoded counts:** Replaced the v3 separator regex (which dropped genuine targets following letters, `)`, `?`, or `[`, omitting 218 linked pairs including `asteroid Eros(433)`, `(111)` & `(167)` on `T872`, `(1097)` on `N78`, and `(269)/(1425)/(885)/(1148)` on `SN1577`) with a single unified `(filename, number)` classifier (`code/build.py:classify_numbered_object_tokens`) partitioning all `{f0(p3_raw['plates'])}` raw plates (`{f0(p3_raw['pairs'])}` pairs) into `{f0(p3_mp['plates'])}` confirmed minor-planet target plates (`{f0(p3_mp['pairs'])}` pairs; `{f0(p3_mp['mpc_linked_plates'])}` linked plates / `{f0(p3_mp['mpc_linked_pairs'])}` linked pairs; `{p3_num['linked_pairs_omitted_by_classification']}` linked pairs omitted), `{f0(p3_na['plates'])}` non-asteroid field annotations (`Coma Galaxies ClusTir(1)`, `PN(N)`, `Z Cam(22)`, `Degree1 (N)`, etc.; `0` linked), and `{f0(p3_amb['plates'])}` ambiguous parenthesized tokens (`Purple(1)`, `track SN16503(001)`, bare non-ZT `(N)`; `0` linked). Removed all hardcoded numbered-target numbers from `code/make_docs.py` so every summary, table, `VERDICT.json`, and `outputs/numbers.json` derive from the exact same computed dictionary, and added all 4 positive controls, 1 negative control (`DA2194`), zero-omission check, and summary-vs-detail parity check in `code/checks.py`.
2. **`SD2899` documentation completeness:** Added the literal filenames `BJ8703SD2899001-B.fits` and `BJ87003SD2899001.out` and BOTH numeric join totals (exact filename-stem join `{f0(rel_s['common_with_15696_image_inventory'])}` common / `{f0(rel_s['in_repaired_batch'])}` in batch; exposure-level alias join `{f0(rel_e['common_exposures'])}` common / `{f0(rel_e['in_repaired_batch'])}` in batch) directly into `receipts/inventory_reconciliation.csv`, `receipts/sd2899_source_crosswalk.csv`, and `COLUMNS.md`.
3. **Refreshed live Gate V0 (`29 December 2026 UTC`) & dual drained cold replays:** Re-fetched all 24 pages (`10/10` SkyDex hunt entries, `llms.txt`, open & recent PRs; `0` competing reports) and re-verified under new Revision 4 pins while leaving `v1`, `v2`, and `v3` untouched.

## Revision 3 repairs (addressing ASTRA_R2 Section 8 conditions)

1. **`SD2899` source-level crosswalk (`receipts/sd2899_source_crosswalk.csv`):** Verified `{f0(rel_e['alias_matched_sources'])}/{f0(rel_e['alias_matched_sources'])}` identical Gaia DR2 IDs and `(RA, Dec, X, Y, mag)` rows between photometric `BJ8703SD2899001-B.fits` and image `BJ87003SD2899001.out`. Both literal filenames and the failed short-key FITS fetch remain preserved, and `VERDICT.json`, `REPORT.md`, `COLUMNS.md`, `receipts/inventory_reconciliation.csv`, and `receipts/sd2899_source_crosswalk.csv` report BOTH exact filename-stem (`{f0(rel_s['common_with_15696_image_inventory'])}` common, `{rel_s['image_only_without_photometry']}` image-only, `1` photometry-only, `{f0(rel_s['in_repaired_batch'])}` in batch) and exposure-level (`{f0(rel_e['common_exposures'])}` common, `{rel_e['image_only_without_photometry']}` image-only, `0` photometry-only, `{f0(rel_e['in_repaired_batch'])}` in batch, counted once, no global zero-stripping rule) join units side by side.
2. **Delimited Protocol 3 numbered-`OBJECT` test & `ZT5711T1930001` flag (`receipts/t1930_horizons_check.csv`):** Separated `{f0(p3_mp['plates'])}` confirmed minor-planet target plates (`{f0(p3_mp['pairs'])}` pairs) from `{f0(p3_na['plates'])}` non-asteroid field annotation plates and `{f0(p3_amb['plates'])}` ambiguous parenthesized tokens (refined to zero lost links in Revision 4 above), marked the full all-plate Protocol 3 field test explicitly `{p3_num['full_protocol3_field_test_status']}` (`{f0(p3_mp['mpc_linked_plates'])}` MPC-linked plates / `{f0(p3_mp['mpc_linked_pairs'])}` linked pairs, max O-C `{p3_raw['max_oc_deg']:.6f} deg`, leaving `{f0(p3_mp['partial_plates'])}` partial plates with `{f0(p3_mp['unlinked_pairs_on_partial_plates'])}` untested pairs and `{f0(p3_mp['wholly_unlinked_plates'])}` wholly unlinked confirmed minor-planet plates with `{f0(p3_mp['unlinked_pairs_on_wholly_unlinked_plates'])}` untested pairs), and verified + flagged **`ZT5711T1930001`** (`(171) Ophelia` `{p3_num['verified_horizons_field_exception']['separations_deg']['ZT5711T1930001_(171)']:.2f} deg` & `(598) Octavia` `{p3_num['verified_horizons_field_exception']['separations_deg']['ZT5711T1930001_(598)']:.2f} deg` vs `3.894 deg` bound, contrasting with `ZT5911T1930001` at `{p3_num['verified_horizons_field_exception']['separations_deg']['ZT5911T1930001_(171)']:.2f}` & `{p3_num['verified_horizons_field_exception']['separations_deg']['ZT5911T1930001_(598)']:.2f} deg`) as `identity_status = target_field_mismatch` without asserting a swap, new date, or 25th proven transfer.
3. **Eliminated remaining ambiguities:** Exposed `BJ8603SD2800001` machine-readably as `date_moved_days = -1`, `date_basis = summer time crossed midnight`, `date_evidence = summer_time_crossed_midnight` (applied once, removing the hidden status-string rule in `schema.py`); qualified `2,123` exclusive `right_as_recorded` alongside `2,135` literal `status == 'right'`; documented `FILTER_O`/`FILTER` `none -> blank` normalization and CSV extraction workflow repair direction; aligned `62P` individual and median residuals consistently to `data/horizons_places.csv` (`+4.45, -2.92, +2.97`, median `+2.97 min`, noting unrounded Horizons `+4.45, -2.93, +2.96`, median `+2.96 min`); updated Gate V0 receipts and verifier to all **10** SkyDex hunt submissions (adding `poss1-blue-plate-timestamp-audit` and `hdap-heidelberg-catalogue-timing-audit`, plus `Xu et al. arXiv:2604.04714`); aligned `code/second_count.py` (removing `001` suffix omission and aligning 09 paired midpoint/start geometry with exact pair-key symmetric differences); and tightened `code/schema.py` published-position role checks to bind strictly to each row's selected clock and stated evidence role (requiring both `-E/2` and `+E/2` for `both ends`).

## Revision 2 repairs (addressing ASTRA_R1 audit conditions)

1. **Public inventories & FITS header reconciliation:** Added the 4 missing live public keys (`BJ8203SD1404001`, `YN8105Y2001`, `YN8105Y5001`, `YN8105Y6001`) to reach the exact 15,696 public image census (`receipts/inventory_reconciliation.csv`); documented the 15,680 photometric index join (`15,679` common, `17` image-only, `1` inaccessible photometry-only `BJ8703SD2899001`). Reconciled 1,158 live China-VO FITS primary headers (`receipts/header_normalization_log.csv`), repairing 965 comma-shifted `CD_PLA`/`OBJECT` fields (`SN2339`, `SN2893`, `SN3096`, `SN2771`, `SN2772`, `T2231`, etc.), 74 `FILTER_O`, and 6 compound `EXP_O` values (`SD2024`).
2. **Historical station `324` (Peking, Shaho) & pre-1968 BJ sites:** Re-queried JPL Horizons at `CENTER='324@399'` for `62P` (`DA33`, `DA35`, `DA39`: residuals `+4.45, -2.93, +2.96 min`), updated `provenance_code/2_published_positions/horizons_comets.py`, flagged all 216 pre-1968 BJ rows in `site_note`, and added site/pressure sensitivity tests.
3. **Strict physical output semantics & partition balance:** Separated `recorded_instant_ut` from physical `start_ut` and `middle_ut`; withheld disputed physical instants on all 186 `START_O_is = open` rows (with `rival_hypotheses_ut`); stopped marking 41 unknown-duration UT midpoints as `status = right` (retaining `middle_ut`, leaving `start_ut` blank); quarantined `N601..N603` on 31 October 1956 to eliminate the 4-minute `N603`/`N604` single-camera overlap; eliminated `T1293` prose double-counting; added orthogonal evidence columns (`clock_evidence`, `event_evidence`, `date_evidence`, `duration_status`, `identity_status`) and derived `usable_start_ut` / `usable_middle_ut` flags; balanced `VERDICT.json` partition counts to exact 0 deficit (`10,733 + 3,242 = 13,975`).
4. **Science reporting, ledger, guide, figures, & verifier:** Replaced hardcoded tutorial rows with programmatic extraction from `receipts/guide_example_100010654245248128.csv` (`-35.5 min` for `SN2833`); fixed `data/envelopes.csv` blinding labels on `SD2776/2777/2784`; fixed `code/predictions.py` (`1.2` bug, `1.3` `< 0.3 yr` cut, held-out Shanghai `D4` counts, `A9.6b` short-fail/long-untested reconciliation, `DA3718` pretest target separation); restricted Qingdao comet check to 11 qualifying direct links; standardized double-tube checks to exact integer seconds (`938/3/52`, `361 vs 16`); labeled association-weighted vs unique-line half-exposure motion; repaired all 7 SVGs; fixed `schema.together` so all 15,811 MPC associations are checked (no dict overwrite); enforced output physical/round-trip/partition invariants and negative damage tests in `schema.py` & `checks.py`; matched definitions and printed exact discordant keys in `second_count.py`; refreshed live Gate V0 with working Zenodo DOI queries.

## Earlier mistakes made and repaired (Revision 1 history)

- The first colour test found nothing because `.out` star lists swap `phot_r_mean_mag` and `phot_b_mean_mag` (Gaia DR2 BP/RP).
- Under the initial rule, 26 Purple Mountain plates had been reassigned by refraction alone; Amendment 4 returned them to open.
- "Shown on the plate" originally included series-agreement rows; it now requires per-plate evidence.
- Amendment 5 point 1 expected `DA2093`/`DA4138` own-header rejection (`>= 25`); both stayed at `15.3` and `14.9`.
- Amendment 9 repaired 16 telescope 09 plates, Qingdao/Xinglong comets, moved-clock null offsets (`17..41 min` / `37 min` instead of `8 h`), 2 daytime Shanghai plates, 3 colour-pair timing claims, telescope 09 second exposures, and 2 June 1986 wording.
- An initial light/dark polarity bug in `strips.py` affected `SN2893` and `SN2339` before `strips.py` was fixed (`>= 300` star matches on both signs, independent of asteroids) and re-run on new scans.
- The 79 reserved plates of Protocol 6 prediction 5 were reconstructed afterwards from the census order (Amendment 8).

## Protocol 3 telescope-by-year breakdown and delimited numbered-OBJECT check

Full table in `outputs/protocol3_by_year.csv` ({p3['total_telescope_years']} telescope-years; note mixed transition years `1956` and `1957`, telescope 09 `1980` passing 10:1 by plate `35:1` but not by association `62:8`, `1983` `42:7` by plate, `1985` `10:2` with `0` qualifying orbit residuals, and `1959` telescope 10 residuals).

**Unified delimited Protocol 3 numbered-`OBJECT` census (full all-plate field test status: `{p3_num['full_protocol3_field_test_status']}`):** Derived from ONE single `(filename, number)` key table across all 15,696 rows of `data/plates.csv` (`0` linked pairs omitted by classification; max linked O-C `{p3_raw['max_oc_deg']:.6f} deg` on `{p3_raw['max_oc_example']}` across `{f0(p3_raw['mpc_linked_associations'])}` candidate associations):

{grid(['Classification', 'Plates', 'Pairs', 'MPC-linked plates', 'MPC-linked pairs', 'Fully linked', 'Partial', 'Wholly unlinked', 'Unlinked pairs (on partial + wholly unlinked)'], p3_census_rows)}

Because `data/published_positions.csv` contains preselected in-field MPC associations, this residual subset tests only the `{f0(p3_mp['mpc_linked_pairs'])}` linked pairs (`{f0(p3_mp['mpc_linked_plates'])}` plates) and leaves `{f0(p3_mp['unlinked_pairs_on_partial_plates'])}` pairs on `{f0(p3_mp['partial_plates'])}` partially linked plates plus `{f0(p3_mp['unlinked_pairs_on_wholly_unlinked_plates'])}` pairs on `{f0(p3_mp['wholly_unlinked_plates'])}` wholly unlinked confirmed minor-planet plates (and `{f0(p3_amb['pairs'])}` ambiguous tokens) **untested**; it does **not** establish the full Protocol 3 all-plate field check. Directly evaluating `ZT5711T1930001` vs `ZT5911T1930001` against JPL Horizons (`receipts/t1930_horizons_check.csv`, `CENTER='330@399'`, UT JD `2436924.0654398`) demonstrates a real field discrepancy on **`ZT5711T1930001`**: `(171) Ophelia` lies `{p3_num['verified_horizons_field_exception']['separations_deg']['ZT5711T1930001_(171)']:.2f} deg` and `(598) Octavia` lies `{p3_num['verified_horizons_field_exception']['separations_deg']['ZT5711T1930001_(598)']:.2f} deg` from header centre `(160.608, -6.490)` (beyond the `3.894 deg` max SIP corner bound, contrasting with `{p3_num['verified_horizons_field_exception']['separations_deg']['ZT5911T1930001_(171)']:.2f}` and `{p3_num['verified_horizons_field_exception']['separations_deg']['ZT5911T1930001_(598)']:.2f} deg` on `ZT5911T1930001`). `ZT5711T1930001` is flagged `identity_status = target_field_mismatch` in `outputs/plates_checked.csv` (its time remains withheld as impossible; no swap, new date, or 25th proven transfer is asserted).

{grid(['Tel', 'Year', 'Plates (A:B)', 'Assoc (A:B)', 'Qual A', 'Median dt_A (min)', '10:1 plate', '10:1 assoc', 'Status'], p3_rows)}

## All 72 ledger entries

A = amendment; bare number = protocol. `Design` separates prospective tests from mixed/post-hoc rules and frequency questions. Because tests share underlying archive data, treat the counts ({sum(p['result'] == 'held' for p in n['predictions'])} held, {sum(p['result'] == 'missed' for p in n['predictions'])} missed, {sum(p['result'] == 'not tested' for p in n['predictions'])} not tested) as an audit trail rather than independent binomial trials.

{grid(['Where', 'Design', 'Prediction', 'Found', 'Result'], pr)}
"""


def gate(n, P):
    A, S = T.read('pages.csv', 'receipts'), T.read('searches.csv', 'receipts')
    last = max(r['fetched_utc'] for r in A if 'skydex' in r['address'])
    e = [r['address'].split('/')[-1][:-3] for r in A if r['address'].startswith('https://skydex.org/') and r['address'].endswith('.md')]
    apis = [r for r in A if 'api.github' in r['address'] or 'githubusercontent' in r['address']]
    by = Counter(r['where'] for r in S)
    no_ans = sum(r['remark'] == 'no answer' for r in S)
    return f"""# Gate V0: has anyone reported this before?

**Outcome (provisional negative screen, 29 December 2026 UTC):** No earlier public report diagnosing the mixed clocks, exposure-midpoint convention in `START_O`, or swapped `phot_r_mean_mag`/`phot_b_mean_mag` star-list columns of the Chinese plate archive (`10.12149/100742` & `10.12149/103032`) was located in the scope searched.

Live passes on 28 December 2026 (10:48, 11:51, 14:13, 16:21, 21:33, 23:09 UTC) and refreshed on **{last[:10]} at {last[11:16]} UTC** (revision 4, covering all {len(e)} hunt entries listed in `hunts.txt`). `receipts/pages.csv` records URL, UTC timestamp, byte size, SHA-256, and archive-mention line count for all {len(A)} fetched pages (including all 10 SkyDex hunt submissions, the user-guide FITS table `100010654245248128.fits`, and the printed RAA 2024 PDF). `receipts/searches.csv` records all {len(S)} structured API and web queries ({no_ans} server failures; both quoted Zenodo DOI queries `"10.12149/100742"` and `"10.12149/103032"`, plus `phot_r_mean_mag` and `START_O TIMESYS plates`, succeeded cleanly with HTTP 200).

{grid(['Where', 'What we looked for', 'Result'], [
        ['SkyDex hunt `misdated-historical-images`', 'all entries listed in hunts.txt', f"{len(e)} entries, none on this archive"],
        ['https://skydex.org/llms.txt', 'the archive, its observatories, its DOIs', f"{sum(int(r['lines_on_this_archive']) for r in A if r['address'].endswith('llms.txt'))} lines"],
        ['SkyDex repository', 'open pull requests and newest 200 PRs of any state', f"{sum(int(r['lines_on_this_archive']) for r in apis if 'skydex' in r['address'])} lines"],
        ['Color Blind Date++ (`profjsb/blinddate`)', 'file list and README', f"{sum(int(r['lines_on_this_archive']) for r in apis if 'blinddate' in r['address'])} lines"],
        ['Papers on the archive', 'clock conventions, start vs middle, or colour-column swap', 'none (Shang et al. 2024 RAA 24, 055010 / arXiv:2403.09094; Ma et al. arXiv:2507.10270; Yu et al. 2025 arXiv:2510.08643; Xu et al. arXiv:2604.04714)'],
        ["The archive's guide for users and release note", 'the same', 'none'],
        *[[k, f'{v} searches', f"{sum(int(r['earlier_reports']) for r in S if r['where'] == k)} earlier reports"] for k, v in sorted(by.items())],
    ])}

Linked SkyDex hunt entries screened: {', '.join('`' + x + '`' for x in e)}.

**Scope and limitations:**
- **Overlap with Bloom 2026 (`profjsb/blinddate`):** 0 shared target series (Bloom 2026 covers Digitized Sky Survey and Harvard plates; no exhaustive cross-archive plate-ID intersection is claimed).
- **Overlap with SkyDex:** 0 visible entries or screened PRs on the Chinese archive.
- **Unrelated Zenodo datasets noted:** multi-exposure plate catalogue (`10.5281/zenodo.23262731`) and star-pattern dataset (`10.5281/zenodo.21403901`) address different samples and problems.
- **Provisional boundary:** Indexing gaps, nonpublic observatory logs, mutable web pages, translated titles, and incomplete full-text search coverage limit any negative priority screen. We do not claim absolute priority or that archive staff were unaware of envelope conventions.

**Contextual comparator:** Plates of the Ulugh Beg Astronomical Institute in Uzbekistan, digitized by the same Shanghai laboratory with the same header schema, populate `TIMESYS` explicitly as `"UT, Time system of observation"` (`MNRAS 547, stag335`, Table A1).
"""


def columns():
    D = [
        ('outputs/plates_checked.csv', 'one line per plate of the reconciled 15,696-plate public archive', [
            ('filename, plate, observatory, site_note, telescope, object', 'identifiers and site metadata (`plate` and `object` reconciled from live FITS primary headers where CSV extraction shifted commas; `site_note` flags pre-1968 Beijing plates where Xinglong vs Shaho dome assignment is uncertain)'),
            ('recorded_date, recorded_START_O, recorded_EXP_O, recorded_filter, recorded_emulsion', 'reconciled archive header values preserved alongside any replacement (note: on some plates whose primary FITS `FILTER_O`/`FILTER` card literally says `none`, such as 34 sampled controls including `DA30`, `DA31`, `DA33`, `DA35`, and `DA39`, the original CSV extraction normalized `none` to blank)'),
            ('status', 'classified timing/record status (`middle stored as start, duration unknown` is separated from `right`; literal `status == right` returns 2,135 rows, of which 2,123 are eligible `right_as_recorded` in the exclusive partition)'),
            ('clock_of_START_O, clock_basis', 'decided clock (`UT`, `BT`, `BT12`, `BT0`, `LST`, `LST-8`, or empty if undecided) and basis'),
            ('START_O_is, START_O_is_basis', 'physical event stored in `START_O` (`start`, `middle`, `open`, or empty) and basis'),
            ('recorded_instant_ut', 'clock-converted recorded instant in UT (populated for all 13,322 decided-clock plates, even when event or duration is unresolved)'),
            ('start_ut, middle_ut', '**reconstructed physical start and middle of the exposure in UT** (blank on all `START_O_is = open` rows; `start_ut` blank when `START_O_is = middle` and duration is unknown)'),
            ('start_ut_minus_START_O_min', 'reconstructed `start_ut` minus `START_O` read as UT on `recorded_date` (blank whenever `start_ut` is blank)'),
            ('rival_hypotheses_ut', 'explicit labeled rival `(start, middle)` UT intervals on `START_O_is = open` rows (e.g. `N601..N603`, `T1293`)'),
            ('date_moved_days, date_basis', 'calendar date shift in days and basis (including `-1` / `summer time crossed midnight` on `BJ8603SD2800001`, applied once); unchecked post-midnight plates are explicitly flagged'),
            ('clock_evidence, event_evidence, date_evidence, duration_status, identity_status', 'five orthogonal evidence/status dimensions separating per-plate proof, series assignment, date verification, duration parsing, and identity flags (including `target_field_mismatch` on `ZT5711T1930001`)'),
            ('usable_start_ut, usable_middle_ut', 'derived boolean flags (`yes`/`no`) requiring decided clock, non-open event, parsed duration where needed, non-suspect identity (or validated replacement), and non-open date'),
            ('confidence', 'summary confidence tier compressing clock/event/date evidence for backward readability'),
            ('chi2_UT to chi2_LST', 'differential refraction excess chi2 for each modeled clock (`< 9` accepted, `>= 25` rejected)'),
            ('star_time_h, star_time_ranges_h, stars', 'refraction-inferred midpoint sidereal time (best value and allowed ranges in hours) and star count'),
        ]),
        ('outputs/clock_of_blocks.csv', 'refraction clock votes by observatory/series block', [
            ('share_of_deciding_plates', 'fraction of deciding plates accepting the expected clock'),
            ('plates_that_accept_only_this_clock', 'plates accepting this clock while rejecting all modeled alternatives'),
        ]),
        ('outputs/protocol3_by_year.csv', 'Protocol 3 telescope-by-year MPC association summary (38 telescope-years)', [
            ('plates_A_middle, plates_B_start, associations_A_middle, associations_B_start', 'plate-level and association-level counts for midpoint (`A`) vs start (`B`) matches'),
            ('qualifying_residuals_A, median_time_error_A_min, error_A_min, median_half_exp_A_min', 'qualifying orbit residual count, median time error, MAD error, and median half-exposure'),
            ('passes_10to1_by_plate, passes_10to1_by_assoc, status', 'explicit pass/exception status under both plate and association units'),
        ]),
        ('outputs/asteroid_test.csv', 'blind moving-object searches on 33 scans', [
            ('lnl, second_night, best_scrambled', 'best night score, runner-up night score, and best of 15 scrambled controls'),
            ('found_middle_ut, pretest_middle_ut, final_table_middle_ut', 'recovered epoch separated cleanly from both the pretest target (preserving `DA3718` prospective miss) and the final post-scan table'),
            ('found_minus_pretest_min, found_minus_final_table_min, found_minus_recorded_min', 'residuals in minutes against pretest, final-table, and recorded midpoints'),
            ('recorded_time_in_search_window', '`yes` or `no` (marks A6 star-year-prior scans whose recorded time lies outside the search window as untested instead of zero-match controls)'),
            ('score_at_recorded_time, asteroids_at_recorded_time, score_at_pretest_time, asteroids_at_pretest_time', 'score and object matches within +/-15 min at recorded (blank if outside window) and pretest midpoints'),
        ]),
        ('outputs/lines_on_scans.csv', 'merged-spot trail test on telescope 09 scans (retained alongside its pixel replacement)', [
            ('asteroids, lines, middle_after_START_O_min, second_marks', 'known asteroids, matched trails, median midpoint offset, and second-exposure marks'),
            ('..._at_moved_places', '5-arcmin displaced control counts'),
        ]),
        ('outputs/best_minute_on_scans.csv', 'telescopes 10 and 11 best-minute scan test with archive date fixed', [
            ('score, best_scrambled, counts', 'ln L, best of 15 scrambled controls, and acceptance flag (`>= 2` asteroids beating all scrambles)'),
        ]),
        ('outputs/shutter_from_pixels.csv', 'along-track pixel shutter test (12 scans: 1 development `SN3474` + 11 test scans)', [
            ('middle_after_START_O_min, error_min, ln_l, ln_l_middle_minus_start', 'best midpoint offset, uncertainty, total profile contrast, and middle-minus-start contrast'),
            ('ln_l_with_minus_without_second_exposure, ln_l_on_paths_beside', 'gain from 10m trailing exposure after 20m pause, and four off-path control scores (+/-14 and +/-26 arcsec)'),
        ]),
        ('outputs/records_of_other_plates.csv', '24 suspect records of other plates organized by evidence tier (13 supplying replacement `start_ut`)', [
            ('kind, record_belongs_to', 'evidence class (`copied`, `exchanged, seen in the star motions`, `exchanged, seen in the star colours`) and proposed donor/partner'),
            ('refraction_chi2_with_own_record, refraction_chi2_with_the_other_record', 'refraction chi2 under own vs partner record'),
            ('right_start_ut, right_start_from', 'validated replacement start time and source (blank where timing stays open)'),
        ]),
        ('outputs/filters_checked.csv', 'effective colour term `k` on Xinglong 60/90 cm plates', [
            ('colour_term, error, four_quarters', 'whole-plate and four-quarter slope `k` in `mag_plate = G + k (BP - RP)`'),
            ('stars_say, group', 'anomalous effective colour direction (blank if consistent) and grouping'),
        ]),
        ('outputs/years_from_star_motions.csv', 'plates whose Gaia DR2 proper-motion epoch disagrees with recorded date', [
            ('year_from_stars, error_years, explained_by', 'proper-motion epoch, formal error, and explanation (blank for 13 unexplained plates)'),
        ]),
        ('outputs/pulsating_stars_curve.csv', 'full -720 to +720 min (289-step) mean-subtracted RR Lyrae ln L shift curves by observatory', []),
        ('receipts/guide_example_100010654245248128.csv', 'programmatic extraction of all 8 rows and FITS SHA-256 from official user-guide source `100010654245248128.fits`', []),
        ('receipts/inventory_reconciliation.csv', 'disposition of the 4 public keys reconciled into the 15,696-plate census plus literal photometric file `BJ8703SD2899001-B.fits` (exact-stem join: `15,679` common, `17` image-only, `1` photometry-only, `10,718` in batch; exposure-level join counting the demonstrated alias to `BJ87003SD2899001.out` once: `15,680` common, `16` image-only, `0` photometry-only, `10,719` in batch)', []),
        ('receipts/sd2899_source_crosswalk.csv', 'source-level proof of `12,114/12,114` identical Gaia DR2 IDs and `(RA, Dec, X, Y, mag)` rows between literal photometric file `BJ8703SD2899001-B.fits` and image file `BJ87003SD2899001.out`, recording both the short-key FITS warning status and both join totals (`15,679` / `10,718` exact-stem vs `15,680` / `10,719` exposure+alias)', []),
        ('receipts/t1930_horizons_check.csv', 'live JPL Horizons `CENTER=330@399` field check for `(171) Ophelia` and `(598) Octavia` on `ZT5711T1930001` (`67.76` & `69.05 deg` mismatch) vs `ZT5911T1930001` (`0.91` & `0.79 deg` in-field)', []),
        ('receipts/header_normalization_log.csv', '2,014 reconciled header cells across 1,025 plates restored from 1,158 live China-VO FITS primary headers', []),
        ('receipts/gaia_colour_columns.csv', '8-star cross-check of archive `.out` `phot_r_mean_mag`/`phot_b_mean_mag` (DR2) against live Gaia DR3 BP/RP via VizieR `I/355`', []),
        ('receipts/pages.csv, receipts/searches.csv', 'dated live Gate V0 page digests and API/web search receipts', []),
        ('data/plates.csv', 'reconciled archive header table for all 15,696 public plates', []),
        ('data/squeeze.csv, data/star_years.csv, data/star_colours.csv', 'precomputed shear, proper-motion epoch, and colour-term tables with star-list SHA-256 digests', []),
        ('data/published_positions.csv, data/horizons_places.csv', '15,811 candidate MPC plate-position associations and topocentric JPL Horizons checks (including station `324` Shaho for `62P`)', []),
        ('data/trail_sources.csv, data/strips.npz, data/minute_test/, data/image_test/, data/star_lists/', 'saved scan spot tables, pixel strips, blind-search inputs, and 164 replay star lists', []),
        ('data/envelopes.csv', 'envelope transcription log with JPEG SHA-256 digests and corrected blinding labels', []),
        ('data/photometric_release.csv, data/pulsating/', '15,680-plate photometric release index and RR Lyrae star/point tables', []),
    ]
    return '# The tables\n\nMissing values are empty. Times are in universal time as YYYY-MM-DDThh:mm:ss.\n\n' + '\n'.join(f'## `{a}`\n\n{b[0].upper() + b[1:]}.\n' + (''.join(f'\n- `{x}`: {y}.' for x, y in c) + '\n' if c else '') for a, b, c in D)


def make(n, P, info=None):
    INFO.clear()
    INFO.update(info)
    return {
        'VERDICT.json': verdict(n, P),
        'REPORT.md': report(n, P),
        'README.md': readme(n, P),
        'RED_TEAM_AUDIT.md': redteam(n, P),
        'GATE_V0_REPORT.md': gate(n, P),
        'COLUMNS.md': columns(),
    }


if __name__ == '__main__':
    root = os.path.dirname(HERE)
    n, P, info = build.main(os.path.join(root, 'outputs'))
    for k, s in make(n, P, info).items():
        with open(os.path.join(root, k), 'w', encoding='utf8', newline='') as f:
            f.write(s)
        print(k, len(s))
