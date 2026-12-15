# -*- coding: utf-8 -*-
"""Considerações finais, Resumo/Abstract, apêndices e limpeza das orientações do modelo."""
import sys, copy
from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"; ns = {"w": W}
q = lambda t: f"{{{W}}}{t}"
XS = "{http://www.w3.org/XML/1998/namespace}space"
DOC = sys.argv[1]
tree = etree.parse(DOC); body = tree.getroot().find("w:body", ns)
txt = lambda p: "".join(t.text or "" for t in p.iter(q("t")))
paras = lambda: body.findall("w:p", ns)


def one(pred, label):
    r = [p for p in paras() if pred(txt(p).strip())]
    assert len(r) == 1, (label, len(r))
    return r[0]


def set_text(p, text, keep_run=0):
    runs = [r for r in p.findall("w:r", ns) if r.find("w:t", ns) is not None]
    r0 = runs[keep_run]
    for r in p.findall("w:r", ns):
        if r is not r0:
            p.remove(r)
    t = r0.find("w:t", ns); t.text = text; t.set(XS, "preserve")
    return r0


def uncolor(p):
    for el in list(p.iter(q("color"))) + list(p.iter(q("highlight"))):
        el.getparent().remove(el)


def remove(p):
    p.getparent().remove(p)


T_BODY = one(lambda s: s.startswith("A elicitação possui importância"), "body")


def body_p(text):
    p = copy.deepcopy(T_BODY)
    set_text(p, text)
    return p


def insert_after(anchor, items):
    for it in items:
        anchor.addnext(it); anchor = it
    return anchor


# ---------------- Resumo e Abstract ----------------
RESUMO = ("Laboratórios de prótese dentária que trabalham com o fluxo digital lidam com ordens de serviço, arquivos de escaneamento e "
          "retrabalhos distribuídos entre planilhas, aplicativos de mensagens e controles isolados, o que dificulta o acompanhamento "
          "da produção e a comunicação com os dentistas. Este trabalho apresenta o Cadify, uma aplicação web desenvolvida para "
          "centralizar e gerenciar o ciclo de vida dessas ordens de serviço. O sistema foi especificado a partir da observação da "
          "rotina de produção, com modelagem de processos de negócio e diagramas da linguagem unificada de modelagem, e implementado "
          "de forma incremental com Django REST Framework no servidor e React no navegador. O fluxo de cada ordem é controlado por uma "
          "máquina de estados, com atribuição centralizada pelo gestor, tratamento separado do retrabalho interno e das pendências do "
          "cliente, histórico auditável, notificações, gestão de arquivos e controle de acesso por perfil. O protótipo atendeu aos "
          "dezoito requisitos funcionais especificados, foi verificado por noventa e cinco testes automatizados e apresentou tamanho "
          "funcional de 223 pontos de função. Os resultados indicam que a centralização das informações e o controle das transições "
          "tornam o processo rastreável, embora a validação em laboratórios reais, a migração do banco de dados e a separação dos dados "
          "de cada laboratório sejam necessárias antes da oferta comercial.")
PALAVRAS = " Gestão de processos. Laboratório de prótese dentária. Máquina de estados. Ordem de serviço. Rastreabilidade. Sistema web."
ABSTRACT = ("Dental prosthesis laboratories that work with the digital workflow handle work orders, scan files and rework spread across "
            "spreadsheets, messaging applications and isolated controls, which makes it difficult to monitor production and to "
            "communicate with dentists. This work presents Cadify, a web application developed to centralize and manage the life cycle "
            "of these work orders. The system was specified from the observation of the production routine, with business process "
            "modeling and Unified Modeling Language diagrams, and implemented incrementally with Django REST Framework on the server and "
            "React in the browser. The flow of each order is controlled by a state machine, with centralized assignment by the manager, "
            "separate handling of internal rework and pending client information, an auditable history, notifications, file management "
            "and role-based access control. The prototype met the eighteen functional requirements specified, was verified by ninety-five "
            "automated tests and reached a functional size of 223 function points. The results indicate that centralizing information "
            "and controlling transitions make the process traceable, although validation in real laboratories, database migration and "
            "the separation of each laboratory's data are required before the commercial offer.")
KEYWORDS = " Dental prosthesis laboratory. Process management. State machine. Traceability. Web system. Work order."

p_res = one(lambda s: s.startswith("Digitar o resumo do trabalho"), "resumo")
set_text(p_res, RESUMO); uncolor(p_res)
for s in ("A primeira análise que avaliadores", "Referência: https://www.fea.usp.br"):
    p = one(lambda t, s=s: t.startswith(s), s)
    nxt = p.getnext()
    remove(p)
    if nxt is not None and nxt.tag == q("p") and not txt(nxt).strip():
        remove(nxt)

p_kw = one(lambda s: s.startswith("Palavras-chave:"), "palavras")
runs = [r for r in p_kw.findall("w:r", ns) if r.find("w:t", ns) is not None]
r_lbl = runs[0]; r_lbl.find("w:t", ns).text = "Palavras-chave:"
r_val = copy.deepcopy(r_lbl)
rp = r_val.find("w:rPr", ns)
for tag in ("b", "bCs"):
    for e in rp.findall(f"w:{tag}", ns): e.set(q("val"), "0")
r_val.find("w:t", ns).text = PALAVRAS; r_val.find("w:t", ns).set(XS, "preserve")
for r in p_kw.findall("w:r", ns):
    if r is not r_lbl: p_kw.remove(r)
r_lbl.addnext(r_val)

p_abs = one(lambda s: s.startswith("Translation into English"), "abstract")
set_text(p_abs, ABSTRACT)

p_key = one(lambda s: s.startswith("Keywords:"), "keywords")
runs = [r for r in p_key.findall("w:r", ns) if r.find("w:t", ns) is not None]
r_lbl = runs[0]; r_lbl.find("w:t", ns).text = "Keywords:"
r_val = copy.deepcopy(r_lbl)
rp = r_val.find("w:rPr", ns)
for tag in ("b", "bCs"):
    for e in rp.findall(f"w:{tag}", ns): e.set(q("val"), "0")
for e in rp.findall("w:smallCaps", ns): e.set(q("val"), "1")
r_val.find("w:t", ns).text = KEYWORDS; r_val.find("w:t", ns).set(XS, "preserve")
for r in p_key.findall("w:r", ns):
    if r is not r_lbl: p_key.remove(r)
r_lbl.addnext(r_val)

# ---------------- Introdução: estrutura do trabalho ----------------
p_est = one(lambda s: s.startswith("Assim, o trabalho está estruturado"), "estrutura")
set_text(p_est, "Assim, o trabalho está estruturado da seguinte forma: o Capítulo 2 aborda a viabilidade do projeto por meio do "
         "Business Model Canvas (BMC), da Matriz SWOT e do método 5W2H. O Capítulo 3 descreve o levantamento de requisitos, os "
         "processos de negócio e a modelagem do sistema com UML. O Capítulo 4 apresenta os métodos e as ferramentas adotados no "
         "desenvolvimento. O Capítulo 5 descreve a implementação do protótipo, com trechos de código e as telas do sistema. O "
         "Capítulo 6 apresenta a análise de portabilidade, as métricas, a proposta comercial e a discussão dos resultados. Por fim, "
         "as Considerações finais retomam os objetivos e apresentam os trabalhos futuros.")

# ---------------- títulos herdados do modelo ----------------
for start in ("4 Ferramentas e Métodos", "5 Desenvolvimento", "6 Resultados e Discussão", "Considerações finais"):
    uncolor(one(lambda s, st=start: s == st, start))

# ---------------- Considerações finais ----------------
CONSID = [
    "Este trabalho partiu da dificuldade de laboratórios de prótese dentária em acompanhar ordens de serviço cujas informações, "
    "arquivos e retrabalhos ficam distribuídos entre diferentes meios de controle e comunicação. O objetivo geral foi desenvolver "
    "uma aplicação web para centralizar e gerenciar o ciclo de vida dessas ordens de serviço, com controle das etapas de produção, "
    "rastreabilidade das operações e suporte ao gerenciamento de retrabalhos.",
    "O objetivo foi atingido no nível de protótipo. O Cadify controla o fluxo de cada ordem de serviço por uma máquina de estados, "
    "implementa a atribuição centralizada assistida, individual ou em lote, e valida cada atribuição de acordo com o perfil e a "
    "situação do profissional, o estado da ordem e a versão do registro. O histórico registra todas as transições, pendências e "
    "retrabalhos; as informações e os arquivos ficam centralizados e visíveis apenas aos perfis autorizados; e a API em Django REST "
    "Framework foi integrada à interface em React. Dessa forma, todos os objetivos específicos definidos no Termo de Abertura do "
    "Projeto foram contemplados, e os dezoito requisitos funcionais especificados foram implementados e verificados por testes "
    "automatizados.",
    "Entre os principais desafios do desenvolvimento esteve a modelagem do retrabalho, que precisou ser dividido em duas situações "
    "distintas: o ajuste realizado pelo laboratório e a pendência que depende de uma resposta do cliente. Essa separação, que não "
    "estava clara no início do projeto, mostrou-se essencial para que a fila de produção refletisse o trabalho que de fato depende "
    "do laboratório. Outro desafio foi garantir a consistência quando vários usuários alteram a mesma ordem de serviço, resolvido "
    "com o controle de versão do registro e o bloqueio da linha no banco de dados. Por fim, as regras de negócio mudaram ao longo "
    "das rodadas de revisão, como no caso da urgência, o que exigiu manter a documentação, os testes e o código alinhados a cada "
    "incremento.",
    "A hipótese de que a centralização das ordens de serviço, associada ao controle das transições e ao registro do histórico, "
    "amplia a rastreabilidade do processo foi confirmada no protótipo, que mantém a trajetória completa de cada ordem. A redução das "
    "falhas de comunicação e do tempo de atendimento, no entanto, depende da utilização do sistema em um laboratório real e ainda "
    "precisa ser medida.",
    "Como trabalhos futuros, propõem-se: a validação do sistema com laboratórios e clínicas, com medição do tempo de atendimento e "
    "do volume de retrabalho antes e depois da adoção; a implementação do limite de trabalho em andamento por operador; a "
    "visualização tridimensional dos arquivos STL e PLY no navegador; a migração para o PostgreSQL, o armazenamento de arquivos em "
    "nuvem e a separação dos dados de cada laboratório, necessários para a oferta como serviço; o fortalecimento da política de "
    "senhas e a documentação exigida pela LGPD; e a integração com softwares CAD e equipamentos de produção.",
    "Do ponto de vista acadêmico, o projeto permitiu aplicar de forma integrada os conteúdos do curso de Análise e Desenvolvimento "
    "de Sistemas, da análise de viabilidade e da engenharia de requisitos à implementação, aos testes e à avaliação comercial do "
    "produto, em um problema real do setor odontológico.",
]
p_rel = one(lambda s: s.startswith("Relembrar quais foram objetivos iniciais"), "consid")
insert_after(p_rel, [body_p(t) for t in CONSID])
remove(p_rel)

# ---------------- Referências: orientação do modelo ----------------
remove(one(lambda s: s.startswith("Devem ser normalizadas de acordo com a NBR"), "refs guia"))
p_sig = one(lambda s: s.startswith("Uso De Siglas Em Referências"), "siglas")
p_ap1 = one(lambda s: s.startswith("Anexo [ou Apêndice] 1"), "ap1")
cur = p_sig
while cur is not p_ap1:
    nxt = cur.getnext(); remove(cur); cur = nxt

# ---------------- Apêndices ----------------
r = set_text(p_ap1, "APÊNDICE A – Missão, visão e valores do Cadify"); uncolor(p_ap1)
p = p_ap1.getnext()
while not txt(p).strip().startswith("Anexo [ou Apêndice] 2"):
    nxt = p.getnext(); remove(p); p = nxt
p_ap2 = p
APA = [
    "Missão: organizar o fluxo de trabalho entre clínicas odontológicas e laboratórios de prótese dentária, oferecendo uma "
    "plataforma que torne cada ordem de serviço rastreável, do pedido à entrega.",
    "Visão: ser referência na gestão do fluxo digital de laboratórios de prótese dentária no Brasil, reconhecida pela "
    "confiabilidade das informações e pela simplicidade de uso.",
    "Valores: rastreabilidade, para que cada etapa e cada decisão fiquem registradas; clareza na comunicação entre laboratório e "
    "cliente; segurança e privacidade dos dados de pacientes; simplicidade, com telas que mostrem apenas o que cada perfil precisa; "
    "e melhoria contínua, com evolução do produto a partir do uso real.",
]
insert_after(p_ap1, [body_p(t) for t in APA])
set_text(p_ap2, "APÊNDICE B – Elicitação de requisitos"); uncolor(p_ap2)
p = p_ap2.getnext()
while p is not None and p.tag == q("p") and (not txt(p).strip() or "Inserir as perguntas" in txt(p)):
    nxt = p.getnext()
    if "Inserir as perguntas" in txt(p):
        set_text(p, "[A COMPLETAR PELO AUTOR: perguntas e respostas registradas na elicitação de requisitos. "
                    "Um roteiro sugerido está no arquivo Roteiro_elicitacao_sugerido.md, na pasta do trabalho.]")
        for rr in p.findall("w:r", ns):
            rpr = rr.find("w:rPr", ns)
            for e in rpr.findall("w:color", ns): rpr.remove(e)
            hl = etree.Element(q("highlight")); hl.set(q("val"), "yellow")
            after = [c for c in rpr if etree.QName(c).localname in ("u", "effect", "bdr", "shd", "fitText", "vertAlign", "rtl", "cs", "em", "lang", "eastAsianLayout", "specVanish", "oMath")]
            if after: after[0].addprevious(hl)
            else: rpr.append(hl)
        break
    p = nxt

tree.write(DOC, xml_declaration=True, encoding="UTF-8", standalone=True)
print("ok")
