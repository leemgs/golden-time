#!/usr/bin/env python3
"""Regenerate the SVG dashboard(s) in this folder:  python3 docs/figures/make_figures.py
All numbers are counted from the repository: webapp/*.php, sensor/*.py, mysql/sbdb-*.sql dumps,
camera/ datasets, doc/ and pic/, README.md, tests/test_launcher.sh. No new measurement.
Uses the vendored, dependency-free svgchart.py next to this file (no metadata, light/dark aware).
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import svgchart as S
from svgchart import E, _fmt, PAL

GREEN, BLUE, AMBER, RED, GREY = '#16a34a', '#2563eb', '#d97706', '#dc2626', '#64748b'
SRC_PAL = ['#0891b2', '#7c3aed', '#db2777', '#65a30d', '#ea580c', '#475569', '#2563eb', '#ca8a04']
EXTRA = ('<style>.pt{font-size:13px;font-weight:700}.tag{font-size:10px;fill:#6b7280}'
         '.big{font-size:28px;font-weight:800}.kl{font-size:12px}'
         '@media (prefers-color-scheme: dark){.tag{fill:#9ca3af}}</style>')

def _estw(s, px=11):
    return sum(px * (1.0 if ord(c) > 0x2e80 else 0.66 if (c.isupper() or c.isdigit()) else 0.56) for c in s)


def _wrapx(w, h, title, body, source=None, desc=''):
    """svgchart._wrap frame with EXTRA styles and a source line that wraps instead of clipping."""
    lines = []
    if source:
        cur = '근거/Source: '
        for word in source.split(' '):
            trial = (cur + ' ' + word) if cur not in ('', '근거/Source: ') else cur + word
            if _estw(trial) > w - 24 and cur.strip() not in ('', '근거/Source:'):
                lines.append(cur); cur = word
            else:
                cur = trial
        lines.append(cur)
    extra = max(0, len(lines) - 1) * 14; hh = h + extra
    src = ''.join(f'<text class="s" x="12" y="{hh - 8 - (len(lines) - 1 - i) * 14}">{E(l)}</text>' for i, l in enumerate(lines))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {hh}" width="100%" role="img" aria-labelledby="t d">'
            f'<title id="t">{E(title)}</title><desc id="d">{E(desc or title)}</desc>{S.STYLE}'
            f'<rect class="bg" width="{w}" height="{hh}" rx="10"/><text class="t" x="12" y="26">{E(title)}</text>'
            f'{EXTRA}{body}{src}</svg>')


def kpisx(title, items, source=None, w=760, per=3):
    """KPI cards (3 per row by default so mobile-width cards stay readable); source line wraps."""
    per = min(per, len(items)); cw = (w - 28 - (per - 1) * 10) / per; rows = (len(items) + per - 1) // per
    h = 46 + rows * 92 + 26; out = []
    for i, (val, lab) in enumerate(items):
        r, c = divmod(i, per); x = 14 + c * (cw + 10); y = 42 + r * 92
        out.append(f'<rect class="card" x="{x:.1f}" y="{y}" width="{cw:.1f}" height="82" rx="10"/>'
                   f'<text class="k" x="{x+14:.1f}" y="{y+40}" style="fill:{PAL[i%len(PAL)]}">{E(str(val))}</text>'
                   f'<text class="l" x="{x+14:.1f}" y="{y+64}">{E(str(lab))}</text>')
    return _wrapx(w, h, title, ''.join(out), source, title + ': ' + ', '.join(f'{lab} {val}' for val, lab in items))


def flow(title, stages, source=None, w=760, per=4):
    """stages: list of (head, detail) boxes in reading order with arrows (architecture / pipeline map)."""
    gap = 24; cw = (w - 28 - (per - 1) * gap) / per
    lines = [str(s[1]).split('\n') if len(s) > 1 and s[1] else [] for s in stages]
    maxl = max((len(l) for l in lines), default=0)
    bh = 42 + maxl * 14; rows = (len(stages) + per - 1) // per
    h = 42 + rows * (bh + 22) + 16
    out = []
    for i, (hd, _sub) in enumerate(stages):
        r, c = divmod(i, per); x = 14 + c * (cw + gap); y = 40 + r * (bh + 22)
        col = PAL[i % len(PAL)]
        out.append(f'<rect class="card" x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{bh}" rx="10" stroke="{col}" stroke-width="1.5"/>')
        out.append(f'<circle cx="{x+17:.1f}" cy="{y+17}" r="10" fill="{col}"/><text class="v" x="{x+17:.1f}" y="{y+21}" text-anchor="middle" style="fill:#fff">{i+1}</text>')
        out.append(f'<text class="v" x="{x+32:.1f}" y="{y+21}">{E(str(hd))}</text>')
        for k, line in enumerate(lines[i][:6]):
            out.append(f'<text class="s" x="{x+10:.1f}" y="{y+38+k*14}">{E(line)}</text>')
        if c < per - 1 and i < len(stages) - 1:
            out.append(f'<text class="v" x="{x+cw+gap/2:.1f}" y="{y+bh/2+4:.1f}" text-anchor="middle">→</text>')
    for r in range(rows - 1):
        y = 40 + r * (bh + 22) + bh + 2
        out.append(f'<text class="v" x="{w/2:.1f}" y="{y+15}" text-anchor="middle">↓</text>')
    desc = title + ': ' + ' → '.join(f'{i+1} {s[0]}' for i, s in enumerate(stages))
    return _wrapx(w, h, title, ''.join(out), source, desc)


def metric_compare(title, systems, rows, source=None, w=760, labw=150, colors=None):
    """rows: [(label, [value per system], unit)] — each row is its own bar group scaled to that row's max."""
    cols = colors or PAL; k = len(systems); row = 40; top = 64
    h = top + row * len(rows) + 26; out = []
    for j, sname in enumerate(systems):
        x = labw + j * min(150, (w - labw - 20) / max(1, k))
        out.append(f'<rect x="{x:.1f}" y="38" width="12" height="12" rx="2" fill="{cols[j % len(cols)]}"/>'
                   f'<text class="s" x="{x+16:.1f}" y="48">{E(str(sname))}</text>')
    pw = w - labw - 90; bh = (row - 12) / k
    for i, (lab, vals, unit) in enumerate(rows):
        y = top + i * row; mx = max(vals) or 1
        out.append(f'<text class="l" x="{labw-8}" y="{y+17}" text-anchor="end">{E(str(lab))}</text>')
        for j, v in enumerate(vals):
            bl = max(2, pw * v / mx); yy = y + 2 + j * bh; c = cols[j % len(cols)]
            out.append(f'<rect x="{labw}" y="{yy:.1f}" width="{bl:.1f}" height="{bh-3:.1f}" rx="3" fill="{c}">'
                       f'<title>{E(str(lab))} · {E(str(systems[j]))}: {_fmt(v)}{E(unit)}</title></rect>')
            out.append(f'<text class="s" x="{labw+bl+5:.1f}" y="{yy+bh-5:.1f}">{_fmt(v)}{E(unit)}</text>')
    desc = f'{title}: ' + '; '.join(f'{r[0]} ' + ', '.join(f'{systems[j]} {_fmt(v)}{r[2]}' for j, v in enumerate(r[1])) for r in rows)
    return _wrapx(w, h, title, ''.join(out), source, desc)


def grouped_hbars(title, labels, series, unit='', source=None, w=760, labw=170, fmt=None):
    """series: dict name -> values (one thin bar per series per label); fmt: value formatter."""
    f = fmt or _fmt; names = list(series); k = len(names); bh = 12; gap = 8; grp = k * bh + gap
    top = 58; h = top + grp * len(labels) + 20
    mx = max(v for s in series.values() for v in s) or 1; pw = w - labw - 76; out = []
    for j, nm in enumerate(names):
        out.append(f'<rect x="{labw+j*170}" y="32" width="12" height="12" rx="2" fill="{PAL[j%len(PAL)]}"/>'
                   f'<text class="s" x="{labw+j*170+16}" y="42">{E(str(nm))}</text>')
    for i, lab in enumerate(labels):
        y0 = top + i * grp
        out.append(f'<text class="l" x="{labw-8}" y="{y0+k*bh/2+3:.1f}" text-anchor="end">{E(str(lab))}</text>')
        for j, nm in enumerate(names):
            v = series[nm][i]; bl = pw * v / mx; y = y0 + j * bh
            out.append(f'<rect x="{labw}" y="{y}" width="{max(bl,1):.1f}" height="{bh-2}" rx="2" fill="{PAL[j%len(PAL)]}">'
                       f'<title>{E(str(lab))} · {E(str(nm))}: {f(v)}{E(unit)}</title></rect>')
            out.append(f'<text class="s" x="{labw+bl+4:.1f}" y="{y+bh-3}">{f(v)}{E(unit)}</text>')
    desc = f'{title}: ' + '; '.join(f'{lab} ' + ', '.join(f'{nm} {f(series[nm][i])}' for nm in names) for i, lab in enumerate(labels))
    return _wrapx(w, h, title, ''.join(out), source, desc)


def diverging(title, labels, values, unit='', source=None, w=760, labw=230, neg='#2563eb', pos='#dc2626', legend=None, fmt=None):
    """Horizontal bars around a zero line; negative left, positive right."""
    f = fmt or (lambda v: f'{v:+g}')
    row = 30; top = 50 + (18 if legend else 0); h = top + row * len(values) + 24
    mx = max(abs(v) for v in values) or 1; pw = (w - labw - 30) / 2; zx = labw + pw
    out = [f'<line class="ax" x1="{zx:.1f}" y1="{top-6}" x2="{zx:.1f}" y2="{top+row*len(values)}"/>']
    if legend:
        out.append(f'<rect x="{labw}" y="{top-24}" width="12" height="12" rx="2" fill="{neg}"/><text class="s" x="{labw+16}" y="{top-14}">{E(legend[0])}</text>')
        out.append(f'<rect x="{zx+10:.1f}" y="{top-24}" width="12" height="12" rx="2" fill="{pos}"/><text class="s" x="{zx+26:.1f}" y="{top-14}">{E(legend[1])}</text>')
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = top + i * row; bl = (pw - 44) * abs(v) / mx; c = neg if v < 0 else pos
        x = zx - bl if v < 0 else zx
        out.append(f'<text class="l" x="{labw-8}" y="{y+17}" text-anchor="end">{E(str(lab))}</text>')
        out.append(f'<rect x="{x:.1f}" y="{y+4}" width="{max(bl,1):.1f}" height="{row-10}" rx="4" fill="{c}">'
                   f'<title>{E(str(lab))}: {f(v)}{E(unit)}</title></rect>')
        tx = x - 6 if v < 0 else x + bl + 6; anc = 'end' if v < 0 else 'start'
        out.append(f'<text class="v" x="{tx:.1f}" y="{y+18}" text-anchor="{anc}">{f(v)}{E(unit)}</text>')
    desc = f'{title}: ' + ', '.join(f'{l} {f(v)}{unit}' for l, v in zip(labels, values))
    return _wrapx(w, h, title, ''.join(out), source, desc)


def forest(title, rows, ref=None, unit='', source=None, w=760, labw=230, xmin=None, xmax=None, fmt='{:.2f}'):
    """Point estimate with interval per row: rows = (label, est, lo, hi); optional reference line at ref."""
    row = 34; top = 48; h = top + row * len(rows) + 46; pw = w - labw - 150
    lo0 = xmin if xmin is not None else min(min(r[2] for r in rows), ref if ref is not None else 9e9)
    hi0 = xmax if xmax is not None else max(max(r[3] for r in rows), ref if ref is not None else -9e9)
    pad = (hi0 - lo0) * 0.06 or 1; lo0 -= pad; hi0 += pad
    X = lambda v: labw + pw * (v - lo0) / (hi0 - lo0)
    out = []
    for t in range(0, 5):
        v = lo0 + (hi0 - lo0) * t / 4; x = X(v)
        out.append(f'<line class="ax" x1="{x:.1f}" y1="{top-4}" x2="{x:.1f}" y2="{top+row*len(rows)}" stroke-dasharray="2 4"/>')
        out.append(f'<text class="s" x="{x:.1f}" y="{top+row*len(rows)+16}" text-anchor="middle">{_fmt(round(v, 2))}{E(unit)}</text>')
    if ref is not None:
        out.append(f'<line x1="{X(ref):.1f}" y1="{top-8}" x2="{X(ref):.1f}" y2="{top+row*len(rows)}" stroke="#dc2626" stroke-width="1.5" stroke-dasharray="5 3"/>')
        out.append(f'<text class="s" x="{X(ref):.1f}" y="{top-12}" text-anchor="middle" style="fill:#dc2626">ref {_fmt(ref)}</text>')
    for i, (lab, est, lo, hi) in enumerate(rows):
        y = top + i * row + 17; c = PAL[i % len(PAL)]
        out.append(f'<text class="l" x="{labw-10}" y="{y+4}" text-anchor="end">{E(str(lab))}</text>')
        out.append(f'<line x1="{X(lo):.1f}" y1="{y}" x2="{X(hi):.1f}" y2="{y}" stroke="{c}" stroke-width="3"/>')
        for v in (lo, hi):
            out.append(f'<line x1="{X(v):.1f}" y1="{y-6}" x2="{X(v):.1f}" y2="{y+6}" stroke="{c}" stroke-width="2"/>')
        out.append(f'<circle cx="{X(est):.1f}" cy="{y}" r="5" fill="{c}"><title>{E(str(lab))}: {fmt.format(est)}{E(unit)} ({fmt.format(lo)}–{fmt.format(hi)})</title></circle>')
        out.append(f'<text class="v" x="{X(est)+8:.1f}" y="{y-7}">{fmt.format(est)}</text>')
        out.append(f'<text class="s" x="{w-10}" y="{y+4}" text-anchor="end">[{fmt.format(lo)}–{fmt.format(hi)}]</text>')
    desc = f'{title}: ' + '; '.join(f'{r[0]} {fmt.format(r[1])}{unit} ({fmt.format(r[2])}–{fmt.format(r[3])})' for r in rows)
    return _wrapx(w, h, title, ''.join(out), source, desc)


def dashboard(title, subtitle, kpis, donut, panels, source, w=760):
    """kpis: [(value, label, tag)]; donut: (title, [(label, n, color)], center_text);
    panels: list of ('hbars', title, [(label, n)]) or ('groups', title, [(group, [(label, n, color)])]);
    the donut fills the left half of the first chart row, panels fill the right half and then full rows."""
    out = [EXTRA]; y = 44
    out.append(f'<text class="s" x="14" y="{y}">{E(subtitle)}</text>'); y += 14
    per = 4 if len(kpis) % 3 else 3; per = min(per, len(kpis)); gap = 10
    cw = (w - 28 - (per - 1) * gap) / per
    for i, (val, lab, tag) in enumerate(kpis):
        r, c = divmod(i, per); x = 14 + c * (cw + gap); yy = y + r * 86
        col = [GREEN, BLUE, AMBER, RED, GREY, '#0891b2', '#7c3aed', '#db2777'][i % 8] if not isinstance(val, tuple) else val[1]
        v = val[0] if isinstance(val, tuple) else val
        out.append(f'<rect class="card" x="{x:.1f}" y="{yy}" width="{cw:.1f}" height="76" rx="10"/>'
                   f'<rect x="{x:.1f}" y="{yy}" width="4" height="76" rx="2" fill="{col}"/>'
                   f'<text class="big" x="{x+14:.1f}" y="{yy+36}" style="fill:{col}">{E(str(v))}</text>'
                   f'<text class="kl" x="{x+14:.1f}" y="{yy+55}">{E(lab)}</text>'
                   f'<text class="tag" x="{x+14:.1f}" y="{yy+69}">{E(tag)}</text>')
    y += ((len(kpis) + per - 1) // per) * 86 + 6
    half = (w - 38) / 2

    def panel_box(x, yy, pw, ph, ptitle):
        out.append(f'<rect class="card" x="{x:.1f}" y="{yy:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="10"/>'
                   f'<text class="pt" x="{x+12:.1f}" y="{yy+22:.1f}">{E(ptitle)}</text>')

    def draw_donut(x, yy, pw, d):
        dt, items, center = d
        ph = max(200, 70 + 24 * len(items)); panel_box(x, yy, pw, ph, dt)
        tot = sum(n for _, n, _ in items) or 1; cx, cy, r, rw = x + 80, yy + 30 + (ph - 30) / 2, 56, 24; a = -math.pi / 2
        for lab, n, col in items:
            f = n / tot
            if not n: continue
            if f >= 0.9999:
                out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="none" stroke="{col}" stroke-width="{rw}"><title>{E(lab)}: {n}</title></circle>'); continue
            b = a + 2 * math.pi * f; large = 1 if f > 0.5 else 0
            x1, y1, x2, y2 = cx + r * math.cos(a), cy + r * math.sin(a), cx + r * math.cos(b), cy + r * math.sin(b)
            out.append(f'<path d="M{x1:.1f},{y1:.1f} A{r},{r} 0 {large} 1 {x2:.1f},{y2:.1f}" fill="none" stroke="{col}" stroke-width="{rw}"><title>{E(lab)}: {n} ({f:.0%})</title></path>')
            a = b
        out.append(f'<text class="big" x="{cx:.1f}" y="{cy+6:.1f}" text-anchor="middle">{E(center)}</text>')
        ly = cy - 12 * len(items) + 14
        for i, (lab, n, col) in enumerate(items):
            yy2 = ly + i * 24
            out.append(f'<rect x="{x+150:.1f}" y="{yy2-11:.1f}" width="12" height="12" rx="3" fill="{col}"/>'
                       f'<text class="v" x="{x+168:.1f}" y="{yy2:.1f}">{n} · {n/tot:.0%}</text>'
                       f'<text class="l" x="{x+244:.1f}" y="{yy2:.1f}">{E(lab)}</text>')
        return ph

    def draw_hbars(x, yy, pw, p):
        _, pt, items = p; row = 26; ph = 40 + row * len(items) + 8; panel_box(x, yy, pw, ph, pt)
        items = [(it[0], it[1], it[2] if len(it) > 2 else '') for it in items]
        labw = min(pw * 0.5, max(60, 6.6 * max(len(l) for l, _, _ in items) + 12)); mx = max(n for _, n, _ in items) or 1; bw = pw - labw - 64
        for i, (lab, n, unit) in enumerate(items):
            ry = yy + 36 + i * row; bl = bw * n / mx; col = SRC_PAL[i % len(SRC_PAL)]
            out.append(f'<text class="l" x="{x+labw:.1f}" y="{ry+14:.1f}" text-anchor="end">{E(lab)}</text>'
                       f'<rect x="{x+labw+8:.1f}" y="{ry+2:.1f}" width="{max(bl,2):.1f}" height="16" rx="4" fill="{col}"><title>{E(lab)}: {_fmt(n)}{E(unit)}</title></rect>'
                       f'<text class="v" x="{x+labw+14+bl:.1f}" y="{ry+15:.1f}">{_fmt(n)}{E(unit)}</text>')
        return ph

    def draw_groups(x, yy, pw, p):
        _, pt, groups = p; row = 44
        leg = []
        for _, parts in groups:
            for lab, n, col in parts:
                if (lab, col) not in leg: leg.append((lab, col))
        lrows, lx = 1, 0
        for lab, _ in leg:
            wv = 20 + 6.6 * len(lab) + 14
            if lx + wv > pw - 24: lrows += 1; lx = 0
            lx += wv
        ph = 40 + row * len(groups) + 4 + lrows * 18 + 4; panel_box(x, yy, pw, ph, pt)
        bw = pw - 24
        ly, lx = yy + 36 + row * len(groups) + 10, 0
        for lab, col in leg:
            wv = 20 + 6.6 * len(lab) + 14
            if lx + wv > pw - 24: ly += 18; lx = 0
            out.append(f'<rect x="{x+12+lx:.1f}" y="{ly-9:.1f}" width="10" height="10" rx="2" fill="{col}"/>'
                       f'<text class="s" x="{x+26+lx:.1f}" y="{ly:.1f}">{E(lab)}</text>')
            lx += wv
        for i, (g, parts) in enumerate(groups):
            ry = yy + 36 + i * row; tot = sum(n for _, n, _ in parts) or 1; gx = x + 12
            out.append(f'<text class="l" x="{gx:.1f}" y="{ry+11:.1f}">{E(g)} — {tot}</text>')
            for lab, n, col in parts:
                if not n: continue
                ww = bw * n / tot
                out.append(f'<rect x="{gx:.1f}" y="{ry+16:.1f}" width="{ww:.1f}" height="18" fill="{col}"><title>{E(g)} · {E(lab)}: {n}</title></rect>')
                if ww > 26: out.append(f'<text class="v" x="{gx+ww/2:.1f}" y="{ry+29:.1f}" text-anchor="middle" style="fill:#fff">{n}</text>')
                gx += ww
        return ph

    draw = {'hbars': draw_hbars, 'groups': draw_groups}
    # row 1: donut (left) + first panel (right)
    h1 = draw_donut(14, y, half, donut)
    rest = list(panels)
    if rest:
        p = rest.pop(0); h2 = draw[p[0]](24 + half, y, half, p); y += max(h1, h2) + 10
    else: y += h1 + 10
    while rest:
        if len(rest) >= 2:
            a_, b_ = rest.pop(0), rest.pop(0)
            ha = draw[a_[0]](14, y, half, a_); hb = draw[b_[0]](24 + half, y, half, b_); y += max(ha, hb) + 10
        else:
            p = rest.pop(0); y += draw[p[0]](14, y, w - 28, p) + 10
    h = y + 22
    desc = title + '. ' + '; '.join(f'{lab} {v[0] if isinstance(v, tuple) else v}' for v, lab, _ in kpis) + '. ' + \
        donut[0] + ': ' + ', '.join(f'{lab} {n}' for lab, n, _ in donut[1]) + '. ' + \
        ' '.join(p[1] + ': ' + (', '.join(f'{it[0]} {_fmt(it[1])}{it[2] if len(it) > 2 else ""}' for it in p[2]) if p[0] == 'hbars' else
                 '; '.join(g + ' ' + ', '.join(f'{l} {n}' for l, n, _ in parts) for g, parts in p[2])) + '.' for p in panels)
    return S._wrap(w, h, title, ''.join(out), source, desc)


def dual_bars(title, labels, a_name, a_vals, b_name, b_vals, unit='', source=None, w=760, labw=200, colors=None):
    """Two horizontal bars per label (series A and B); each series is scaled to its OWN maximum
    so a small-count column stays readable next to a large one. Value printed at each bar end."""
    cols = colors or [PAL[0], PAL[1]]
    k = 2; bh = 13; gap = 4; grp = k * bh + 14; top = 60
    h = top + grp * len(labels) + 18; out = []
    for j, nm in enumerate((a_name, b_name)):
        out.append(f'<rect x="{14 + j * 170}" y="34" width="12" height="12" rx="2" fill="{cols[j]}"/>'
                   f'<text class="s" x="{30 + j * 170}" y="44">{E(str(nm))}</text>')
    pw = w - labw - 76; mx_a = max(a_vals) or 1; mx_b = max(b_vals) or 1
    for i, lab in enumerate(labels):
        y0 = top + i * grp
        out.append(f'<text class="l" x="{labw - 8}" y="{y0 + k * bh / 2 + 4:.1f}" text-anchor="end">{E(str(lab))}</text>')
        for j, (v, mx) in enumerate(((a_vals[i], mx_a), (b_vals[i], mx_b))):
            bl = max(2, pw * v / mx); y = y0 + j * (bh + gap); c = cols[j]
            out.append(f'<rect x="{labw}" y="{y}" width="{bl:.1f}" height="{bh}" rx="2" fill="{c}">'
                       f'<title>{E(str(lab))} · {E(str((a_name, b_name)[j]))}: {_fmt(v)}{E(unit)}</title></rect>')
            out.append(f'<text class="v" x="{labw + bl + 5:.1f}" y="{y + bh - 2}">{_fmt(v)}{E(unit)}</text>')
    desc = f'{title}: ' + '; '.join(f'{lab} {a_name} {_fmt(a)}{unit}, {b_name} {_fmt(b)}{unit}' for lab, a, b in zip(labels, a_vals, b_vals))
    return _wrapx(w, h, title, ''.join(out), source, desc)

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))

    def out(name, svg):
        S.save(os.path.join(here, name), svg)
        print('wrote', name)

    # ================= visual dashboards (Batch 2A, 2027-01-03) =================
    # Every count is computed at run time from the repository tree (webapp/*.php,
    # camera/*/dataset, mysql/sbdb-*.sql, sensor/, doc/, tests/). No new measurement.
    import re, glob as _glob, collections

    repo_root = os.path.join(here, '..', '..')

    def read(rel):
        return open(os.path.join(repo_root, rel), encoding='utf-8', errors='replace').read()

    webapp_dir = os.path.join(repo_root, 'webapp')
    php_files = sorted(f for f in os.listdir(webapp_dir) if f.endswith('.php'))
    php_lines = sum(read('webapp/' + f).count('\n') + 1 for f in php_files)
    groups = collections.Counter(f.split('_')[0].split('.')[0] for f in php_files)
    main_groups = [('popup', groups['popup']), ('audio', groups['audio']), ('event', groups['event']), ('user', groups['user'])]
    other_groups = len(php_files) - sum(n for _, n in main_groups)

    cam = collections.OrderedDict()
    for kind in ('hog', 'ssd'):
        base = os.path.join(repo_root, 'camera', 'opencv-face-recognition-' + kind, 'dataset')
        for d in sorted(os.listdir(base)):
            p = os.path.join(base, d)
            if os.path.isdir(p):
                cam[kind + '/' + d] = len([f for f in os.listdir(p) if f.lower().endswith(('.jpg', '.png', '.jpeg'))])
    hog_total = sum(v for k, v in cam.items() if k.startswith('hog/'))
    ssd_total = sum(v for k, v in cam.items() if k.startswith('ssd/'))

    def dump_rows(rel):
        counts = collections.defaultdict(int); cur = None
        for ln in read(rel).split('\n'):
            m = re.match(r'INSERT INTO `([^`]+)`', ln)
            if m:
                cur = m.group(1); continue
            if cur and ln.startswith("('"):
                counts[cur] += 1
            if cur and ln.rstrip().endswith(';'):
                cur = None
        return dict(counts)

    sql_files = sorted(f for f in os.listdir(os.path.join(repo_root, 'mysql')) if f.endswith('.sql'))
    filled = [(f, dump_rows('mysql/' + f)) for f in sql_files]
    filled = [(f, d) for f, d in filled if sum(d.values()) > 0]
    last_dump, last_rows = filled[-1]

    doc_files = [os.path.join(dp, f) for dp, _, fs in os.walk(os.path.join(repo_root, 'doc')) for f in fs]
    doc_md = [p for p in doc_files if p.endswith('.md')]
    doc_text_lines = sum(open(p, encoding='utf-8', errors='replace').read().count('\n') + 1 for p in doc_files if p.endswith(('.md', '.txt')))
    wavs = sorted(f for f in os.listdir(os.path.join(repo_root, 'sensor', 'pir_sound', 'wav')) if f.endswith('.wav'))
    n_tests = 1 if os.path.isdir(os.path.join(repo_root, 'tests')) else 0

    # 1) dashboard
    svg = dashboard(
        'Golden Time — 스마트팩토리 무인 자동 관리 시스템 대시보드',
        'leemgs/golden-time · Raspberry Pi 3 + PIR 센서 + PHP 웹앱(33파일) + MySQL sbdb · README·코드·덤프 직접 집계',
        [
            ('%d' % len(php_files), 'PHP 파일 (webapp/)', '%s줄 · 팝업 popup %d' % (format(php_lines, ','), groups['popup'])),
            ('3', 'DB 테이블 (sbdb)', 'audio_table · event_table · store_info'),
            ('%d' % len(wavs), 'PIR 알림 WAV (sensor/pir_sound)', ', '.join(w.replace('.wav', '') for w in wavs[:3]) + ' …'),
            ('%d' % last_rows.get('audio_table', 0), 'audio_table 행 (%s-%s 덤프)' % (last_dump[9:11], last_dump[11:13]), last_dump),
            ('%d / %d' % (hog_total, ssd_total), '얼굴 이미지 HOG / SSD', 'camera/*/dataset/'),
            ('%d' % len(doc_md), 'doc/ Markdown 문서', 'doc/ %d파일 · %s줄' % (len(doc_files), format(doc_text_lines, ','))),
        ],
        ('webapp PHP %d개 모듈 구성 (산출)' % len(php_files), [
            ('popup', groups['popup'], BLUE), ('audio', groups['audio'], GREEN), ('event', groups['event'], AMBER),
            ('user', groups['user'], '#7c3aed'), ('home·menu·설정', other_groups, GREY),
        ], str(len(php_files))),
        [
            ('hbars', 'camera 얼굴 데이터셋 이미지 (장, 산출)', [(k, v) for k, v in cam.items()]),
            ('hbars', 'MySQL 덤프별 기록 행 수 (행, 산출)', [
                ('%s-%s audio_table' % (f[9:11], f[11:13]), d.get('audio_table', 0)) for f, d in filled
            ] + [('%s-%s event_table' % (f[9:11], f[11:13]), d.get('event_table', 0)) for f, d in filled]
              + [('%s-%s store_info' % (f[9:11], f[11:13]), d.get('store_info', 0)) for f, d in filled]),
        ],
        'webapp/*.php %d개 · camera/*/dataset 이미지 %d장 · mysql/sbdb-*.sql INSERT 행 · sensor/ · doc/ 직접 집계'
        % (len(php_files), hog_total + ssd_total))
    out('goldentime-dashboard.svg', svg)

    # 2) system architecture — README, launcher.c, sensor/*.py, webapp/, google-speech-api.sh
    svg = flow('Golden Time — 시스템 아키텍처와 데이터 흐름', [
        ('Raspberry Pi 3', 'Raspbian · GPIO BOARD\nPIR 센서 GPIO 11\n(config_sensor.py)'),
        ('launcher (C)', 'gcc launcher.c로 빌드\ndaemon-reload\nrestart apache2\n→ detector.py 포그라운드'),
        ('detector.py', 'Python 2 · RPi.GPIO\n모션 감지(1) → 오늘 폴더\naudio/<YYYYMMDD>/'),
        ('시간 매칭', 'YYYYMMDDHHMM.m4a 파일명\n현재 시각 10분 단위 내림\n→ +0~9분 창이면 재생'),
        ('음성 재생', 'cvlc -A alsa,none\n재생 후 bell_number +1\n(module_play.py UPDATE)'),
        ('웹앱 (Apache)', 'PHP %d파일 · webapp/\n음성·이벤트 업로드/목록\n로그인·회원가입' % len(php_files)),
        ('MySQL sbdb', 'audio_table\nevent_table · store_info\nDB_PASSWORD 환경변수'),
        ('Google Speech API', 'google-speech-api.sh\n업로드 음성 → 텍스트\n(선택 단계)'),
        ('문서 doc/', '%d파일 · %s줄\nRPi3 설치·Speech API\nGrafana·vi 매뉴얼' % (len(doc_files), format(doc_text_lines, ','))),
    ], source='README.md · launcher.c · sensor/detector.py · sensor/module_play.py · webapp/webapp_config.php · mysql/sbdb-*.sql', w=760, per=4)
    out('goldentime-architecture.svg', svg)

    # 3) camera face-recognition pipelines — camera/* README, shell scripts, filenames
    hog_parts = [(k.split('/')[1], v) for k, v in cam.items() if k.startswith('hog/')]
    svg = flow('Golden Time — 얼굴 인식 실험 두 갈래 (HOG · SSD+OpenFace)', [
        ('데이터 수집', 'build_face_dataset.py\nsearch_bing_api.py\nhaarcascade_frontalface'),
        ('HOG 데이터셋', 'dataset/ %d장\n%s %d · %s %d\n%s %d' % ((hog_total,) + tuple(x for kv in hog_parts[:3] for x in kv))),
        ('HOG 인코딩', 'encode_faces.py\nface_recognition · hog\n→ encodings.pickle'),
        ('HOG 실행', 'pi_face_recognition.py\n01-encoding.sh\n→ 02-run.sh'),
        ('SSD 데이터셋', 'dataset/ %d장 (6 신원)\nadrian·trisha·unknown' % ssd_total),
        ('SSD 임베딩', 'extract_embeddings.py\nres10_300x300_ssd +\nopenface_nn4.small2.v1'),
        ('SSD 학습', 'train_model.py\n→ le.pickle\n· recognizer.pickle'),
        ('SSD 실행', 'recognize.py\nrecognize_video.py\n03-run-camera.sh 등 4개'),
    ], source='camera/opencv-face-recognition-{hog,ssd}/ 스크립트·dataset 폴더 직접 집계 · camera/build-face-dataset/README.md', w=760, per=4)
    out('goldentime-camera-pipeline.svg', svg)

    # 4) repository composition (counted at run time, docs excluded)
    def area_of(rel):
        return rel.split(os.sep)[0] if os.sep in rel else '(root)'

    areas = collections.OrderedDict((k, [0, 0]) for k in ['webapp', 'doc', 'camera', 'mysql', 'trash', 'sensor', '(root)', 'tests'])
    for root, dirs, files in os.walk(repo_root):
        dirs[:] = [d for d in dirs if d not in ('.git', 'docs', '__pycache__')]
        for f in files:
            rel = os.path.relpath(os.path.join(root, f), repo_root)
            a = area_of(rel)
            if a not in areas:
                continue
            areas[a][0] += 1
            if f.lower().endswith(('.php', '.py', '.c', '.sh', '.md', '.txt', '.sql', '.html', '.css')):
                areas[a][1] += open(os.path.join(root, f), encoding='utf-8', errors='replace').read().count('\n') + 1
    names = ['webapp/', 'doc/', 'camera/ (스크립트)', 'mysql/', 'trash/', 'sensor/', '(root)', 'tests/']
    labels = [names[i] for i, k in enumerate(areas) if areas[k][0] > 0]
    fa = [v[0] for k, v in areas.items() if v[0] > 0]
    la = [v[1] for k, v in areas.items() if v[0] > 0]
    svg = dual_bars('저장소 구성 — 영역별 파일 수와 텍스트 줄 수 (산출)', labels, '파일 수', fa, '텍스트 줄 수', la,
        source='트리를 직접 세어 산출(2027-01-03 dd11ea1; .git·docs·pic/fonts/audio/assets 제외). 줄 수는 .php/.py/.c/.sh/.md/.txt/.sql/.html/.css만(camera는 모델·XML·이미지 제외) · 각 계열 자기 최댓값 정규화',
        w=760, labw=200)
    out('goldentime-repo-map.svg', svg)
