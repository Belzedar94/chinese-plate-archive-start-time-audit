"""Protocol 6: filter and emulsion of the plates of the Xinglong 60/90 cm telescope from their stars.
data/star_colours.csv holds the colour term of the whole plate and of its four quarters. Here: classes, rule, groups."""
import re
import table as T
MIN_STARS, MIN_QUARTER = 400, 100


def recorded(p):
    """class by the record: blue, yellow, ultraviolet or ''"""
    f, e = p['filter'].upper().replace(' ', ''), p['emulsion'].upper().replace(' ', '')
    if f in ('GG13', 'GG385') and e.endswith('AO'):
        return 'blue'
    if f in ('GG11', 'GG14') and e.endswith('AD'):
        return 'yellow'
    return 'ultraviolet' if f == 'UG2' and e.endswith('AO') else ''


def sides(c):
    """which way the record is wrong: '' or what the stars say. quarters: list of colour terms or None"""
    want, k, q = c['recorded'], c['k'], c['quarters']
    for say, hit, near in (('yellow side', want == 'blue' and k < .80, lambda v: v < .80), ('ultraviolet', want == 'blue' and k > 1.90, lambda v: v > 1.75),
                           ('blue side', want == 'yellow' and k > .80, lambda v: v > .80), ('blue side', want == 'ultraviolet' and k < 1.30, lambda v: v < 1.45)):
        if hit:
            say = 'yellow side' if k < .80 else 'ultraviolet' if k > 1.90 else 'blue side'
            return say, c['stars'] >= MIN_STARS and len(q) == 4 and all(v is not None and near(v) for v in q)
    return '', None


def measured(P):
    """one dict per plate of the telescope with a class and a colour term"""
    Q, out = {p['name']: p for p in P}, []
    for r in T.read('star_colours.csv'):
        p = Q[r['filename']]
        if p['site'] == 'BJ' and p['tel'] == '03' and recorded(p) and int(r['stars']) >= MIN_STARS and float(r['err']) <= .1:
            out.append(judged(p, r, recorded(p)))
    return out


def judged(p, r, cls):
    q = [None if v == '-' else float(v) for v in r['quarters'].split()]
    c = dict(p=p, name=p['name'], recorded=cls, k=float(r['colour_term']), err=float(r['err']), stars=int(r['stars']), quarters=q)
    c['stars_say'], c['four_quarters'] = sides(c)
    return c


def yellow_by_its_filter(P, name):
    """DA1643 stands outside the rule (its emulsion is written as O and its telescope code is the one of the 40 cm astrograph). GG14 and the V in its object name make it a yellow plate"""
    p = {p['name']: p for p in P}[name]
    return judged(p, {r['filename']: r for r in T.read('star_colours.csv')}[name], 'yellow')


def groups(M, W):
    """(a) records of other plates, (c) stretches of a night between blue and yellow, (d) single plates"""
    named = {p['name']: kind for p, kind, _ in W}
    seq = sorted((c for c in M if c['p']['j'] and c['p']['h'] is not None), key=lambda c: (c['p']['j'] + c['p']['h'] / 24, c['name']))
    run, runs = [], []
    for c in seq:                                              # in the order of time, Beijing time
        t = c['p']['j'] + c['p']['h'] / 24
        odd = c['recorded'] == 'blue' and .50 < c['k'] < .80
        if run and (not odd or t - run[-1][0] > .25):
            if odd or c['recorded'] == 'blue' or t - run[-1][0] > .25:
                runs.append([x[1] for x in run])
                run = []
        if odd:
            run.append((t, c))
    runs.append([x[1] for x in run])
    for c in M:
        c['group'] = ''
        if c['stars_say']:
            c['group'] = 'record of another plate' if c['name'] in named else 'single plate' if c['four_quarters'] else 'quarters disagree, no claim'
    for r in runs:
        if len(r) >= 3:
            for c in r:
                if c['four_quarters'] and c['name'] not in named:
                    c['group'] = 'stretch of the night ' + night(r[0]['p'])
    return M


def night(p):
    d = p['j'] - (p['h'] < 12)
    return T.iso(d)[:10] + '/' + T.iso(d + 1)[8:10]


COLS = ['filename', 'plate', 'date', 'START_O', 'filter', 'emulsion', 'class_by_the_record', 'stars', 'colour_term', 'error', 'four_quarters', 'stars_say', 'all_quarters_agree', 'group']


def rows(M):
    return [[c['name'], c['p']['plate'], c['p']['date'], c['p']['start'], c['p']['filter'], c['p']['emulsion'], c['recorded'], c['stars'], '%.3f' % c['k'], '%.3f' % c['err'], ' '.join('-' if v is None else '%.3f' % v for v in c['quarters']), c['stars_say'], '' if c['four_quarters'] is None else 'yes' if c['four_quarters'] else 'no', c['group']]
            for c in sorted(M, key=lambda c: c['name'])]


def summary(M):
    import numpy as np
    out = dict(plates_with_a_class_and_a_colour_term=len(M), classes={})
    for w in ('blue', 'yellow', 'ultraviolet'):
        a = np.array([c['k'] for c in M if c['recorded'] == w])
        out['classes'][w] = dict(plates=len(a), median=round(float(np.median(a)), 2), middle_90_per_cent=[round(float(v), 2) for v in np.percentile(a, [5, 95])], record_wrong=sum(bool(c['stars_say']) and c['four_quarters'] for c in M if c['recorded'] == w))
    hit = [c for c in M if c['stars_say']]
    out['record_called_wrong_by_the_whole_plate'] = len(hit)
    out['all_four_quarters_agree'] = sum(c['four_quarters'] for c in hit)
    G = {}
    for c in hit:
        G.setdefault(c['group'], []).append(c)
    out['groups'] = {k: dict(plates=len(v), first=min(c['p']['date'] + ' ' + c['p']['start'] for c in v), last=max(c['p']['date'] + ' ' + c['p']['start'] for c in v), least_k=round(min(c['k'] for c in v), 2), most_k=round(max(c['k'] for c in v), 2)) for k, v in sorted(G.items())}
    return out
