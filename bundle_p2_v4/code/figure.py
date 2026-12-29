"""Seven figures as plain SVG, drawn from the tables of this folder only.
Revision 2 visual & scientific fixes:
  - fig1: filters strictly on timed-and-positioned eligibility (sum == 13,975 exact), moves unknown-duration
    UT midpoints out of 'start in UT', and labels BJ as 'Beijing (Xinglong / pre-1968)'.
  - fig2: tempered title and open-circle markers for inconclusive/biased groups (N error > 0.20, early T > 1).
  - fig3: accurate 'Beijing (Xinglong / pre-1968)' label.
  - fig4: discloses N540..N670, exp >= 10 min, (-0.4, 1.4), deduplication cuts and shades unresolved N601-N603 bracket.
  - fig5: plots FULL -720 to +720 min scan (289 bins, showing BJ +265 feature) and distinguishes grid peak from local mean.
  - fig6: uses 'effective colour mismatch' legend and notes outside-plotted-hours controls (Jan both sides, Sep preceding only).
  - fig7: repaired FITS plate IDs (SN2339, SN2893, SN3096), identifies SN3474 (dev), marks SN2339 (+6m) & T2249 (side>path)
    exceptions, and describes trimmed-mean stacking & T848 3/4 retention accurately."""
import csv, os, sys
from collections import Counter
from xml.sax.saxutils import escape
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build, published, table as T, shutter
INK, SOFT, GRID, BLUE, ORANGE, AQUA, GRAY, PALE = '#191919', '#666666', '#e4e4e4', '#257de0', '#f47230', '#00b894', '#9a9a9a', '#d4d4d4'


class Svg:
    def __init__(s, w, h, title, text):
        s.w, s.h = w, h
        s.a = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" font-family="Helvetica, Arial, sans-serif">', f'<title>{escape(title)}</title>', f'<desc>{escape(text)}</desc>',
               f'<rect width="{w}" height="{h}" fill="#ffffff"/>']
        s.text(24, 32, title, 16.5, INK, weight='bold')
        for i, l in enumerate(text.split('\n')):
            s.text(24, 52 + 16 * i, l, 11.8, SOFT)

    def text(s, x, y, t, size=12, fill=SOFT, anchor='start', weight='normal'):
        s.a.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{escape(str(t))}</text>')

    def line(s, x1, y1, x2, y2, c=GRID, w=1, dash=''):
        s.a.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')

    def rect(s, x, y, w, h, c):
        s.a.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{h:.1f}" fill="{c}"/>')

    def dot(s, x, y, c, r=4.5, hollow=False):
        if hollow:
            s.a.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#ffffff" stroke="{c}" stroke-width="2"/>')
        else:
            s.a.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" stroke="#ffffff" stroke-width="1.5"/>')

    def done(s, path):
        with open(path, 'w', encoding='utf8', newline='') as f:
            f.write('\n'.join(s.a) + '\n</svg>\n')


KINDS = (('Beijing time', BLUE), ('middle of the exposure (UT)', ORANGE), ('sidereal time', AQUA), ('start in UT', GRAY), ('open / unresolved / other', PALE))


def kind(p):
    # Filter strictly on timed-and-positioned eligibility BEFORE classifying (prevents untimed Shanghai identity leak!)
    if p['j'] is None or p['h'] is None or p['ra'] is None:
        return None
    s = p['status']
    if p.get('wrong') or p['clock'] is None or p['meaning'] == 'open':
        return 4
    if s.startswith('Beijing'):
        return 0
    if s.startswith('middle'):
        return 1
    if s.startswith('sidereal'):
        return 2
    return 3 if s == 'right' else 4


def fig1(P, path):
    timed_tot = sum(kind(p) is not None for p in P)
    g = Svg(900, 380, 'What the field "start of the exposure" really holds',
            f'All {timed_tot:,} timed-and-positioned plates in the 15,696-plate public census, by observatory collection.\n'
            'Unknown-duration UT midpoints are counted in orange (never as UT start); open-event & replaced-record plates in pale gray.')
    x = 24
    for (n, c) in KINDS:
        g.rect(x, 88, 11, 11, c)
        g.text(x + 15, 98, n, 11.5, INK)
        x += 15 + 6.4 * len(n) + 14
    top, x0, w = 132, 224, 590
    big = max(sum(kind(p) is not None for p in P if p['site'] == s) for s in ('ZT', 'BJ', 'SH', 'YN', 'QD'))
    for v in range(0, 8001, 2000):
        X = x0 + w * v / big
        g.line(X, top - 6, X, top + 5 * 38)
        g.text(X, top + 5 * 38 + 16, f'{v:,}', 11.5, SOFT, 'middle')
    labels = {'ZT': 'Purple Mountain', 'BJ': 'Beijing (Xinglong / pre-1968)', 'SH': 'Shanghai (Sheshan)', 'YN': 'Yunnan', 'QD': 'Qingdao'}
    for i, s in enumerate(('ZT', 'BJ', 'SH', 'YN', 'QD')):
        c = Counter(kind(p) for p in P if p['site'] == s)
        c.pop(None, None)
        y, X = top + 38 * i, x0
        g.text(x0 - 10, y + 15, labels[s], 12.5, INK, 'end')
        for k in range(5):
            W = w * c[k] / big
            if W > .4:
                g.rect(X, y, W - (2 if W > 4 else 0), 22, KINDS[k][1])
                if W > 48:
                    g.text(X + W / 2 - 1, y + 15.5, f'{c[k]:,}', 11.5, INK if k in (3, 4, 1, 2) else '#ffffff', 'middle')
            X += W
        g.text(X + 6, y + 15.5, f'{sum(c.values()):,}', 12, SOFT)
    g.text(x0 + w / 2, top + 5 * 38 + 38, f'number of timed-and-positioned plates (segment sum = {timed_tot:,})', 12, SOFT, 'middle')
    g.done(path)


def fig2(n, path):
    F = n['start_or_middle_from_refraction']
    K = [k for k in F if F[k]['fraction_error'] <= .25]
    K.sort(key=lambda k: F[k]['fraction'])
    h = 186 + 26 * len(K)
    g = Svg(900, h, 'Start or middle? Refraction shifts by plate series',
            'Robust mean refraction shift from recorded START_O in units of half-exposure (0 = middle, 1 = start; bars = 1 formal SE).\n'
            'Filled orange: series classified middle; filled blue: classified start. Hollow circles: inconclusive/biased series\n'
            '(N early/late formal SE > 0.20; T to Jan 1957 overshoots 1.0 -- published positions & pixels decide there).')
    x0, w, lo, hi, top = 360, 480, -.4, 2.0, 140
    X = lambda v: x0 + w * (v - lo) / (hi - lo)
    for v in (0, .5, 1, 1.5, 2):
        g.line(X(v), top - 8, X(v), top + 26 * len(K))
        g.text(X(v), top + 26 * len(K) + 16, f'{v:g}', 11.5, SOFT, 'middle')
    for v, t in ((0, 'middle (0)'), (1, 'start (1)')):
        g.line(X(v), top - 8, X(v), top + 26 * len(K), SOFT, 1.5, '6 4')
        g.text(X(v), top - 13, t, 12, INK, 'middle')
    for i, k in enumerate(K):
        r, y = F[k], top + 26 * i + 12
        inconclusive = (r['fraction_error'] >= .20) or (k.endswith('to 6 January 1957')) or ('N from plate' in k) or ('N to plate' in k)
        tag = ' *' if inconclusive else ''
        g.text(x0 - 12, y + 4, f"{k} ({r['plates']}){tag}", 11.8, INK, 'end')
        c = ORANGE if (r['fraction'] < .5 or k.endswith('from plate N604')) else BLUE
        g.line(X(max(lo, r['fraction'] - r['fraction_error'])), y, X(min(hi, r['fraction'] + r['fraction_error'])), y, c, 2)
        g.dot(X(r['fraction']), y, c, hollow=inconclusive)
    g.text(450, top + 26 * len(K) + 36, 'refraction shift / (exposure / 2)   [* hollow = inconclusive SE > 0.20 or systematic refraction bias]', 11.5, SOFT, 'middle')
    g.done(path)


def fig3(P, path):
    g = Svg(860, 405, 'One column, two clocks',
            'Refraction time minus recorded START_O read as universal time (exposure middle), single-interval plates with width < 2 h.\n'
            'Each bar is 0.5 h wide; vertical scales differ. Universal time puts plates near 0 h; Beijing time near -8 h.')
    for i, (s, name, c) in enumerate((('BJ', 'Beijing (Xinglong / pre-1968)', BLUE), ('ZT', 'Purple Mountain', ORANGE))):
        q = []
        for p in P:
            if p['site'] == s and p.get('ok') and len(p['blind']['ranges']) == 1 and p['blind']['width'] < 30:
                q.append(T.offset(p, 'UT') / 60)
        q = np.array(q)
        q = np.where(q > 11.75, q - 23.934, q)
        H, e = np.histogram(q, np.arange(-12.25, 12.3, .5))
        x0, w, base, h = 90, 720, 208 + 145 * i, 100
        m = H.max()
        step = next(k for k in (5, 10, 20, 25, 50, 100, 200, 250, 500, 1000) if m / k <= 3.2)
        for v in range(0, int(m) + 1, step):
            Y = base - h * v / m
            g.line(x0, Y, x0 + w, Y)
            g.text(x0 - 8, Y + 4, v, 11, SOFT, 'end')
        for k, v in enumerate(H):
            if v:
                X = x0 + w * (e[k] + 12.25) / 24.5
                g.rect(X + 1, base - h * v / m, w / 49 - 2, h * v / m, c)
        g.text(x0 + w, base - h + 4, f'{name}, {len(q):,} plates', 12.5, INK, 'end')
        for v in range(-12, 13, 4):
            g.text(x0 + w * (v + 12.25) / 24.5, base + 15, f'{v:+d}' if v else '0', 11.5, SOFT, 'middle')
    g.text(450, 393, 'hours', 12, SOFT, 'middle')
    g.done(path)


def fig4(P, path):
    """the change on telescope 10 of Purple Mountain, single plates, disclosing all cuts and bracketing unresolved N601-N603"""
    Q = {p['name']: p for p in P}
    g = Svg(880, 392, 'The night the meaning changed: 31 October 1956 (telescope 10)',
            'Published asteroid time minus recorded START_O in half-exposures. Cuts: N540 to N670, exp >= 10 min, fraction in (-0.4, 1.4),\n'
            'deduplicated by (plate, rounded 0.1). N600 is the last direct start; N604 is the first direct middle; N601-N603 are quarantined open.')
    x0, w, top, h = 95, 740, 114, 200
    X = lambda v: x0 + w * (v - 540) / 130
    Y = lambda v: top + h * (1.4 - v) / 1.8
    # Shaded bracket for unresolved N601..N603 (N603 as start overlaps N604 by 4 min!)
    g.rect(X(600.5), top, X(603.5) - X(600.5), h, '#fce8d5')
    g.line(X(600.5), top, X(600.5), top + h, ORANGE, 1, '3 3')
    g.line(X(603.5), top, X(603.5), top + h, ORANGE, 1, '3 3')
    g.text(X(602), top - 8, 'N601-N603 open (N603/N604 4m overlap)', 11, '#b85010', 'middle')
    for v, t in ((0, 'middle (0)'), (1, 'start (1)')):
        g.line(x0, Y(v), x0 + w, Y(v), SOFT, 1.5, '6 4')
        g.text(x0 - 10, Y(v) + 4, t, 12, INK, 'end')
    for v in range(540, 671, 20):
        g.line(X(v), top, X(v), top + h)
        g.text(X(v), top + h + 16, f'N{v}', 11.5, SOFT, 'middle')
    done = set()
    for r in published.load():
        p = Q[r['filename']]
        if p['site'] == 'ZT' and p['tel'] == '10' and p['series'] == 'N' and 540 <= p['number'] <= 670 and p['exp'] and p['exp'] >= 10:
            f = (r['jd'] - p['j'] - p['h'] / 24) * 2880 / p['exp']
            if -.4 < f < 1.4 and (p['number'], round(f, 1)) not in done:
                done.add((p['number'], round(f, 1)))
                g.dot(X(p['number']), Y(f), BLUE if f > .5 else ORANGE, 4)
    g.text(x0 + w / 2, top + h + 42, 'plate number', 12, SOFT, 'middle')
    g.done(path)


def fig5(out, n, path):
    """pulsating stars: FULL -720 to +720 min scan (289 bins), distinguishing grid peak from local likelihood-weighted mean"""
    with open(os.path.join(out, 'pulsating_stars_curve.csv'), encoding='utf8', newline='') as f:
        R = list(csv.DictReader(f))
    t = np.array([float(r['shift_min']) for r in R])
    ph = n['pulsating_stars']
    g = Svg(900, 512, 'Pulsating stars in the published light curves (full -720 to +720 min scan)',
            'Mean-subtracted log-likelihood across all 289 five-minute steps when moving exposure starts together.\n'
            'Full uncropped search window shown (including BJ secondary +265 min feature at +54.6 vs +125.5 main peak).')
    x0, w, lo, hi = 90, 770, -720, 720
    X = lambda v: x0 + w * (v - lo) / (hi - lo)
    for i, (s, disp_s, c, top) in enumerate((
        ('Xinglong', 'Beijing (Xinglong / pre-1968)', BLUE, 134),
        ('Purple Mountain', 'Purple Mountain', ORANGE, 326),
    )):
        y = np.array([float(r[s]) for r in R])
        a, b, h = y.min(), y.max(), 120
        Y = lambda v: top + h * (b - v) / (b - a)
        m = int(np.argmax(y))
        loc_m, loc_e = ph[s]['best_shift_min'], ph[s]['error_min']
        g.text(x0, top - (28 if not i else 14), f'{disp_s}: grid peak {t[m]:+.0f} min; local mean {loc_m:+.1f} +/- {loc_e:.1f} min', 12.2, INK, 'start', 'bold')
        for v, lbl in ((-480, 'Beijing (-480)'), (0, 'UT (0)')):
            g.line(X(v), top - 4, X(v), top + h, SOFT, 1.5, '6 4')
            if not i:
                g.text(X(v), top - 9, lbl, 11.2, SOFT, 'middle')
        step = 100 if b - a > 160 else 25
        for v in np.arange(np.ceil(a / step) * step, b + 1, step):
            g.line(x0, Y(v), x0 + w, Y(v))
            g.text(x0 - 8, Y(v) + 4, f'{v:g}', 11, SOFT, 'end')
        P_pts = [(X(u), Y(v)) for u, v in zip(t, y)]
        for p, q in zip(P_pts, P_pts[1:]):
            g.line(*p, *q, c, 2)
        g.dot(X(t[m]), Y(y[m]), c, 5)
        for v in range(-720, 721, 240):
            g.text(X(v), top + h + 16, f'{v:+d}' if v else '0', 11.5, SOFT, 'middle')
    g.text(x0 + w / 2, 496, 'common shift in minutes (full -720 to +720 min grid; vertical: mean-subtracted ln L)', 12, SOFT, 'middle')
    g.done(path)


def fig6(M, path):
    """star colours against the recorded filter, accurate effective-colour wording and control-window disclosure"""
    two = [c for c in M if c['group'].startswith('stretch')]
    g = Svg(880, 660, 'Two nights with anomalous effective stellar colour response',
            'Whole-plate colour term k on Xinglong 60/90 cm plates recorded as blue (GG13 + 103a-O). Gray bands: central 90% of blue / yellow.\n'
            'Comparison controls outside plotted hours also pass: 19-24 Jan 1983 spans both sides (14/14); 11 Sep 1980 has preceding controls only (4/4).')
    b = np.array([c['k'] for c in M if c['recorded'] == 'blue'])
    y5, y95 = np.percentile(b, [5, 95])
    yel = np.percentile([c['k'] for c in M if c['recorded'] == 'yellow'], [5, 95])
    x0, w = 90, 745
    for i, (lab, a, z, h0, h1) in enumerate((
        ('Night of 21 to 22 January 1983 (12 flagged; 14/14 controls on neighboring dates pass)', '1983-01-21', '1983-01-22', 18, 30),
        ('Night of 11 to 12 September 1980 (10 flagged; 4/4 preceding controls pass, no following controls)', '1980-09-11', '1980-09-12', 18, 30),
    )):
        top, h = 136 + 258 * i, 170
        Y = lambda v: top + h * (1.6 - v) / 1.6
        X = lambda t: x0 + w * (t - h0) / (h1 - h0)
        g.text(x0, top - 12, lab, 12.5, INK, weight='bold')
        g.rect(x0, Y(y95), w, Y(y5) - Y(y95), '#efefef')
        g.rect(x0, Y(yel[1]), w, Y(yel[0]) - Y(yel[1]), '#efefef')
        g.text(x0 + 6, Y(y95) + 14, 'plates recorded as blue (5-95%)', 11.2, SOFT)
        g.text(x0 + 6, Y(yel[0]) - 6, 'plates recorded as yellow (5-95%)', 11.2, SOFT)
        for v in (0, .5, 1, 1.5):
            g.line(x0, Y(v), x0 + w, Y(v))
            g.text(x0 - 8, Y(v) + 4, f'{v:g}', 11, SOFT, 'end')
        for t in range(h0, h1 + 1, 2):
            g.text(X(t), top + h + 16, f'{t % 24:02d}:00', 11.5, SOFT, 'middle')
        for c in sorted(M, key=lambda c: c['name']):
            p = c['p']
            if c['recorded'] == 'blue' and p['h'] is not None and (p['date'] == a and p['h'] >= h0 or p['date'] == z and p['h'] < h1 - 24):
                t = p['h'] + 24 * (p['date'] == z)
                g.dot(X(t), Y(c['k']), ORANGE if c in two else BLUE, 5)
        g.text(24, top - 12, 'k', 11.5, SOFT)
    g.text(x0 + w / 2, 622, 'recorded START_O, Beijing time', 12, SOFT, 'middle')
    g.dot(x0 + 8, 642, ORANGE, 5)
    g.text(x0 + 18, 646, 'effective colour mismatch (all 4 quarters)', 12, INK)
    g.dot(x0 + 318, 642, BLUE, 5)
    g.text(x0 + 328, 646, 'matches recorded blue class', 12, INK)
    g.done(path)


def fig7(P, path):
    """brightness along the paths of the asteroids: repaired FITS plate IDs, dev/exception annotations, accurate stacking caption"""
    Q, L = {p['name']: p for p in P}, shutter.load()
    names = sorted((n for n in L if Q[n]['tel'] == '09'), key=lambda n: (Q[n]['exp'], n)) + sorted((n for n in L if Q[n]['tel'] == '11'), key=lambda n: Q[n]['date'])
    rows = -(-len(names) // 3)
    g = Svg(900, 166 + 152 * rows, 'The asteroids recorded when the shutter was open',
            'Brightness along asteroid paths in minutes after START_O. Trimmed mean (drops highest/lowest at each step if >4; T848 keeps 3/4).\n'
            'Gray: exposure if START_O is middle. Orange bracket: if start. Second peak after 20 min pause = unrecorded short mark.\n'
            'Notes: SN3474 is development scan; SN2339 (+6m) misses 5m limit; T2249 side score (24.1) exceeds on-path (17.8).')
    W, H, t = 250, 84, np.arange(-60., 91., 2.)
    for i, n in enumerate(names):
        p, e = Q[n], Q[n]['exp']
        x0, top = 34 + 290 * (i % 3), 138 + 152 * (i // 3)
        X, Y = lambda v: x0 + W * (v + 60) / 150, lambda v: top + H * (1.25 - min(max(v, -.2), 1.25)) / 1.45
        A = []
        for S, u, w, _ in L[n]:
            f = shutter.profile(S)
            h = np.percentile(f[(u > -e / 2) & (u < e)], 80)
            if h > 0:
                A.append(np.interp(t, u, f / h))
        c = np.mean(np.sort(np.array(A), 0)[1:-1] if len(A) > 4 else np.sort(np.array(A), 0), 0)
        tag = ' (dev)' if n == 'ZT8409SN3474001' else ' (+6m)' if n == 'ZT7909SN2339001' else ' (side>path)' if n == 'ZT6011T2249001' else ''
        n_lbl = f"{len(A)}/{len(L[n])}" if len(A) != len(L[n]) else f"{len(A)}"
        g.text(x0, top - 10, f"{p['plate']}{tag}, {p['date'][:4]}, {e:.0f}m, {n_lbl} ast.", 11.5, INK, weight='bold')
        g.rect(X(-e / 2), top, X(e / 2) - X(-e / 2), H, '#e9e9e9')
        for a, z in ((0, e),):
            g.line(X(a), top + 2, X(z), top + 2, ORANGE, 2)
            g.line(X(a), top + 2, X(a), top + 10, ORANGE, 2)
            g.line(X(z), top + 2, X(z), top + 10, ORANGE, 2)
        g.line(x0, Y(0), x0 + W, Y(0), GRID)
        for a, z in zip(range(len(t) - 1), range(1, len(t))):
            g.line(X(t[a]), Y(c[a]), X(t[z]), Y(c[z]), BLUE, 2)
        for v in (-60, -30, 0, 30, 60, 90):
            g.text(X(v), top + H + 14, f'{v:+d}' if v else '0', 11, SOFT, 'middle')
    g.text(450, 148 + 152 * rows, 'minutes after START_O', 12, SOFT, 'middle')
    g.done(path)


def main(out, made=None, tables=None):
    n, P, info = made or build.main(os.path.join(os.path.dirname(HERE), 'outputs'))
    os.makedirs(out, exist_ok=True)
    fig1(P, os.path.join(out, 'fig1_what_the_field_holds.svg'))
    fig2(n, os.path.join(out, 'fig2_start_or_middle.svg'))
    fig3(P, os.path.join(out, 'fig3_two_clocks.svg'))
    fig4(P, os.path.join(out, 'fig4_the_change.svg'))
    fig5(tables or os.path.join(os.path.dirname(HERE), 'outputs'), n, os.path.join(out, 'fig5_pulsating_stars.svg'))
    fig6(info['filters'], os.path.join(out, 'fig6_two_nights.svg'))
    fig7(P, os.path.join(out, 'fig7_shutter.svg'))


if __name__ == '__main__':
    main(os.path.join(os.path.dirname(HERE), 'figures'))
