"""The asteroid test. data/image_test/PLATE.npz: the sources on the scan that are no star, and the predicted places of the asteroids in a window of two years.
replay() repeats the complete blind search from these numbers and gives every column of results.csv."""
import hashlib, os
import numpy as np
import imgclock as C
import table as T
WINDOW = 20                                                   # minutes, protocols 2 and 4
_kept = {}


def results():
    return T.read('results.csv', os.path.join('data', 'image_test'))


def draw():
    return {r['filename']: r for r in T.read('draw.csv', os.path.join('data', 'image_test'))}


def load(name):
    with np.load(os.path.join(T.HERE, 'data', 'image_test', name + '.npz'), allow_pickle=False) as z:
        z = {k: z[k] for k in z.files}
    P = C.Plate(z['ms'], z['K'], z['X'], z['v'], str(z['tel']), float(z['exposure']), z['half'], z['names'])
    return P, z['D'].astype('f8'), z['drift'], int(z['seed'])


def seed_of(name):
    return int(hashlib.sha256(name.encode()).hexdigest()[:8], 16)


def replay(name):
    P, D, dr, seed = load(name)
    r = C.run(P, D, dr, seed)
    return dict(filename=name, exposure_min='%.2f' % (P.exposure / 60), sources_without_a_star=str(len(D)), nights_tried=str(len(P.ms)), lnl='%.2f' % r['lnl'], second_night='%.2f' % r['second'], best_scrambled='%.2f' % r['scrambled'],
                asteroids_matched=str(r['nmatch']), reported='yes' if r['reported'] else 'no', found_middle_jd='%.5f' % r['t'], mean_jd='%.5f' % r['mean'], error_min='%.1f' % r['error_min'], asteroids='; '.join(r['names']))


def two_times_both(name, a, b):
    """Single-load evaluation of BOTH +/-15 min and exact (width=0) windows at two moments a, b (saves memory & I/O)."""
    k = name, round(a, 6), round(b, 6)
    if k not in _kept:
        P, D, dr, _ = load(name)
        G = P.prep(D)
        _kept[k] = (
            C.at_detail(P, G, dr, a, width=15),
            C.at_detail(P, G, dr, b, width=15),
            C.at_detail(P, G, dr, a, width=0),
            C.at_detail(P, G, dr, b, width=0),
        )
        del P, D, G
    return _kept[k]


def two_times(name, a, b):
    (s0, n0, _, _), (s1, n1, _, _), _, _ = two_times_both(name, a, b)
    return (s0, n0), (s1, n1)


def compare(P):
    """one line per plate. Preserves prospective pretest target separately from final post-scan table time (DA3718)
    and marks recorded times outside A6 star-year search windows as untested instead of 0."""
    Q, G, out = {p['name']: p for p in P}, draw(), []
    for r in results():
        p, t = Q[r['filename']], float(r['found_middle_jd'])
        rec = p['j'] + p['h'] / 24 + (p['exp'] or 0) / 2880
        if p.get('wrong'):
            rec -= 8 / 24                                     # the record of the other plate, read as Beijing time
        pretest = p.get('pretest_mid_ut')
        final_mid = p.get('mid_ut')
        new = pretest or rec
        (s0, n0, names0, in_win0), (s1, n1, names1, in_win1), (_, n0_ex, names0_ex, _), (_, n1_ex, names1_ex, _) = two_times_both(r['filename'], rec, new)
        out.append(dict(
            filename=r['filename'], plate=p['plate'], group=G[r['filename']]['group'],
            recorded=p['date'] + ' ' + p['start'], exposure_min=p['exp'], reported=r['reported'],
            lnl=float(r['lnl']), second_night=float(r['second_night']), best_scrambled=float(r['best_scrambled']),
            asteroids=int(r['asteroids_matched']), found_middle_ut=T.iso(t), error_min=float(r['error_min']),
            pretest_middle_ut=T.iso(pretest),
            found_minus_pretest_min=round((t - pretest) * 1440, 1) if pretest else '',
            final_table_middle_ut=T.iso(final_mid),
            found_minus_final_table_min=round((t - final_mid) * 1440, 1) if final_mid else '',
            found_minus_recorded_min=round((t - rec) * 1440, 1),
            recorded_time_in_search_window='yes' if in_win0 else 'no',
            score_at_recorded_time=round(s0, 1) if in_win0 else '',
            asteroids_at_recorded_time=n0 if in_win0 else '',
            score_at_pretest_time=round(s1, 1) if (pretest and in_win1) else '',
            asteroids_at_pretest_time=n1 if (pretest and in_win1) else '',
            _names_rec_pm15=names0 if in_win0 else (),
            _names_pre_pm15=names1 if (pretest and in_win1) else (),
            _names_pre_exact=names1_ex if (pretest and in_win1) else (),
            _n_pre_exact=n1_ex if (pretest and in_win1) else 0,
        ))
    return out


def csv_rows(L):
    """strip internal helper keys for outputs/asteroid_test.csv"""
    return [{k: v for k, v in r.items() if not k.startswith('_')} for r in L]


def summary(P):
    out, L, G = {}, compare(P), draw()
    for g in sorted({r['group'] for r in L}):
        q = [r for r in L if r['group'] == g]
        rep = [r for r in q if r['reported'] == 'yes']
        near = lambda r, k: r[k] != '' and abs(r[k]) <= WINDOW
        out[g] = dict(
            drawn=sum(x['group'] == g and x['state'] != 'reserve, not needed' for x in G.values()),
            tested=len(q), reported=len(rep),
            found_within_20_min_of_the_pretest_middle=sum(near(r, 'found_minus_pretest_min') for r in rep),
            found_within_20_min_of_the_middle_as_recorded=sum(near(r, 'found_minus_recorded_min') for r in rep),
            recorded_time_untested_outside_window=sum(r['recorded_time_in_search_window'] == 'no' for r in q),
            object_scan_matches_at_recorded_times_pm15=sum(r['asteroids_at_recorded_time'] for r in q if r['asteroids_at_recorded_time'] != ''),
            object_scan_matches_at_pretest_times_pm15=sum(r['asteroids_at_pretest_time'] for r in q if r['asteroids_at_pretest_time'] != ''),
        )
    # Explicit ordinary-BJ breakdown (23 scans) separating object-scan associations, distinct bodies, scans with matches,
    # exact vs +/-15 min, and excluding both shift calibrators or the entire 2/3 June 1986 night!
    bj = [r for r in L if r['group'] in ('chosen for its date', 'drawn, Xinglong 60/90 cm', 'drawn, Xinglong 40 cm')]
    june_cal = {'BJ8603SD2776001', 'BJ8603SD2777001'}
    june_all = {'BJ8603SD2776001', 'BJ8603SD2777001', 'BJ8603SD2783001', 'BJ8603SD2784001'}

    def _agg(sub, key_names):
        all_names = [nm for r in sub for nm in r[key_names]]
        return dict(
            scans=len(sub),
            object_scan_matches=len(all_names),
            distinct_objects=len(set(all_names)),
            scans_with_matches=sum(bool(r[key_names]) for r in sub),
        )

    out['ordinary_bj_23_breakdown'] = dict(
        recorded_ut_pm15=_agg(bj, '_names_rec_pm15'),
        proposed_pretest_pm15=_agg(bj, '_names_pre_pm15'),
        proposed_pretest_exact=_agg(bj, '_names_pre_exact'),
        excluding_shift_calibrators_pm15=_agg([r for r in bj if r['filename'] not in june_cal], '_names_pre_pm15'),
        excluding_june_2_3_1986_pm15=_agg([r for r in bj if r['filename'] not in june_all], '_names_pre_pm15'),
        excluding_june_2_3_1986_exact=_agg([r for r in bj if r['filename'] not in june_all], '_names_pre_exact'),
        only_reporting_scans_pm15=_agg([r for r in bj if r['reported'] == 'yes'], '_names_pre_pm15'),
    )
    return out
