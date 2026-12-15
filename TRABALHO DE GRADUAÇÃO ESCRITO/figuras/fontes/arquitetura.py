# -*- coding: utf-8 -*-
"""Figura 9 - arquitetura do protótipo."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svglib import SVG

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

W, H = 1300, 700
s = SVG(W, H)

# ---- cliente ----
s.rect(30, 30, 440, 500, rx=14, fill="#f5f7fb", dash="7 5")
s.text(250, 62, "Cliente (navegador)", size=17, weight="bold")
s.rect(60, 95, 380, 400, rx=10, fill="#ffffff", sw=1.6)
s.text(250, 122, "Aplicação de página única (SPA)", size=15, weight="bold")
items = [("React 19 + TypeScript", "telas e componentes"),
         ("React Router", "rotas por perfil de usuário"),
         ("Axios", "requisições HTTP com o token JWT"),
         ("Lucide", "ícones da interface")]
for i, (a, b) in enumerate(items):
    y = 150 + i * 84
    s.rect(85, y, 330, 66, rx=8, fill="#e8edf6")
    s.text(250, y + 24, a, size=14, weight="bold")
    s.text(250, y + 46, b, size=12, color="#333")
# ---- servidor ----
s.rect(720, 30, 550, 640, rx=14, fill="#f5f7fb", dash="7 5")
s.text(995, 62, "Servidor", size=17, weight="bold")
s.rect(750, 95, 490, 400, rx=10, fill="#ffffff", sw=1.6)
s.text(995, 122, "API Django REST Framework (Python 3.12 / Django 6)", size=14, weight="bold")
layers = [("Autenticação Simple JWT", "login, token de acesso e de renovação"),
          ("ViewSets e permissões por perfil", "Cliente, Operador, Gestor, Administrador"),
          ("Regras de transição e de prazo", "estados, histórico e controle de versão (409)"),
          ("Serializers e Django ORM", "validação dos dados e acesso ao banco")]
for i, (a, b) in enumerate(layers):
    y = 150 + i * 84
    s.rect(775, y, 440, 66, rx=8, fill="#e8edf6")
    s.text(995, y + 24, a, size=14, weight="bold")
    s.text(995, y + 46, b, size=12, color="#333")
    if i:
        s.path([(995, y - 18), (995, y)], sw=1.2)

# banco e arquivos
s.rect(750, 540, 230, 100, rx=10, fill="#ffffff")
s.text(865, 568, "Banco relacional", size=14, weight="bold")
s.text(865, 606, "SQLite (protótipo)\nPostgreSQL (previsto)", size=12, lh=18)
s.rect(1010, 540, 230, 100, rx=10, fill="#ffffff")
s.text(1125, 568, "Arquivos (media)", size=14, weight="bold")
s.text(1125, 606, "arquivos clínicos\ne arquivos de entrega", size=12, lh=18)
s.path([(865, 495), (865, 540)], arrow="filled")
s.path([(1125, 495), (1125, 540)], arrow="filled")

# ---- comunicação ----
s.path([(440, 250), (750, 250)], arrow="filled", sw=1.6,
       label="Requisição HTTP (JSON)\nAuthorization: Bearer <token JWT>", lpos=(595, 212), lsize=12)
s.path([(750, 340), (440, 340)], arrow="filled", sw=1.6,
       label="Resposta JSON\n(409 em caso de conflito de versão)", lpos=(595, 378), lsize=12)

os.makedirs(OUT, exist_ok=True)
s.save_html(os.path.join(OUT, "fig_arquitetura.html"))
sp = os.path.join(OUT, "sizes.json")
sz = json.load(open(sp)) if os.path.exists(sp) else {}
sz["fig_arquitetura"] = [W, H]
json.dump(sz, open(sp, "w"))
print("ok")
