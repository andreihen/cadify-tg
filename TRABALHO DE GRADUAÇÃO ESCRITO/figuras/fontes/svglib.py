"""Pequena biblioteca para desenhar diagramas em SVG (BPMN/UML/DER)."""
from html import escape

FONT = "Arial, Helvetica, sans-serif"


class SVG:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.parts = []

    def add(self, s):
        self.parts.append(s)

    # ---------- texto ----------
    def text(self, x, y, s, size=13, anchor="middle", weight="normal", italic=False, color="#111", lh=None):
        lines = str(s).split("\n")
        lh = lh or size * 1.25
        y0 = y - (len(lines) - 1) * lh / 2
        style = "font-style:italic;" if italic else ""
        for i, ln in enumerate(lines):
            self.add(f'<text x="{x}" y="{y0 + i * lh + size * 0.35:.1f}" font-family="{FONT}" font-size="{size}" '
                     f'text-anchor="{anchor}" font-weight="{weight}" fill="{color}" style="{style}">{escape(ln)}</text>')

    def vtext(self, x, y, s, size=14, weight="bold"):
        self.add(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
                 f'text-anchor="middle" transform="rotate(-90 {x} {y})">{escape(s)}</text>')

    # ---------- formas ----------
    def rect(self, x, y, w, h, label="", rx=8, fill="#ffffff", stroke="#222", sw=1.4, size=13, dash=None, weight="normal"):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
        if label:
            self.text(x + w / 2, y + h / 2, label, size=size, weight=weight)

    def crect(self, cx, cy, w, h, label="", **kw):
        self.rect(cx - w / 2, cy - h / 2, w, h, label, **kw)
        return (cx - w / 2, cy - h / 2, w, h)

    def ellipse(self, cx, cy, rx, ry, label="", size=13, fill="#ffffff"):
        self.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="#222" stroke-width="1.4"/>')
        if label:
            self.text(cx, cy, label, size=size)

    def circle(self, cx, cy, r, fill="#ffffff", sw=1.6, stroke="#222"):
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def diamond(self, cx, cy, w=60, h=60, label="", size=12, fill="#ffffff", inner=None):
        pts = f"{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}"
        self.add(f'<polygon points="{pts}" fill="{fill}" stroke="#222" stroke-width="1.4"/>')
        if inner:
            self.text(cx, cy, inner, size=18, weight="bold")
        if label:
            self.text(cx, cy, label, size=size)

    def actor(self, cx, top, label):
        self.circle(cx, top + 12, 12, sw=1.6)
        self.add(f'<path d="M{cx},{top + 24} L{cx},{top + 58} M{cx - 22},{top + 36} L{cx + 22},{top + 36} '
                 f'M{cx},{top + 58} L{cx - 18},{top + 84} M{cx},{top + 58} L{cx + 18},{top + 84}" '
                 f'stroke="#222" stroke-width="1.6" fill="none"/>')
        self.text(cx, top + 102, label, size=13, weight="bold")

    # ---------- linhas ----------
    def path(self, pts, arrow="filled", dash=None, label=None, lpos=None, lsize=12, start=None, sw=1.3, lanchor="middle", lbg=True):
        d = "M" + " L".join(f"{x},{y}" for x, y in pts)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        me = {"filled": "url(#af)", "open": "url(#ao)", "tri": "url(#at)", None: None}[arrow]
        ms = {"diamond": "url(#ad)", None: None}[start]
        m = (f' marker-end="{me}"' if me else "") + (f' marker-start="{ms}"' if ms else "")
        self.add(f'<path d="{d}" fill="none" stroke="#222" stroke-width="{sw}"{da}{m}/>')
        if label:
            if lpos is None:
                (x1, y1), (x2, y2) = pts[len(pts) // 2 - 1], pts[len(pts) // 2]
                lpos = ((x1 + x2) / 2, (y1 + y2) / 2 - 10)
            if lbg:
                lines = label.split("\n")
                wmax = max(len(l) for l in lines) * lsize * 0.52
                hh = len(lines) * lsize * 1.25
                x0 = lpos[0] - (wmax / 2 if lanchor == "middle" else (0 if lanchor == "start" else wmax))
                self.add(f'<rect x="{x0 - 3:.1f}" y="{lpos[1] - hh / 2 - 2:.1f}" width="{wmax + 6:.1f}" height="{hh + 4:.1f}" fill="#ffffff" opacity="0.92"/>')
            self.text(lpos[0], lpos[1], label, size=lsize, anchor=lanchor)

    # ---------- caixa de classe / tabela ----------
    def classbox(self, x, y, w, title, attrs, ops=None, stereotype=None, size=12, rowh=17, fill="#ffffff", head="#e8edf6"):
        hh = 28 + (14 if stereotype else 0)
        h1 = len(attrs) * rowh + 10
        h2 = (len(ops) * rowh + 10) if ops is not None else 0
        h = hh + h1 + h2
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="#222" stroke-width="1.4"/>')
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{hh}" fill="{head}" stroke="#222" stroke-width="1.4"/>')
        if stereotype:
            self.text(x + w / 2, y + 12, stereotype, size=11, italic=True)
            self.text(x + w / 2, y + 30, title, size=13, weight="bold")
        else:
            self.text(x + w / 2, y + hh / 2, title, size=13, weight="bold")
        for i, a in enumerate(attrs):
            self.text(x + 8, y + hh + 5 + rowh * (i + 0.5), a, size=size, anchor="start")
        if ops is not None:
            yo = y + hh + h1
            self.add(f'<line x1="{x}" y1="{yo}" x2="{x + w}" y2="{yo}" stroke="#222" stroke-width="1.2"/>')
            for i, o in enumerate(ops):
                self.text(x + 8, yo + 5 + rowh * (i + 0.5), o, size=size, anchor="start")
        return (x, y, w, h)

    def tablebox(self, x, y, w, title, cols, rowh=19):
        """cols: lista de (nome, tipo, chave)."""
        hh = 26
        h = hh + len(cols) * rowh + 4
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#ffffff" stroke="#222" stroke-width="1.5"/>')
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{hh}" fill="#e8edf6" stroke="#222" stroke-width="1.5"/>')
        self.text(x + w / 2, y + hh / 2, title, size=13, weight="bold")
        for i, (n, t, k) in enumerate(cols):
            cy = y + hh + 2 + rowh * (i + 0.5)
            self.text(x + 8, cy, k, size=11, anchor="start", weight="bold", color="#1f3b73")
            self.text(x + 42, cy, n, size=12, anchor="start", weight="bold" if k == "PK" else "normal")
            self.text(x + w - 8, cy, t, size=11, anchor="end", color="#444")
        return (x, y, w, h)

    def render(self):
        defs = ('<defs>'
                '<marker id="af" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse">'
                '<path d="M0,0 L10,5 L0,10 z" fill="#222"/></marker>'
                '<marker id="ao" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="10" markerHeight="10" orient="auto-start-reverse">'
                '<path d="M0,0 L10,5 L0,10" fill="none" stroke="#222" stroke-width="1.3"/></marker>'
                '<marker id="at" viewBox="0 0 12 12" refX="12" refY="6" markerWidth="14" markerHeight="14" orient="auto-start-reverse">'
                '<path d="M0,0 L12,6 L0,12 z" fill="#ffffff" stroke="#222" stroke-width="1.2"/></marker>'
                '<marker id="ad" viewBox="0 0 16 10" refX="1" refY="5" markerWidth="16" markerHeight="10" orient="auto-start-reverse">'
                '<path d="M1,5 L8,0 L15,5 L8,10 z" fill="#222"/></marker>'
                '</defs>')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">'
                f'<rect width="100%" height="100%" fill="#ffffff"/>{defs}{"".join(self.parts)}</svg>')

    def save_html(self, path):
        with open(path, "w", encoding="utf-8") as f:
            f.write('<!DOCTYPE html><html><head><meta charset="utf-8"><style>html,body{margin:0;padding:0;background:#fff}'
                    'svg{display:block}</style></head><body>' + self.render() + '</body></html>')
