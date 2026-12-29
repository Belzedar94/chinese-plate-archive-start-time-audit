"""Every prediction of the frozen protocols against what was found. Nothing is left out: missed and untested ones stand here as well.
Revision 2: fixes 1.2 (cleanly untested rather than impossible 'and None'), applies <0.3 yr cut on 1.3,
applies Protocol 2 D4 development-list exclusion, uses prospective pretest target on 2.F, scores A9.6b
honestly as missed on its observed 4/11 short component (with 0/0 long component reported separately),
and tags prospective vs mixed/post-hoc design on every row."""
import json, os
import image_test, refraction as F, table as T, wrong_record

NAMED = {'BJ7504DAP%03d001' % n for n in (7, 8, 10, 11)} | {'BJ7804DA%d001' % n for n in (1506, 1507, 1571, 1572, 1607, 1608)} | {'BJ7904DA%d001' % n for n in (1904, 1905, 1906, 1909)}


def share(a, b):
    return f'{a} of {b} ({100 * a / b:.1f} per cent)' if b else 'none'


def evaluate(P, n, info):
    out = []

    def add(k, text, found, ok, design='prospective'):
        out.append(dict(protocol=k, design=design, prediction=text, found=found, result='not tested' if ok is None else 'held' if ok else 'missed'))
    y = n['star_years']
    add('1, 1', 'at least 95 of 100 plates agree with their recorded year', share(y['agree'], y['usable']), y['agree'] >= .95 * y['usable'])
    S = {r['filename']: r for r in T.read('star_years.csv')}
    a = b = n_conf = 0
    for p in P:
        r = S.get(p['name'])
        if p['name'][2:4].isdigit() and p['j'] and int(p['date'][2:4]) != int(p['name'][2:4]):
            n_conf += 1
            if r and abs(int(p['date'][2:4]) - int(p['name'][2:4])) >= 2 and float(r['err']) < .5:
                u, v = abs(float(r['epoch']) - .5 - int(p['date'][:4])), abs(float(r['epoch']) - .5 - 1900 - int(p['name'][2:4]))
                a, b = a + (u < v), b + (v < u)
    add('1, 2', 'plates whose file name and date disagree in the year contain at least 20 real errors, and star motions decide where they differ by 2 years or more',
        f'only {a + b} of {n_conf} conflicts differ by >=2 years with err < 0.5 yr ({a} fit date, {b} file name); selected subset cannot test >=20 total errors', None)
    q_all = [(b['p'], e) for b in info['years'][2] for e in [wrong_record.envelopes().get(b['p']['name'])] if e and e['written_date']]
    q_03 = [(b['p'], e) for b in info['years'][2] if b['error'] < .3 for e in [wrong_record.envelopes().get(b['p']['name'])] if e and e['written_date']]
    k_all = sum(e['written_date'][:10] in (p['date'], T.iso(p['j'] - 1)[:10]) for p, e in q_all)
    k_03 = sum(e['written_date'][:10] in (p['date'], T.iso(p['j'] - 1)[:10]) for p, e in q_03)
    add('1, 3', 'fewer than 1 in 100 flagged plates with formal error below 0.3 years turn out right on the envelope',
        f'{k_03} of {len(q_03)} with err < 0.3 yr repeat recorded date ({k_all} of {len(q_all)} across all errors; an envelope repeating an error does not vindicate the plate)',
        k_03 < .01 * len(q_03) if q_03 else None)
    v = n['clock_votes']
    for k in ('Beijing (60/90 cm Schmidt)', 'Beijing (40 cm astrograph)', 'Purple Mountain'):
        q, w = v[k], v[k]['expected']
        i = '2, D2' if 'Purple' in k else '2, D1'
        add(i, f'{k}: at least 95 per cent of the deciding plates accept {w}', share(q['accept'], q['deciding']), q['accept'] >= .95 * q['deciding'])
        e = q['exactly_one_of_UT_and_BT']
        add(i, f'{k}: of the plates that accept exactly one of UT and BT at least 90 per cent accept {w}', share(e.get(w, 0), sum(e.values())), e.get(w, 0) >= .9 * sum(e.values()))
    q = [p for p in P if p['site'] == 'BJ' and p.get('ok') and (p['name'] in NAMED or p['date'][:7] in ('1965-05', '1965-06') and p['can'].get('UT') and not p['can'].get('BT'))]
    f = [T.family(p['d']) for p in q]
    add('2, D3', 'the Beijing/Xinglong plates that the Sun had put into UT: all usable ones accept UT, none accepts only BT', f"{share(sum(d['UT'] < T.NEED for d in f), len(f))} accept UT, {sum(d['BT'] < T.NEED <= d['UT'] for d in f)} accept BT and not UT", all(d['UT'] < T.NEED for d in f) if f else None)
    # Protocol 2 D4: explicitly exclude protocol/dev_list.json development plates!
    with open(os.path.join(T.HERE, 'protocol', 'dev_list.json'), encoding='ascii') as df:
        dev_set = set(json.load(df))
    sh_sels = (
        ('Shanghai, V series 1962 to 1990', 'UT', lambda p: p['site'] == 'SH' and p['series'] == 'V' and not p['label'] and '1962' <= p['date'] <= '1991'),
        ('Shanghai, S series 1986 to 1991', 'LST', lambda p: p['site'] == 'SH' and p['series'] == 'S' and not p['label'] and '1986' <= p['date'] < '1992' and p['tel'] == '01'),
        ('Shanghai, 1.56 m telescope', 'LST', lambda p: p['site'] == 'SH' and p['tel'] == '02' and not p['label']),
        ('Shanghai, G series 1960 to 1964', 'BT', lambda p: p['site'] == 'SH' and p['series'] == 'G' and '1960' <= p['date'] < '1965'),
    )
    for k, w, sel in sh_sels:
        held = [T.family(p['d']) for p in P if p.get('ok') and sel(p) and p['name'] not in dev_set]
        one_h = [g[0] for d in held for g in [[c for c in d if d[c] < T.NEED]] if len(g) == 1]
        h_ok, h_tot = sum(x == w for x in one_h), len(one_h)
        q_all_v = v[k]['accept_exactly_one']
        add('2, D4', f'{k} (held out from dev_list): at least 90 per cent of the plates that accept exactly one clock accept {w}',
            f'{share(h_ok, h_tot)} held-out ({q_all_v.get(w, 0)} of {sum(q_all_v.values())} incl. dev_list)',
            h_ok >= .9 * h_tot if h_tot else None)
    L = [r for r in image_test.compare(P)]
    X, Z = ([r for r in L if r['group'].startswith('drawn, ' + s) and r['reported'] == 'yes'] for s in ('Xinglong', 'Purple'))
    near = lambda r, k: r[k] != '' and abs(r[k]) <= image_test.WINDOW
    k = sum(near(r, 'found_minus_pretest_min') for r in X)
    add('2, F', 'drawn Xinglong plates that report: at least 80 per cent within 20 minutes of the pretest corrected time', share(k, len(X)), k >= .8 * len(X) if X else None)
    add('2, F', 'none of them gives the recorded time read as UT', f"{sum(near(r, 'found_minus_recorded_min') for r in X)} of {len(X)}", not any(near(r, 'found_minus_recorded_min') for r in X) if X else None)
    k = sum(abs(r['found_minus_recorded_min'] + r['exposure_min'] / 2) <= image_test.WINDOW for r in Z)
    add('2, F', 'the control plates of Purple Mountain that report give the recorded time', share(k, len(Z)), k == len(Z) if Z else None)
    add('2, F', 'the same for drawn plates of Shanghai', 'no plate of Shanghai is large enough for the draw', None)
    o = n['start_or_middle_from_published_positions']
    for t, name in (('09', 'two 40 cm tubes'), ('10', 'N series'), ('11', 'T series')):
        for g in ('START_is_middle', 'START_is_start'):
            e = o[t][g]
            if 'error' in e:
                add('3', f'telescope {t} ({name}), {g.replace("_", " ")}: median time error within 1 minute of zero', f"{e['median_time_error_min']:+.2f} +- {e['error']:.2f} min", abs(e['median_time_error_min']) <= 1, design='mixed / post-hoc rule')
                if g == 'START_is_middle':
                    x = e['median_time_error_min']
                    add('3', f'telescope {t}: the time error is nearer to 0 than to half the exposure by more than 5 errors', f"{x:+.2f} against {e['half_exposure']:g} min", abs(e['half_exposure'] - x) - abs(x) > 5 * e['error'], design='mixed / post-hoc rule')
    q = o['two_tubes_of_telescope_09']
    add('3', 'double camera: the pairs decide', f"{q['middle']} pairs share their middle, {q['start']} their start, {q['neither']} neither (exact-second comparisons)", q['middle'] > 10 * q['start'], design='mixed / post-hoc rule')
    R = {r['filename']: r for r in L}
    want = {'BJ8603SD2800001': ('1986-06-04', '23:46:22', 7.5), 'BJ7904DA1884001': ('1979-05-27', '00:45:12', 4), 'BJ7904DA1885001': ('1979-05-27', '00:45:12', 4), 'BJ8104DA2861001': ('1981-05-28', '01:23:28', 10), 'BJ8104DA2862001': ('1981-05-28', '01:23:28', 10),
            'BJ7704DA1318001': ('1977-05-15', '03:09:40', 3), 'BJ8303SD1782001': ('1983-04-16', '03:48:00', 7.5), 'BJ8603SD2776001': ('1986-06-02', '21:42:49', 55)}
    N = {r['filename']: r for r in image_test.results()}
    for k, (d, c, m) in want.items():
        t = f'{k[6:-3]}: middle of the exposure at {d} {c} + {m:g} min Beijing time'
        if k not in R:
            add('4', t, image_test.draw()[k]['state'], None)
            continue
        x = (float(N[k]['found_middle_jd']) - T.to_ut('BT', T.day(d), T.clock(c)[1], 'BJ')) * 1440 - m
        rep = R[k]['reported'] == 'yes'
        add('4', t, f'{x:+.1f} min from the prediction, {R[k]["asteroids"]} asteroids' if rep else 'the plate gives no answer', abs(x) <= 20 if rep else None)
    f = n['start_or_middle_from_refraction']
    for k, g, lo, hi in (('A2, 1', 'SN, 1964 to 1986', -9, .35), ('A2, 2', 'T from 2 April 1957', -9, .35), ('A2, 2', 'N from plate N604', -9, .35), ('A2, 3', 'T to 6 January 1957', .7, 1.3), ('A2, 3', 'N to plate N600', .7, 1.3), ('A2, 4', 'cluster series I to IV', .7, 1.3)):
        r = f.get('Purple Mountain, ' + g)
        t = f'{g}: fraction ' + (f'from {lo} to {hi}' if lo > 0 else f'below {hi}') + ('' if k != 'A2, 1' else ', slope within 0.25 of zero')
        if not r:
            add(k, t, 'too few plates measured', None)
        else:
            ok = lo <= r['fraction'] <= hi and (k != 'A2, 1' or abs(r.get('slope', 9)) <= .25)
            add(k, t, f"{r['fraction']} +- {r['fraction_error']}, slope {r.get('slope', '-')}, {r['plates']} plates", ok if r['fraction_error'] < .2 else None)
    v = n['pulsating_stars']
    a, b, c = v['Xinglong'], v['Purple Mountain'], v['published_light_curves']
    add('5, 1', 'pulsating stars, Xinglong: best common shift within 20 min of -480 min, and at least 50 in ln L better than universal time', f"{a['best_shift_min']} +- {a['error_min']} min, {a['ln_l_over_universal_time']} better", abs(a['best_shift_min'] + 480) <= 20 and a['ln_l_over_universal_time'] >= 50)
    add('5, 2', 'pulsating stars, Purple Mountain: best common shift within 20 min of zero, and at least 50 in ln L better than Beijing time', f"{b['best_shift_min']:+} +- {b['error_min']} min, {b['ln_l_over_beijing_time']} better", abs(b['best_shift_min']) <= 20 and b['ln_l_over_beijing_time'] >= 50)
    for g, q in (('Xinglong', a), ('Purple Mountain', b)):
        add('5, 3', f'{g}: with exchanged brightnesses the best shift stands out by less than one fifth of the true value', f"{q['most_with_exchanged_brightnesses']} against {q['ln_l_over_the_mean']}", q['most_with_exchanged_brightnesses'] < q['ln_l_over_the_mean'] / 5)
    add('5, 4', 'light curves with plates of both observatories: corrected times better by at least 30 in ln L, and on at least 70 per cent of the stars', f"{c['sum_of_ln_l_corrected_minus_published']} better, {c['stars_for_which_the_corrected_times_are_better']} of {c['stars']} stars", c['sum_of_ln_l_corrected_minus_published'] >= 30 and c['stars_for_which_the_corrected_times_are_better'] >= .7 * c['stars'])
    W, E = {p['name']: (p, k, c) for p, k, c in info['wrong']}, wrong_record.envelopes()

    def misfit(names):
        q = [W[a][0] for a in names]
        own = [wrong_record.chi(p, p['j'] + (p['h'] - 8) / 24 + (p['exp'] or 0) / 2880) for p in q]
        return own, [wrong_record.chi(p, p['right'][0] + p['right'][1] / 2880) for p in q]
    D = ('BJ7904DA2093001', 'BJ8504DA4138001')
    a, b = misfit(D)
    add('A5, 1', 'DA2093 and DA4138: with the header of the other plate the refraction of both is accepted', f'chi2 {b[0]:.1f} and {b[1]:.1f}', max(b) < T.NEED)
    add('A5, 1', 'with their own headers at least one of the two is rejected (25 or more)', f'chi2 {a[0]:.1f} and {a[1]:.1f}', max(a) >= T.GONE)
    q = [E[k]['written_date'] for k in ('BJ8203SD145%d001' % i for i in range(4, 9)) if k in E]
    add('A5, 2', 'the envelopes of SD1454 to SD1458 say 1982', f'{sum(x.startswith("1982") for x in q)} of {len(q)} (SD1458 has no envelope image)', all(x.startswith('1982') for x in q))
    q = [k for k, v in W.items() if 'motions' in v[1] and k in E and 'SD2891' not in k]
    add('A5, 3', 'the envelopes of the plates with exchanged dates carry the recorded dates', f'{sum(E[k]["written_date"][:10] in (W[k][0]["date"], T.iso(W[k][0]["j"] - 1)[:10]) for k in q)} of {len(q)}', all(E[k]['written_date'][:10] in (W[k][0]['date'], T.iso(W[k][0]['j'] - 1)[:10]) for k in q))
    add('A5, 4', 'G63062 has an envelope of 1963', 'the archive has no image of this envelope', None)
    for k, (d, c) in {'BJ8203SD1454001': ('1982-02-24', '20:40:30'), 'BJ8203SD1455001': ('1982-02-24', '20:49:30'), 'BJ7904DA2093001': ('1985-09-24', '00:58:00'), 'BJ8504DA4138001': ('1979-10-30', '00:44:00')}.items():
        x = (float(N[k]['found_middle_jd']) - T.to_ut('BT', T.day(d), T.clock(c)[1], 'BJ')) * 1440
        rep = N[k]['reported'] == 'yes'
        note = f'the plate gives no answer by the rule, its best night is the predicted one ({x:+.1f} min)' if abs(x) <= 20 else 'the plate gives no answer'
        add('A6', f'{k[6:-3]}: middle of the exposure at {d} {c} Beijing time', f'{x:+.1f} min from the prediction, {N[k]["asteroids_matched"]} asteroids' if rep else note, abs(x) <= 20 if rep else None)
    M, h = info['filters'], n['filters']
    add('6, 1', 'filters: at least 95 per cent of the flagged plates pass the test of the four quarters', share(h['all_four_quarters_agree'], h['record_called_wrong_by_the_whole_plate']), h['all_four_quarters_agree'] >= .95 * h['record_called_wrong_by_the_whole_plate'], design='mixed / post-hoc rule')
    for name, lo, hi, a, b in (('21/22 January 1983', '1983-01-21 22:50', '1983-01-22 02:59:59', '1983-01-19', '1983-01-24'), ('11/12 September 1980', '1980-09-11 23:05', '1980-09-12 02:19:59', '1980-09-11 20:22', '1980-09-12 02:19:59')):
        L = [c for c in M if c['recorded'] == 'blue' and a <= c['p']['date'] + ' ' + c['p']['start'] <= b]
        x = [c for c in L if lo <= c['p']['date'] + ' ' + c['p']['start'] <= hi]
        y = [c for c in L if c not in x]
        u, v = sum(c['stars_say'] == 'yellow side' for c in x), sum(not c['stars_say'] for c in y)
        ctrl_note = 'controls on both sides' if 'January' in name else 'preceding controls only'
        add('6, 2', f'stretch of {name}: all plates inside fail, all comparison plates pass ({ctrl_note})', f'{u} of {len(x)} fail, {v} of {len(y)} pass', u == len(x) and v == len(y), design='mixed / post-hoc rule')
    q = [c['name'] for c in M if c['group'].startswith('stretch') and c['name'] in E]
    add('6, 3', 'the envelopes of the two stretches say 103a-O and GG13 like the archive', f"{sum('103a-O with GG13' in E[k]['note'] for k in q)} of {len(q)} read", all('103a-O with GG13' in E[k]['note'] for k in q), design='mixed / post-hoc rule')
    a, b = misfit(('BJ8003SD877001', 'BJ8003SD878001'))
    add('6, 4', 'exchanged neighbours with star times more than half an hour apart (only SD877 and SD878): chi2 lower by more than 9 with the record of the other plate', f'{sum(a):.1f} becomes {sum(b):.1f}', sum(a) - sum(b) > 9, design='mixed / post-hoc rule')
    with open(os.path.join(T.HERE, 'protocol', 'held_out_plates.txt'), encoding='ascii') as f:
        held = {l.strip() for l in f if l.startswith('BJ')}
    q = [c for c in M if c['name'] in held]
    add('6, 5', 'plates whose star lists had not been read: at most 4 flagged', f"{sum(bool(c['stars_say']) for c in q)} of {len(q)}", sum(bool(c['stars_say']) for c in q) <= 4 if q else None)
    v = n['plates_after_midnight']
    add('A7', 'how many plates after midnight carry the date of the evening? (question without a prediction)', f"{v['date_of_the_evening']} of {v['envelopes_drawn']}, {v['per_cent']} per cent ({v['per_cent_95'][0]} to {v['per_cent_95'][1]})", None, design='question')
    v = n['scans_of_amendment_9']
    D = [r for k, r in v['lines'].items() if k.startswith('drawn')]
    s, l = v['lines'].get('drawn, short exposure', {}), v['lines'].get('drawn, long exposure', {})
    two, mid, m = sum(r['scans_with_two_lines'] for r in D), sum(r['of_these_middle'] for r in D), v['median_of_the_drawn_scans_min']
    add('A9, 6a', 'lines of asteroids on drawn scans of telescope 09: on every scan with two lines the middle lies nearer to START_O than to START_O + half the exposure, median within 4 min of START_O', f'{mid} of {two} scans, median {m:+} min' if two else 'no scan with two lines', mid == two and abs(m) <= 4 if two else None)
    s_ok = (2 * s.get('second_marks', 0) >= s.get('lines', 0)) if s.get('lines') else None
    l_ok = (10 * l.get('second_marks', 0) <= l.get('lines', 0)) if l.get('lines') else None
    comb_6b = False if (s_ok is False or l_ok is False) else (True if (s_ok is True and l_ok is True) else None)
    add('A9, 6b', 'short plates: at least half of the asteroids with a line show the second mark. Long plates: at most one in ten',
        f"short {s.get('second_marks', 0)} of {s.get('lines', 0)} ({'held' if s_ok else 'missed' if s_ok is False else 'not tested'}); long {l.get('second_marks', 0)} of {l.get('lines', 0)} ({'held' if l_ok else 'missed' if l_ok is False else 'not tested'})",
        comb_6b)
    a, b = sum(r['lines_at_moved_places'] for r in D), sum(r['moved_places'] for r in D)
    add('A9, 6c', 'at places moved by 5 arcmin fewer than 3 per cent show a line', f'{a} of {b}', a < .03 * b if b else None)
    f = v['best_minute']
    g = lambda e: (lambda q: (sum(x['fraction'] / x['error']**2 for x in q) / sum(x['error']**-2 for x in q), sum(x['error']**-2 for x in q)**-.5) if q else None)([x for k, x in f.items() if k.endswith(e)])
    a, b = g('before the change'), g('after the change')
    add('A9, 7a', 'telescopes 10 and 11: the best minute lies nearer to the start before the change and nearer to the middle after it (0 middle, 1 start)', '; '.join(f"{k}: {x['fraction']} +- {x['error']} ({x['plates']} plates)" for k, x in f.items()) or 'no plate counts', a[0] > .5 > b[0] if a and b else None)
    add('A9, 7b', 'the two groups differ by at least 3 times their joint error', f'{a[0] - b[0]:.2f} +- {(a[1]**2 + b[1]**2)**.5:.2f}' if a and b else 'one group is empty', a[0] - b[0] >= 3 * (a[1]**2 + b[1]**2)**.5 if a and b else None)
    Q = {p['name']: p for p in P}
    C = [r for r in v['shutter'].values() if r['filename'] != 'ZT8409SN3474001']          # the one on which the program was tried
    a = [r for r in C if Q[r['filename']]['tel'] == '09']
    add('A10, 8a', 'pixels along the paths of the asteroids, telescope 09: on every scan the best middle lies within 5 min of START_O and ln L of the middle is at least 4 above the start', 'middle at ' + ', '.join(f"{r['middle_after_START_O_min']:+}" for r in a) + ' min, ln L ' + ', '.join(f"{r['ln_l_middle_minus_start']:+.0f}" for r in a), all(abs(r['middle_after_START_O_min']) <= 5 and r['ln_l_middle_minus_start'] >= 4 for r in a))
    s, l = ([r['ln_l_with_minus_without_second_exposure'] for r in a if (r['exposure_min'] <= 45) == x] for x in (True, False))
    add('A10, 8b', 'a second exposure raises ln L by at least 4 on every short scan and does not raise it on the long ones', f"short {', '.join('%+.0f' % x for x in s)}, long {', '.join('%+.0f' % x for x in l)}", min(s) >= 4 and max(l) <= 0)
    x, y = ([r['ln_l_middle_minus_start'] for r in C if Q[r['filename']]['tel'] == '11' and (r['date'] < '1957-02') == b] for b in (True, False))
    add('A10, 8c', 'telescope 11: ln L of the middle minus the start sums up to less than -4 before the change and to more than +4 after it', f"before {sum(x):+.1f} ({len(x)} scans), after {sum(y):+.1f} ({len(y)} scans)", sum(x) < -4 and sum(y) > 4 if x and y else None)
    w = [Q[r['filename']]['plate'] for r in C if r['ln_l'] <= max(map(float, r['ln_l_on_paths_beside'].split(' ')))]
    add('A10, 8d', 'on every scan ln L on the path is higher than on four paths beside it', f'{len(C) - len(w)} of {len(C)} scans' + (f" (not on {', '.join(w)})" if w else ''), not w)
    return out
