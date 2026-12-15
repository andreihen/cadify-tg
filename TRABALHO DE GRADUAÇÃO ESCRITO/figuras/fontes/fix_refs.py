import sys
from lxml import etree
W="http://schemas.openxmlformats.org/wordprocessingml/2006/main"; ns={"w":W}
q=lambda t:f"{{{W}}}{t}"
tree=etree.parse(sys.argv[1]); body=tree.getroot().find("w:body",ns)
tx=lambda p:"".join(x.text or "" for x in p.iter(q("t"))).strip()
ps=body.findall("w:p",ns)
i0=[i for i,p in enumerate(ps) if tx(p)=="Referências"][0]
i1=[i for i,p in enumerate(ps) if tx(p).startswith("APÊNDICE A")][0]
n=0
for p in ps[i0:i1]:
    for s in list(p.iter(q("shd"))):
        fill=(s.get(q("fill")) or "auto").lower()
        if fill not in ("auto","ffffff"):
            s.getparent().remove(s); n+=1
for p in ps:
    if tx(p).startswith(("APÊNDICE A","APÊNDICE B")):
        ppr=p.find("w:pPr",ns)
        if ppr.find("w:pageBreakBefore",ns) is None:
            idx=0
            for i,ch in enumerate(ppr):
                if etree.QName(ch).localname in ("pStyle","keepNext","keepLines"): idx=i+1
            ppr.insert(idx, etree.Element(q("pageBreakBefore")))
tree.write(sys.argv[1], xml_declaration=True, encoding="UTF-8", standalone=True); print("sombreamentos removidos:", n)
