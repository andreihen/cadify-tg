# -*- coding: utf-8 -*-
"""Insere o Capítulo 3 (3.2-3.12) no document.xml do TG."""
import sys, os, copy, re, shutil
from lxml import etree
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import conteudo6 as C

UN = sys.argv[1]            # pasta descompactada do docx
FIGS = sys.argv[2]          # pasta com os PNG
DOC = os.path.join(UN, "word", "document.xml")
RELS = os.path.join(UN, "word", "_rels", "document.xml.rels")

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
ns = {"w": W}
q = lambda t: f"{{{W}}}{t}"
XS = "{http://www.w3.org/XML/1998/namespace}space"

tree = etree.parse(DOC)
body = tree.getroot().find("w:body", ns)
txt = lambda p: "".join(t.text or "" for t in p.iter(q("t")))


def find_top(pred):
    r = [p for p in body.findall("w:p", ns) if pred(txt(p))]
    assert len(r) == 1, (len(r), [txt(x)[:40] for x in r])
    return r[0]


# ---------- modelos de parágrafo ----------
T_H2 = find_top(lambda s: s.strip() == "2.2 Matriz SWOT")
T_BODY = find_top(lambda s: s.startswith("A elicitação possui importância"))
T_CAP = find_top(lambda s: s.startswith("Quadro 1 – Matriz SWOT"))
T_FONTE = find_top(lambda s: s.strip() == "Fonte: Elaborado pelo autor (2026)." and True) if False else None
fontes = [p for p in body.findall("w:p", ns) if txt(p).strip() == "Fonte: Elaborado pelo autor (2026)."]
T_FONTE = fontes[0]
T_FIG = [p for p in body.findall("w:p", ns) if p.find(".//w:drawing", ns) is not None][0]


def para_from(tpl, text, run_idx=0, bold=None):
    p = copy.deepcopy(tpl)
    for bm in p.findall(".//w:bookmarkStart", ns) + p.findall(".//w:bookmarkEnd", ns):
        bm.getparent().remove(bm)
    runs = p.findall("w:r", ns)
    r0 = [r for r in runs if r.find("w:t", ns) is not None][run_idx]
    for r in runs:
        if r is not r0:
            p.remove(r)
    t = r0.find("w:t", ns)
    t.text = text
    t.set(XS, "preserve")
    return p


def h2(text):
    p = para_from(T_H2, text)
    ppr = p.find("w:pPr", ns)
    for old_kn in ppr.findall("w:keepNext", ns):
        ppr.remove(old_kn)
    if True:
        kn = etree.Element(q("keepNext"))
        ps = ppr.find("w:pStyle", ns)
        ppr.insert(1 if ps is not None else 0, kn)
    return p


def body_p(text):
    return para_from(T_BODY, text)


def cap_p(text):
    p = para_from(T_CAP, text)
    ppr = p.find("w:pPr", ns)
    kn = etree.Element(q("keepNext"))
    ps = ppr.find("w:pStyle", ns)
    ppr.insert(1 if ps is not None else 0, kn)
    return p


def fonte_p(text):
    return para_from(T_FONTE, text)


# ---------- imagens ----------
rels = etree.parse(RELS)
rroot = rels.getroot()
RNS = rroot.nsmap[None]
ids = [int(re.sub(r"\D", "", r.get("Id"))) for r in rroot]
next_rid = [max(ids) + 1]
next_doc = [400]
MAXW, MAXH = 5760000, 6900000


def fig_p(name, rotate):
    src = os.path.join(FIGS, name + ".png")
    img = Image.open(src)
    if rotate:
        img = img.rotate(90, expand=True)
    dst_name = f"cap3_{name}.png"
    img.save(os.path.join(UN, "word", "media", dst_name))
    w, h = img.size
    sc = min(MAXW / w, (4600000 if "mobile" in name else MAXH) / h)
    cx, cy = int(w * sc), int(h * sc)
    rid = f"rId{next_rid[0]}"; next_rid[0] += 1
    el = etree.SubElement(rroot, f"{{{RNS}}}Relationship")
    el.set("Id", rid)
    el.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
    el.set("Target", f"media/{dst_name}")
    p = copy.deepcopy(T_FIG)
    ppr = p.find("w:pPr", ns)
    for old_sp in ppr.findall("w:spacing", ns) + ppr.findall("w:jc", ns) + ppr.findall("w:ind", ns):
        ppr.remove(old_sp)
    sp = etree.SubElement(ppr, q("spacing"))
    sp.set(q("before"), "0"); sp.set(q("after"), "0"); sp.set(q("line"), "240"); sp.set(q("lineRule"), "auto")
    kn = etree.Element(q("keepNext"))
    ps = ppr.find("w:pStyle", ns)
    ppr.insert(1 if ps is not None else 0, kn)
    ind = etree.SubElement(ppr, q("ind")); ind.set(q("left"), "0"); ind.set(q("right"), "0"); ind.set(q("firstLine"), "0")
    jc = etree.SubElement(ppr, q("jc")); jc.set(q("val"), "center")
    # jc precisa vir antes de rPr no pPr
    rpr = ppr.find("w:rPr", ns)
    if rpr is not None:
        ppr.remove(rpr); ppr.append(rpr)
    WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
    A = "http://schemas.openxmlformats.org/drawingml/2006/main"
    PIC = "http://schemas.openxmlformats.org/drawingml/2006/picture"
    for e in p.iter(f"{{{WP}}}extent", f"{{{A}}}ext"):
        e.set("cx", str(cx)); e.set("cy", str(cy))
    d = p.find(f".//{{{WP}}}docPr"); d.set("id", str(next_doc[0])); d.set("name", dst_name); next_doc[0] += 1
    p.find(f".//{{{PIC}}}cNvPr").set("name", dst_name)
    p.find(f".//{{{A}}}blip").set(f"{{{R}}}embed", rid)
    return p


# ---------- tabelas ----------
from xml.sax.saxutils import escape as esc


def run_xml(text, bold=False, sz=20):
    b = '<w:b w:val="1"/><w:bCs w:val="1"/>' if bold else ""
    return (f'<w:r><w:rPr>{b}<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>'
            f'<w:t xml:space="preserve">{esc(text)}</w:t></w:r>')


def cell_xml(width, paras, span=1, shade=None, sz=20, center=False):
    """paras: lista de listas de (texto, negrito)."""
    sh = f'<w:shd w:val="clear" w:color="auto" w:fill="{shade}"/>' if shade else ""
    gs = f'<w:gridSpan w:val="{span}"/>' if span > 1 else ""
    jc = "center" if center else "left"
    ps = ""
    for runs in paras:
        ps += (f'<w:p><w:pPr><w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/>'
               f'<w:ind w:left="0" w:firstLine="0"/><w:jc w:val="{jc}"/></w:pPr>'
               + "".join(run_xml(t, b, sz) for t, b in runs) + "</w:p>")
    return (f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/>{gs}{sh}<w:vAlign w:val="center"/></w:tcPr>{ps}</w:tc>')


def table_xml(widths, rows, header_rows=0):
    """rows: lista de linhas; cada linha é lista de dicts {paras, span, shade, center, sz}."""
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    brd = "".join(f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="000000"/>' for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
    out = (f'<w:tbl xmlns:w="{W}"><w:tblPr><w:tblW w:w="{sum(widths)}" w:type="dxa"/><w:jc w:val="center"/>'
           f'<w:tblBorders>{brd}</w:tblBorders><w:tblLayout w:type="fixed"/>'
           f'<w:tblCellMar><w:left w:w="70" w:type="dxa"/><w:right w:w="70" w:type="dxa"/></w:tblCellMar></w:tblPr>'
           f'<w:tblGrid>{grid}</w:tblGrid>')
    for ri, row in enumerate(rows):
        hdr = '<w:tblHeader/>' if ri < header_rows else ""
        out += f'<w:tr><w:trPr><w:cantSplit/>{hdr}</w:trPr>'
        ci = 0
        for c in row:
            span = c.get("span", 1)
            wdt = sum(widths[ci:ci + span]); ci += span
            out += cell_xml(wdt, c["paras"], span, c.get("shade"), c.get("sz", 20), c.get("center", False))
        out += "</w:tr>"
    out += "</w:tbl>"
    return etree.fromstring(out)


def C1(text, bold=False, **kw):
    lines = text.split("\n")
    return dict(paras=[[(l, bold)] for l in lines], **kw)


HDR = "D9D9D9"


def chk(opts, sel):
    return "  ".join(f"({'X' if o == sel else ' '}) {o}" for o in opts)


def rf_table():
    wd = [3300, 2300, 3471]
    rows = []
    for code, nome, cat, pri, desc in C.RF:
        rows.append([C1(f"{code} – {nome}", True, shade="F2F2F2"),
                     dict(paras=[[("Categoria:", True)], [(chk(["Oculto", "Evidente"], cat), False)]]),
                     dict(paras=[[("Prioridade:", True)], [(chk(["Altíssima", "Alta", "Média", "Baixa"], pri), False)]])])
        rows.append([dict(paras=[[("Descrição: ", True), (desc, False)]], span=3)])
    return table_xml(wd, rows)


def rnf_table():
    wd = [1750, 3720, 1300, 1150, 1151]
    rows = [[C1(t, True, shade=HDR, center=True) for t in ["Requisito", "Descrição", "Tipo", "Obrigatoriedade", "Permanência"]]]
    for code, nome, desc, tipo, obr, per in C.RNF:
        rows.append([C1(f"{code} – {nome}", True), C1(desc), C1(tipo, center=True),
                     dict(paras=[[(f"({'X' if obr == 'Desejável' else ' '}) Desejável", False)], [(f"({'X' if obr == 'Obrigatório' else ' '}) Obrigatório", False)]], sz=18),
                     dict(paras=[[(f"({'X' if per == 'Permanente' else ' '}) Permanente", False)], [(f"({'X' if per == 'Transitório' else ' '}) Transitório", False)]], sz=18)])
    return table_xml(wd, rows, header_rows=1)


def rn_table():
    rows = []
    for code, nome, desc in C.RN:
        rows.append([C1(f"{code} – {nome}", True, shade="F2F2F2")])
        rows.append([dict(paras=[[("Descrição: ", True), (desc, False)]])])
    return table_xml([9071], rows)


def uc_index():
    wd = [900, 3500, 2700, 1971]
    rows = [[C1(t, True, shade=HDR, center=True) for t in ["Código", "Caso de uso", "Atores", "Requisitos"]]]
    for code, nome, atores, rfs in C.UC:
        rows.append([C1(code, center=True), C1(nome), C1(atores), C1(", ".join(rfs))])
    return table_xml(wd, rows, header_rows=1)


def uc_spec(i):
    s = C.UC_SPECS[i]
    wd = [2100, 6971]
    L = lambda k, v: [C1(k, True, shade="F2F2F2"), v]
    rows = [[C1(f"Caso de Uso – {s['titulo']}", True, span=2, shade=HDR, center=True)],
            L("ID", C1(s["id"])), L("Descrição", C1(s["descricao"])), L("Ator Primário", C1(s["ator"])),
            L("Pré-condição", C1(s["pre"])), L("Cenário Principal", C1("\n".join(s["principal"]))),
            L("Pós-condição", C1(s["pos"])), L("Cenário Alternativo", C1("\n".join(s["alternativo"])))]
    return table_xml(wd, rows)


def matrix(cols, mapping, titulo):
    n = len(cols)
    first = 1150
    each = (9071 - first) // n
    wd = [first] + [each] * n
    wd[-1] += 9071 - sum(wd)
    rows = [[C1("", shade=HDR), C1(titulo, True, span=n, shade=HDR, center=True, sz=16)],
            [C1("Requisito", True, shade=HDR, center=True, sz=16)] + [C1(c[-2:], True, shade=HDR, center=True, sz=16) for c in cols]]
    for rf, *_ in C.RF:
        rows.append([C1(rf, True, center=True, sz=16)] + [C1("X" if c in mapping.get(rf, []) else "", center=True, sz=16) for c in cols])
    return table_xml(wd, rows, header_rows=2)


def build_blocks():
    out = []
    for b in C.B:
        k = b[0]
        if k == "h2": out.append(h2(b[1]))
        elif k == "p": out.append(body_p(b[1]))
        elif k == "cap": out.append(cap_p(b[1]))
        elif k == "fonte": out.append(fonte_p(b[1]))
        elif k == "fig": out.append(fig_p(b[1], b[2]))
        elif k == "tab": out.append(TABS[b[1]]())
        elif k == "code": out.append(code_table(b[1]))
        elif k == "rf_table": out.append(rf_table())
        elif k == "rnf_table": out.append(rnf_table())
        elif k == "rn_table": out.append(rn_table())
        elif k == "uc_index": out.append(uc_index())
        elif k == "uc_spec": out.append(uc_spec(b[1]))
        elif k == "matrix_rn":
            out.append(matrix([r[0] for r in C.RN], C.RF_RN, "Regras de Negócio (RN001 a RN017)"))
        elif k == "matrix_uc":
            inv = {}
            for code, _, _, rfs in C.UC:
                for rf in rfs: inv.setdefault(rf, []).append(code)
            out.append(matrix([u[0] for u in C.UC], inv, "Casos de Uso (UC01 a UC16)"))
        else:
            raise ValueError(k)
    return out




def tools_table():
    wd = [2150, 1250, 2000, 3671]
    rows = [[C1(t, True, shade=HDR, center=True) for t in ["Ferramenta", "Versão", "Licença", "Uso no projeto"]]]
    for a, v, l, u in C.FERRAMENTAS:
        rows.append([C1(a, True), C1(v, center=True), C1(l), C1(u)])
    return table_xml(wd, rows, header_rows=1)






def simple_table(widths, header, rows, centers=(), bold_first=True, last_bold=False, sz=18):
    out = [[C1(t, True, shade=HDR, center=True, sz=sz) for t in header]]
    for ri, r in enumerate(rows):
        lb = last_bold and ri == len(rows) - 1
        out.append([C1(str(v), (bold_first and ci == 0) or lb, center=(ci in centers), sz=sz) for ci, v in enumerate(r)])
    tbl = table_xml(widths, out, header_rows=1)
    if len(out) <= 16:  # quadros pequenos não se dividem entre páginas
        trs = tbl.findall("w:tr", ns)
        for tr in trs[:-1]:
            for pp in tr.iter(q("p")):
                ppr = pp.find("w:pPr", ns)
                if ppr is None:
                    ppr = etree.Element(q("pPr")); pp.insert(0, ppr)
                if ppr.find("w:keepNext", ns) is None:
                    ps = ppr.find("w:pStyle", ns)
                    ppr.insert(1 if ps is not None else 0, etree.Element(q("keepNext")))
    return tbl


TABS = {
    "porta": lambda: simple_table([2000, 3800, 3271], ["Aspecto", "Situação no protótipo", "Ação recomendada"], C.PORTA),
    "dados": lambda: simple_table([4271, 900, 900, 900, 1300, 800], ["Função de dados", "Tipo", "RET", "DET", "Complexidade", "PF"],
                                  [r for r in C.DADOS_ROWS] + [("Total", "", "", "", "", C.PF_DADOS)], centers=(1, 2, 3, 4, 5), last_bold=True),
    "trans": lambda: simple_table([900, 3671, 800, 800, 800, 1400, 700], ["RF", "Função de transação", "Tipo", "FTR", "DET", "Complexidade", "PF"],
                                  [r for r in C.TRANS_ROWS] + [("Total", "", "", "", "", "", C.PF_TRANS)], centers=(0, 2, 3, 4, 5, 6), last_bold=True),
    "resumo": lambda: simple_table([1800, 1400, 1400, 1400, 1471, 1600], ["Tipo", "Baixa", "Média", "Alta", "Quantidade", "PF"],
                                   [r for r in C.RESUMO] + [("Total", "", "", "", sum(r[4] for r in C.RESUMO), C.PF)], centers=(1, 2, 3, 4, 5), last_bold=True),
    "estimativa": lambda: simple_table([3000, 2300, 3771], ["Item", "Valor", "Base de cálculo"], C.ESTIMATIVA),
    "produto": lambda: simple_table([3600, 2900, 2571], ["Métrica", "Valor", "Origem"], C.PRODUTO),
    "planos": lambda: simple_table([1500, 1150, 1050, 1200, 1771, 1150, 1250],
                                   ["Plano", "Usuários do laboratório", "Clientes", "Armazena-mento", "Suporte", "Mensal", "Anual"], C.PLANOS_ROWS, centers=(1, 2, 3, 5, 6)),
    "custos": lambda: simple_table([6871, 2200], ["Item", "Valor mensal"], C.CUSTOS_ROWS, centers=(1,), last_bold=True),
}


# ---------- substituição do conteúdo do capítulo 6 ----------
kids = list(body)
start = [i for i, e in enumerate(kids) if e.tag == q("p") and txt(e).startswith("6 Resultados")]
end = [i for i, e in enumerate(kids) if e.tag == q("p") and txt(e).strip() == "Considerações finais"]
assert len(start) == 1 and len(end) == 1, (start, end)
s, e = start[0], end[0]
head = kids[s]
ts = list(head.iter(q("t")))
ts[0].text = "6 Resultados e Discussão"
for t in ts[1:]:
    t.text = ""
for hl in head.iter(q("highlight")):
    hl.getparent().remove(hl)
for el in kids[s + 1:e]:
    body.remove(el)
anchor = head
for el in build_blocks():
    anchor.addnext(el)
    anchor = el

# ---------- referências ----------
tops = body.findall("w:p", ns)
i0 = [i for i, p in enumerate(tops) if txt(p).strip() == "Referências"][0]
i1 = [i for i, p in enumerate(tops) if txt(p).strip().startswith("Uso De Siglas")][0]
refs = [p for p in tops[i0 + 1:i1] if txt(p).strip() and not txt(p).startswith("Devem ser normalizadas")]
pres = [p for p in refs if txt(p).startswith("PRESSMAN")][0]
for a, b_, c in C.REFS:
    np_ = copy.deepcopy(pres)
    ts = list(np_.iter(q("t")))
    ts[0].text, ts[1].text, ts[2].text = a, b_, c
    for t in ts[3:]:
        t.text = ""
    refs.append(np_)
anc = refs[0].getprevious()
for p in refs:
    if p.getparent() is not None:
        body.remove(p)
key = lambda p: txt(p).upper().replace("Ç", "C").replace("Á", "A").replace("É", "E")
for p in sorted(refs, key=key):
    anc.addnext(p); anc = p
print("referências:", len(refs))

tree.write(DOC, xml_declaration=True, encoding="UTF-8", standalone=True)
rels.write(RELS, xml_declaration=True, encoding="UTF-8", standalone=True)
print("ok")
