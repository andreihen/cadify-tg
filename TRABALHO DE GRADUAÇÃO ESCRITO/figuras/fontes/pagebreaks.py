"""Faz os títulos de capítulo começarem em nova página, como os capítulos 1 e 2."""
import sys, re
from lxml import etree
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"; ns = {"w": W}
q = lambda t: f"{{{W}}}{t}"
DOC = sys.argv[1]
tree = etree.parse(DOC); body = tree.getroot().find("w:body", ns)
ORDER = ["pStyle", "keepNext", "keepLines", "pageBreakBefore"]
n = 0
for p in body.findall("w:p", ns):
    t = "".join(x.text or "" for x in p.iter(q("t"))).strip()
    if (re.match(r"^[3-6]\s+[A-ZÁ-Ú]", t) and len(t) < 70) or t in ("Considerações finais", "Referências"):
        ppr = p.find("w:pPr", ns)
        if ppr is None:
            ppr = etree.SubElement(p, q("pPr")); p.insert(0, ppr)
        if ppr.find("w:pageBreakBefore", ns) is not None:
            continue
        pb = etree.Element(q("pageBreakBefore"))
        idx = 0
        for i, ch in enumerate(ppr):
            if etree.QName(ch).localname in ORDER[:3]:
                idx = i + 1
        ppr.insert(idx, pb); n += 1
        print("quebra:", t[:50])
tree.write(DOC, xml_declaration=True, encoding="UTF-8", standalone=True)
print(n)
