"""The page's pieces: the audit's stylesheet, and small helpers for figures, tables and clips."""
import html as H

STYLE = """
  :root { --cream: #faf6f0; --paper: #fffcf7; --charcoal: #241f1d; --text: #3a332f; --text-soft: #6b615a;
          --line: #e4d9cc; --gold: #b08d57; --sage: #6f7f63; --rust: #a4553f; --slate: #4f6274; --grid: #ece3d7;
          --ink: #241f1d; --ink2: #a4553f; }
  @media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
          --cream: #1d1a18; --paper: #262220; --charcoal: #f3ece4; --text: #ddd4ca; --text-soft: #a99e93;
          --line: #3d3631; --grid: #332d29; --ink: #f3ece4; --ink2: #e08a70; --slate: #8fa6bd; --rust: #e08a70; --sage: #9fb38f; } }
  :root[data-theme="dark"] { --cream: #1d1a18; --paper: #262220; --charcoal: #f3ece4; --text: #ddd4ca; --text-soft: #a99e93;
          --line: #3d3631; --grid: #332d29; --ink: #f3ece4; --ink2: #e08a70; --slate: #8fa6bd; --rust: #e08a70; --sage: #9fb38f; }
  * { box-sizing: border-box; }
  body { background: var(--cream); color: var(--text); font: 16px/1.55 system-ui, sans-serif; margin: 0; padding: 24px 16px 64px; }
  main { max-width: 1060px; margin: 0 auto; }
  h1 { color: var(--charcoal); font-size: 1.7rem; margin: 0 0 4px; }
  h2 { color: var(--charcoal); font-size: 1.2rem; margin: 36px 0 8px; border-top: 1px solid var(--line); padding-top: 20px; }
  h3 { color: var(--charcoal); font-size: 1rem; margin: 18px 0 6px; }
  p { margin: 8px 0; max-width: 78ch; }
  .soft { color: var(--text-soft); }
  .tag { font-size: 0.72rem; letter-spacing: 0.07em; text-transform: uppercase; font-weight: 600; }
  .numbers { color: var(--slate); } .judgement { color: var(--rust); } .decide { color: var(--sage); }
  .box { background: var(--paper); border: 1px solid var(--line); border-radius: 10px; padding: 14px 16px; margin: 12px 0; }
  .box.numbers-box { border-left: 4px solid var(--slate); } .box.judgement-box { border-left: 4px solid var(--rust); }
  .box.decide-box { border-left: 4px solid var(--sage); }
  .box ul, .box ol { margin: 6px 0; padding-left: 20px; } .box li { margin: 5px 0; }
  table { border-collapse: collapse; width: 100%; background: var(--paper); font-size: 0.86rem; }
  th, td { padding: 5px 8px; border-bottom: 1px solid var(--line); text-align: left; vertical-align: top; }
  th { color: var(--charcoal); font-weight: 600; }
  td.n { font-variant-numeric: tabular-nums; text-align: right; white-space: nowrap; }
  td.hot { color: var(--rust); font-weight: 600; }
  .scroll { overflow-x: auto; border: 1px solid var(--line); border-radius: 10px; margin: 10px 0; }
  .figs { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 10px; margin: 10px 0; }
  .fig { background: var(--paper); border: 1px solid var(--line); border-radius: 8px; padding: 6px; font-size: 0.78rem; }
  .fig svg { width: 100%; height: auto; display: block; }
  .fig .cap { color: var(--text-soft); margin-top: 3px; line-height: 1.3; }
  .fig audio { width: 100%; height: 28px; margin-top: 4px; }
  .clips { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 8px; margin: 8px 0; }
  .clip { background: var(--paper); border: 1px solid var(--line); border-radius: 8px; padding: 6px 8px; font-size: 0.82rem; }
  .clip audio { width: 100%; height: 30px; margin-top: 3px; }
  nav { font-size: 0.9rem; margin: 10px 0 0; } nav a { color: var(--slate); margin-right: 12px; }
  code { font-size: 0.86em; }
  @media (max-width: 600px) { .figs { grid-template-columns: repeat(2, 1fr); } }
"""

def esc(s): return H.escape(str(s))

def xy_svg(points, scale=None, size=150, label=""):
    """An X-Y figure: the left across, the right up, the graticule's centre lines faint."""
    if not points: return ""
    m = scale or max(1e-6, max(max(abs(a), abs(b)) for a, b in points)) * 1.08
    h = size / 2
    pts = " ".join("%.1f,%.1f" % (h + a / m * h, h - b / m * h) for a, b in points)
    return ('<svg viewBox="0 0 %d %d" role="img" aria-label="%s"><rect width="%d" height="%d" fill="none"/>'
            '<line x1="%g" y1="0" x2="%g" y2="%d" stroke="var(--grid)"/><line x1="0" y1="%g" x2="%d" y2="%g" stroke="var(--grid)"/>'
            '<polyline points="%s" fill="none" stroke="var(--ink)" stroke-width="0.9" stroke-linejoin="round"/></svg>'
            % (size, size, esc(label), size, size, h, h, size, h, size, h, pts))

def curve_svg(curves, w=220, hgt=150, label="", ymin=-1, ymax=1):
    """Curves over -1..1: each a list of y over evenly spaced x, the first in the main ink, the rest fainter."""
    out = ['<svg viewBox="0 0 %d %d" role="img" aria-label="%s">' % (w, hgt, esc(label)),
           '<line x1="%g" y1="0" x2="%g" y2="%d" stroke="var(--grid)"/>' % (w / 2, w / 2, hgt),
           '<line x1="0" y1="%g" x2="%d" y2="%g" stroke="var(--grid)"/>' % (hgt * ymax / (ymax - ymin), w, hgt * ymax / (ymax - ymin))]
    inks = ["var(--ink)", "var(--gold)", "var(--sage)", "var(--rust)"]
    for i, ys in enumerate(curves):
        n = len(ys) - 1
        pts = " ".join("%.1f,%.1f" % (w * k / n, hgt * (ymax - max(ymin, min(ymax, y))) / (ymax - ymin)) for k, y in enumerate(ys))
        out.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="1.4"/>' % (pts, inks[i % 4]))
    return "".join(out) + "</svg>"

def fig(svg, cap, audio=None):
    a = '<audio controls preload="none" src="%s"></audio>' % esc(audio) if audio else ""
    return '<div class="fig">%s<div class="cap">%s</div>%s</div>' % (svg, cap, a)

def clip(label, audio):
    return '<div class="clip"><div>%s</div><audio controls preload="none" src="%s"></audio></div>' % (label, esc(audio))

def table(head, rows, numeric=None, hot=None):
    """rows of cells; numeric columns right-aligned; `hot(r, c, v)` marks a cell."""
    numeric = numeric or set()
    out = ['<div class="scroll"><table><thead><tr>' + "".join("<th>%s</th>" % h for h in head) + "</tr></thead><tbody>"]
    for r, row in enumerate(rows):
        cells = []
        for c, v in enumerate(row):
            cls = []
            if c in numeric: cls.append("n")
            if hot and hot(r, c, v): cls.append("hot")
            cells.append('<td%s>%s</td>' % (' class="%s"' % " ".join(cls) if cls else "", v))
        out.append("<tr>" + "".join(cells) + "</tr>")
    return "".join(out) + "</tbody></table></div>"

def n(v, d=1):
    if v is None: return "-"
    if isinstance(v, bool): return "yes" if v else "no"
    s = ("%." + str(d) + "f") % v
    return s[1:] if s.startswith("-") and float(s) == 0 else s   # no "-0"
