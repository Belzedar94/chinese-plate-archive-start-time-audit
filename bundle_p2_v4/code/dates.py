"""Dates around midnight. Two tests that need the records only.
twins(): the two tubes of the 40 cm astrograph of Xinglong were exposed together. Pairs with one START_O and two dates.
order(): plates after midnight whose date is contradicted by the plates with neighbouring numbers, while the next day fits all of them."""
from collections import defaultdict


def twins(P):
    S = defaultdict(list)
    for p in P:
        if p['site'] == 'BJ' and p['tel'] == '04' and p['j'] and p['h'] is not None and p['ra'] is not None:
            S[p['start'], p['series']].append(p)
    same, two = [], []
    for v in S.values():
        v.sort(key=lambda p: p['number'])
        for a, b in zip(v, v[1:]):
            if b['number'] - a['number'] <= 2 and abs(a['de'] - b['de']) < 2 and abs((a['ra'] - b['ra'] + 180) % 360 - 180) < 3:
                (same if a['j'] == b['j'] else two).append((a, b))
    return same, sorted(two, key=lambda t: t[0]['number'])


def order(P):
    """Plate numbers run with time. Plates after midnight that carry the date of the evening stand out of order; one day more puts them right.
    Units: runs of plates after midnight with one recorded date and no other plate between them, and single evening plates.
    A unit is moved if it contradicts at least four neighbours as recorded and none when moved (with one contradiction the envelope of SD1582 showed
    the archive to be right). An evening plate is moved back only if that removes at least
    five contradictions and twice as many as moving the plates after midnight would. Largest gain first.
    returns {plate: (days to add, contradictions of its unit as recorded, plates in the unit)}"""
    G = defaultdict(list)
    for p in P:
        if p['clock'] in ('BT', 'BT12', 'BT0') and p['number'] and not p['known'].startswith('read as UT'):
            G[p['site'], p['tel'], p['series']].append(p)
    out = {}
    for v in G.values():
        v.sort(key=lambda p: (p['number'], p['name']))
        num = [p['number'] for p in v]
        T = [p['j'] + (p['h'] + (12 if p['clock'] == 'BT12' else 0)) / 24 for p in v]
        half = [(t % 1 - .5) * 24 % 24 for t in T]
        U = []
        for i, p in enumerate(v):
            if half[i] < 9 and p['h'] < 9:
                if U and U[-1][-1] == i - 1 and half[i - 1] < 9 and v[i - 1]['h'] < 9 and v[i - 1]['date'] == p['date']:
                    U[-1].append(i)
                else:
                    U.append([i])
            elif half[i] >= 17:
                U.append([i])

        def bad(u, move=0.):
            s, n = set(u), 0
            for i in u:
                for k in range(max(0, i - 10), min(len(v), i + 11)):
                    if k not in s and num[k] != num[i] and abs(num[k] - num[i]) <= 10 and abs(T[k] - T[i]) < 2.2:
                        n += (T[k] - T[i] - move) * (num[k] - num[i]) < -1e-9
            return n

        def backwards(u):
            a = sorted({k for i in u for k in range(max(0, i - 10), min(len(v), i + 11))})
            q = [T[y] > T[x] for x, y in zip(a, a[1:]) if num[x] != num[y] and 1e-9 < abs(T[x] - T[y]) < .3]
            return len(q) > 1 and sum(q) < .7 * len(q)
        done = set()
        while True:
            best = None
            for m, u in enumerate(U):
                if m in done:
                    continue
                step = 1 if v[u[0]]['h'] < 9 else -1
                b0 = bad(u)
                if b0 < 4 or bad(u, step) or backwards(u):
                    continue
                if step == -1:
                    other = max([bad(w) for w in U if half[w[0]] < 9 and v[w[0]]['j'] == v[u[0]]['j'] and abs(w[0] - u[0]) < 12] + [0])
                    if b0 < 5 or b0 < 2 * other and len([w for w in U if half[w[0]] < 9 and v[w[0]]['j'] == v[u[0]]['j'] and abs(w[0] - u[0]) < 12 for _ in w]) < 4:
                        continue
                if best is None or b0 / len(u) > best[0]:
                    best = (b0 / len(u), m, step, b0)
            if best is None:
                break
            _, m, step, b0 = best
            done.add(m)
            for i in U[m]:
                T[i] += step
                out[v[i]['name']] = (step, b0, len(U[m]))
    return out
