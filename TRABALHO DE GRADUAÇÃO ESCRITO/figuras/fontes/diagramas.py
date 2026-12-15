import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svglib import SVG

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)
SIZES = {}


def save(name, s):
    s.save_html(os.path.join(OUT, name + ".html"))
    SIZES[name] = (s.w, s.h)


# =====================================================================
# 1. BPMN
# =====================================================================
def bpmn():
    s = SVG(1880, 720)
    top, lh = 20, 225
    lanes = ["Cliente", "Gestor", "Operador"]
    s.rect(20, top, 1840, lh * 3, rx=0, sw=1.8)
    s.add(f'<line x1="56" y1="{top}" x2="56" y2="{top + lh * 3}" stroke="#222" stroke-width="1.6"/>')
    s.vtext(40, top + lh * 1.5, "Cadify — fluxo da ordem de serviço", size=15)
    for i, n in enumerate(lanes):
        y = top + i * lh
        if i:
            s.add(f'<line x1="56" y1="{y}" x2="1860" y2="{y}" stroke="#222" stroke-width="1.3"/>')
        s.add(f'<line x1="92" y1="{top}" x2="92" y2="{top + lh * 3}" stroke="#222" stroke-width="1.3"/>')
        s.vtext(76, y + lh / 2, n, size=14)
    C, G, O = top + lh * 0.5, top + lh * 1.5, top + lh * 2.5
    W, H = 160, 64
    task = lambda cx, cy, t: s.crect(cx, cy, W, H, t, rx=12, fill="#f3f7ff")
    # Cliente
    s.circle(150, C, 18, sw=1.8)
    s.text(150, C + 34, "Necessidade\nde serviço", size=11)
    task(285, C, "Registrar OS e\nanexar arquivos")
    task(800, C, "Responder\nsolicitação")
    task(1500, C, "Avaliar entrega\nliberada")
    s.diamond(1670, C, 56, 56, inner="X")
    s.text(1670, C - 44, "Necessita\najuste?", size=11)
    s.circle(1800, C, 18, sw=4)
    s.text(1800, C + 36, "OS concluída", size=11)
    # Gestor
    task(480, G, "Atribuir\nresponsável")
    task(1150, G, "Revisar\nentrega")
    s.diamond(1320, G, 56, 56, inner="X")
    s.text(1320, G - 44, "Aprovar?", size=11)
    task(1500, G, "Aprovar e\nliberar entrega")
    # Operador
    task(640, O, "Iniciar\nprodução")
    s.diamond(800, O, 56, 56, inner="X")
    s.text(800, O + 46, "Informações\nsuficientes?", size=11)
    task(970, O, "Modelar no\nsoftware CAD")
    task(1150, O, "Anexar entregáveis\ne finalizar")
    # fluxos
    P = s.path
    P([(168, C), (205, C)])
    P([(365, C), (480, C), (480, G - 32)])
    P([(560, G), (670, G), (670, O - 32)])
    P([(720, O), (772, O)])
    P([(800, O - 28), (800, C + 32)], label="Não: solicitar\ninformação", lpos=(800, G - 40))
    P([(720, C), (610, C), (610, O - 32)], label="resposta registrada:\nOS volta à fila", lpos=(610, G + 50))
    P([(828, O), (890, O)], label="Sim", lpos=(858, O - 14))
    P([(1050, O), (1070, O)])
    P([(1150, O - 32), (1150, G + 32)])
    P([(1230, G), (1292, G)])
    P([(1348, G), (1420, G)], label="Sim", lpos=(1384, G - 14))
    P([(1320, G + 28), (1320, O + 70), (655, O + 70), (655, O + 32)], label="Não: retrabalho do operador", lpos=(1000, O + 70))
    P([(1500, G - 32), (1500, C + 32)])
    P([(1580, C), (1642, C)])
    P([(1698, C), (1782, C)], label="Não", lpos=(1740, C - 14))
    P([(1670, C + 28), (1670, O + 92), (625, O + 92), (625, O + 32)], label="Sim: solicitar retrabalho", lpos=(1000, O + 92))
    save("fig_bpmn", s)


# =====================================================================
# 2. Diagrama de estados
# =====================================================================
def estados():
    s = SVG(1320, 800)
    W, H = 220, 56
    pos = {"PENDENTE": (260, 150), "INICIADO": (660, 150), "EM_APROVACAO": (1080, 150),
           "RETRABALHO_CLIENTE": (260, 430), "RETRABALHO_OPERADOR": (660, 430),
           "FINALIZADO": (1080, 640), "CANCELADO": (400, 640)}
    s.rect(120, 80, 1110, 430, rx=18, dash="7 5", fill="#fbfcfe")
    s.text(130, 98, "Em andamento", size=13, anchor="start", weight="bold", italic=True)
    for k, (x, y) in pos.items():
        s.crect(x, y, W, H, k, rx=22, fill="#f3f7ff", weight="bold")
    P = s.path
    s.circle(70, 150, 10, fill="#222")
    P([(80, 150), (150, 150)], label="registrar OS", lpos=(112, 130), lsize=11)
    P([(370, 138), (550, 138)], label="iniciar produção\n[responsável atribuído]", lpos=(460, 112), lsize=11)
    P([(550, 164), (370, 164)], label="remover início (gestor)", lpos=(460, 182), lsize=11)
    P([(770, 150), (970, 150)], label="finalizar produção\n[arquivo de entrega]", lpos=(870, 124), lsize=11)
    P([(1000, 178), (1000, 280), (700, 280), (700, 402)], label="solicitar retrabalho (gestor)", lpos=(850, 280), lsize=11)
    P([(740, 402), (740, 340), (1120, 340), (1120, 178)], label="finalizar produção [arquivo de entrega]", lpos=(930, 340), lsize=11)
    P([(620, 402), (620, 178)], label="iniciar\nprodução", lpos=(585, 300), lsize=11)
    P([(230, 178), (230, 402)], label="solicitar\ninformação", lpos=(190, 300), lsize=11)
    P([(290, 402), (290, 178)], label="atender solicitação\n[resposta informada]", lpos=(355, 300), lsize=11)
    P([(570, 178), (330, 402)], label="solicitar\ninformação", lpos=(470, 250), lsize=11)
    P([(550, 430), (370, 430)], label="solicitar informação", lpos=(460, 414), lsize=11)
    P([(1150, 178), (1150, 612)], label="aprovar e liberar\n(gestor)", lpos=(1210, 560), lsize=11)
    P([(970, 640), (680, 640), (680, 458)], label="solicitar retrabalho\n(cliente ou gestor)", lpos=(830, 620), lsize=11)
    P([(400, 510), (400, 612)], label="cancelar (gestor) ou aceitar\nsolicitação de cancelamento", lpos=(400, 560), lsize=11)
    P([(400, 668), (400, 735)])
    s.circle(400, 750, 14, sw=1.6)
    s.circle(400, 750, 8, fill="#222")
    save("fig_estados", s)


# =====================================================================
# 3. Casos de uso
# =====================================================================
def casos_uso():
    s = SVG(1500, 1120)
    s.rect(250, 140, 980, 950, rx=6, fill="#fbfcfe")
    s.text(740, 162, "Cadify", size=15, weight="bold")
    rx, ry = 130, 30
    ucs = [("UC01", "Autenticar-se", 430, 220), ("UC14", "Consultar OS\ne histórico", 740, 220), ("UC15", "Gerenciar\nnotificações", 1050, 220),
           ("UC05", "Registrar ordem\nde serviço", 420, 300 + 40), ("UC12", "Atender\nsolicitação", 420, 920),
           ("UC06", "Gerenciar\narquivos", 740, 470), ("UC10", "Solicitar\nretrabalho", 740, 620),
           ("UC13", "Cancelar ordem\nde serviço", 740, 730), ("UC16", "Emitir relatório\nfinanceiro", 740, 840),
           ("UC08", "Executar\nprodução", 1060, 310), ("UC11", "Solicitar informação\nao cliente", 1060, 390),
           ("UC07", "Atribuir ordem\nde serviço", 1060, 510), ("UC09", "Aprovar e\nliberar entrega", 1060, 590),
           ("UC02", "Manter usuários", 1060, 880), ("UC03", "Manter serviços", 1060, 960),
           ("UC04", "Configurar expediente\ne exceções", 1060, 1040)]
    pos = {}
    for code, name, x, y in ucs:
        s.ellipse(x, y, rx, ry, name, size=12)
        s.text(x, y - ry - 8, code, size=10, color="#555")
        pos[code] = (x, y)
    s.actor(740, 6, "Usuário")
    s.actor(130, 500, "Cliente")
    s.actor(1370, 330, "Operador")
    s.actor(1370, 650, "Gestor")
    s.actor(1370, 805, "Administrador\nGeral")
    L = lambda a, b: s.path([a, b], arrow=None, sw=1.1)
    for c in ["UC01", "UC14", "UC15"]:
        x, y = pos[c]
        L((740, 122), (x, y - ry))
    for c in ["UC05", "UC06", "UC10", "UC13", "UC16", "UC12"]:
        x, y = pos[c]
        L((160, 540), (x - rx, y))
    for c in ["UC08", "UC11", "UC06"]:
        x, y = pos[c]
        L((1340, 400), (x + rx, y))
    for c in ["UC07", "UC09", "UC10", "UC13", "UC16", "UC02", "UC03", "UC04"]:
        x, y = pos[c]
        L((1340, 700), (x + rx, y))
    s.path([(130, 496), (130, 50), (712, 50)], arrow="tri")
    s.path([(1370, 326), (1370, 50), (768, 50)], arrow="tri")
    s.path([(1370, 646), (1370, 448)], arrow="tri")
    s.path([(1370, 801), (1370, 764)], arrow="tri")
    save("fig_casos_uso", s)


# =====================================================================
# 4. Diagrama de classes
# =====================================================================
def classes():
    s = SVG(1560, 1180)
    cb = s.classbox
    U = cb(40, 40, 300, "Usuario", ["- username: str", "- first_name: str", "- email: str", "- role: Perfil",
                                     "- telefone: str", "- cro: str", "- is_active: bool", "- esta_arquivado: bool",
                                     "- cadastro_confirmado: bool"], [])
    PD = cb(560, 40, 400, "Pedido", ["- os_cliente: str", "- nome_paciente: str", "- idade_paciente: int", "- nome_doutor: str",
                                       "- sexo: str", "- dentes: str", "- elementos: JSON", "- tipo_servico: str",
                                       "- componentes_implante: JSON", "- dentes_sem_implante: JSON", "- cor: str",
                                       "- observacoes: str", "- status: StatusPedido", "- urgente: bool",
                                       "- data_criacao: datetime", "- data_inicio: datetime", "- data_finalizacao: datetime",
                                       "- data_conclusao: datetime", "- prazo_original: datetime", "- prazo_ajustado: datetime",
                                       "- valor_total: decimal", "- itens_cobranca: JSON", "- updated_at: datetime"],
            ["+ codigo(): str"])
    IT = cb(1180, 40, 340, "ItemPedido", ["- servico: str", "- abrangencia: str", "- alvos: JSON", "- quantidade: int",
                                           "- valor_unitario: decimal"], [])
    SV = cb(1180, 250, 340, "Servico", ["- nome: str", "- valor: decimal", "- ativo: bool", "- tipo: TipoAbrangencia",
                                         "- requer_implante: bool"], [])
    AX = cb(1180, 460, 340, "Anexo", ["- arquivo: File", "- descricao: str", "- origem: Cliente | Equipe", "- tamanho: int",
                                       "- entrega: bool", "- uploaded_at: datetime", "- retirado_em: datetime",
                                       "- motivo_retirada: str"], [])
    SC = cb(1180, 760, 340, "SolicitacaoCancelamento", ["- motivo: str", "- estado: Pendente | Aceito | Recusado",
                                                         "- criado_em: datetime", "- decidido_em: datetime",
                                                         "- justificativa: str"], [])
    HI = cb(560, 610, 400, "Historico_Pedidos", ["- status_anterior: str", "- status_novo: str", "- motivo_retrabalho: str",
                                                   "- detalhes_alteracao: str", "- data_transicao: datetime"], [])
    VS = cb(560, 820, 400, "PedidoViewSet", [],
            ["+ create(dados)", "+ atribuir_operador(id, operador)", "+ atribuir_lote(ids, operador)",
             "+ iniciar_producao(id)", "+ remover_inicio(id, motivo)", "+ finalizar_caso(id, arquivos)",
             "+ aprovar_caso(id)", "+ solicitar_retrabalho(id, motivo)", "+ solicitar_retrabalho_cliente(id, motivo)",
             "+ satisfazer_solicitacao(id, resposta)", "+ cancelar_caso(id, motivo)", "+ decidir_cancelamento(id, decisao)"],
            stereotype="«controle»")
    NT = cb(40, 330, 300, "Notificacao", ["- tipo: str", "- mensagem: str", "- criado_em: datetime", "- lido_em: datetime"], [])
    PF = cb(40, 520, 300, "PreferenciasNotificacao", ["- eventos: JSON", "- somente_urgentes: bool"], [])
    CF = cb(40, 820, 300, "Configuracao", ["- inicio_expediente: time", "- fim_expediente: time"], ["+ get_solo(): Configuracao"])
    DE = cb(40, 990, 300, "DiaExcecao", ["- data: date", "- trabalha: bool", "- descricao: str"], [])
    P = s.path
    # Usuario - Pedido
    P([(340, 80), (560, 80)], arrow=None, label="cliente", lpos=(450, 66), lsize=11)
    s.text(350, 92, "1", size=11, anchor="start"); s.text(550, 92, "0..*", size=11, anchor="end")
    P([(340, 150), (560, 150)], arrow=None, label="responsável", lpos=(450, 136), lsize=11)
    s.text(350, 162, "0..1", size=11, anchor="start"); s.text(550, 162, "0..*", size=11, anchor="end")
    # composições
    P([(1180, 90), (960, 90)], arrow=None, start=None)
    s.add('<polygon points="960,90 972,84 984,90 972,96" fill="#222"/>')
    s.text(990, 104, "1", size=11, anchor="start"); s.text(1172, 104, "1..*", size=11, anchor="end")
    P([(1180, 520), (1100, 520), (1100, 300), (960, 300)], arrow=None)
    s.add('<polygon points="960,300 972,294 984,300 972,306" fill="#222"/>')
    s.text(990, 314, "1", size=11, anchor="start"); s.text(1172, 536, "0..*", size=11, anchor="end")
    P([(1180, 820), (1060, 820), (1060, 420), (960, 420)], arrow=None)
    s.add('<polygon points="960,420 972,414 984,420 972,426" fill="#222"/>')
    s.text(990, 434, "1", size=11, anchor="start"); s.text(1172, 836, "0..*", size=11, anchor="end")
    P([(760, 610), (760, PD[1] + PD[3])], arrow=None)
    s.add(f'<polygon points="760,{PD[1] + PD[3]} 754,{PD[1] + PD[3] + 12} 760,{PD[1] + PD[3] + 24} 766,{PD[1] + PD[3] + 12}" fill="#222"/>')
    s.text(772, PD[1] + PD[3] + 14, "1", size=11, anchor="start"); s.text(772, 600, "0..*", size=11, anchor="start")
    # ItemPedido ..> Servico
    P([(1350, IT[1] + IT[3]), (1350, 250)], arrow="open", dash="6 4", label="«referencia»", lpos=(1415, 222), lsize=11)
    # Historico -> Usuario (autor)
    P([(560, 650), (450, 650), (450, 200), (340, 200)], arrow=None, label="autor", lpos=(450, 420), lsize=11)
    s.text(350, 214, "0..1", size=11, anchor="start"); s.text(552, 664, "0..*", size=11, anchor="end")
    # Notificacao
    P([(190, 330), (190, U[1] + U[3])], arrow=None, label="destinatário", lpos=(190, 290), lsize=11)
    s.text(200, U[1] + U[3] + 14, "1", size=11, anchor="start"); s.text(200, 320, "0..*", size=11, anchor="start")
    P([(340, 370), (420, 370), (420, 330), (560, 330)], arrow=None)
    s.text(350, 384, "0..*", size=11, anchor="start"); s.text(552, 344, "1", size=11, anchor="end")
    P([(340, 420), (380, 420), (380, 700), (560, 700)], arrow=None, label="evento", lpos=(380, 600), lsize=11)
    s.text(350, 434, "0..*", size=11, anchor="start"); s.text(552, 714, "1", size=11, anchor="end")
    # Preferencias
    P([(40, 190), (20, 190), (20, 560), (40, 560)], arrow=None)
    s.text(30, 182, "1", size=11, anchor="end"); s.text(4, 578, "0..1", size=11, anchor="start")
    # ViewSet ..> Pedido
    P([(560, 900), (490, 900), (490, 470), (560, 470)], arrow="open", dash="6 4", label="«usa»", lpos=(490, 780), lsize=11)
    P([(960, 900), (1040, 900), (1040, 680), (960, 680)], arrow="open", dash="6 4", label="«registra»", lpos=(1040, 790), lsize=11)
    save("fig_classes", s)


# =====================================================================
# 5. Diagrama de atividades
# =====================================================================
def atividades():
    s = SVG(1280, 1010)
    cols = [("Operador", 20, 300), ("Sistema (API)", 300, 860), ("Gestor", 860, 1260)]
    for n, x0, x1 in cols:
        s.rect(x0, 20, x1 - x0, 970, rx=0, fill="#ffffff", sw=1.4)
        s.rect(x0, 20, x1 - x0, 36, n, rx=0, fill="#e8edf6", weight="bold", size=14)
    act = lambda cx, cy, w, t: s.crect(cx, cy, w, 58, t, rx=20, fill="#f3f7ff", size=12)
    def end(cx, cy):
        s.circle(cx, cy, 13, sw=1.6); s.circle(cx, cy, 7, fill="#222")
    P = s.path
    s.circle(160, 90, 11, fill="#222")
    act(160, 170, 220, "Selecionar arquivos\nde entrega")
    act(160, 260, 220, "Solicitar finalização\nda produção")
    act(520, 260, 290, "Validar perfil, responsável\ne estado da OS")
    s.diamond(520, 350, 70, 54); s.text(478, 350, "válido?", size=11, anchor="end")
    act(765, 350, 170, "Recusar ação\n(HTTP 403/400)"); end(765, 425)
    s.diamond(520, 455, 70, 54); s.text(478, 455, "versão atual?", size=11, anchor="end")
    act(765, 520, 170, "Informar conflito\n(HTTP 409)"); end(765, 590)
    act(500, 570, 270, "Gravar entregáveis, status\nEM_APROVACAO e data de finalização")
    act(500, 660, 270, "Registrar histórico\ne gerar notificações")
    act(990, 660, 200, "Revisar entrega")
    s.diamond(990, 750, 70, 54); s.text(948, 750, "aprovar?", size=11, anchor="end")
    act(990, 840, 130, "Aprovar e\nliberar")
    act(1160, 840, 160, "Solicitar retrabalho\ncom motivo")
    s.diamond(570, 840, 70, 54); s.text(570, 800, "cancelamento pendente\nou sem entregável?", size=11)
    act(390, 910, 150, "Bloquear liberação\n(HTTP 409)"); end(390, 970)
    act(570, 910, 190, "Status FINALIZADO e\ndata de conclusão"); end(570, 970)
    act(765, 910, 150, "Status RETRABALHO_\nOPERADOR"); end(765, 970)
    P([(160, 101), (160, 141)]); P([(160, 199), (160, 231)]); P([(270, 260), (375, 260)])
    P([(520, 289), (520, 323)])
    P([(555, 350), (680, 350)], label="não", lpos=(615, 338), lsize=11)
    P([(765, 379), (765, 412)])
    P([(520, 377), (520, 428)], label="sim", lpos=(538, 402), lsize=11)
    P([(555, 455), (765, 455), (765, 491)], label="não", lpos=(640, 443), lsize=11)
    P([(765, 549), (765, 577)])
    P([(520, 482), (520, 541)], label="sim", lpos=(538, 512), lsize=11)
    P([(500, 599), (500, 631)])
    P([(635, 660), (890, 660)])
    P([(990, 689), (990, 723)])
    P([(1025, 750), (1160, 750), (1160, 811)], label="não", lpos=(1095, 738), lsize=11)
    P([(990, 777), (990, 811)], label="sim", lpos=(1008, 794), lsize=11)
    P([(925, 840), (605, 840)])
    P([(535, 840), (390, 840), (390, 881)], label="sim", lpos=(460, 828), lsize=11)
    P([(570, 867), (570, 881)])
    s.text(588, 874, "não", size=11, anchor="start")
    P([(1160, 869), (1160, 910), (840, 910)])
    P([(390, 939), (390, 957)]); P([(570, 939), (570, 957)]); P([(765, 939), (765, 957)])
    save("fig_atividades", s)


# =====================================================================
# 6. Diagrama de sequência
# =====================================================================
def sequencia():
    s = SVG(1300, 900)
    parts = [("Operador", 110, True), ("Interface React\n(SPA)", 360, False), ("API REST\n(PedidoViewSet)", 640, False),
             ("Banco de dados\n(SQLite)", 920, False), ("Armazenamento\nde arquivos", 1170, False)]
    for n, x, is_actor in parts:
        if is_actor:
            s.actor(x, 20, n)
        else:
            s.crect(x, 60, 190, 56, n, rx=4, fill="#e8edf6", weight="bold")
        s.path([(x, 130), (x, 870)], arrow=None, dash="6 5", sw=1.0)
    X = {n.split("\n")[0]: x for n, x, _ in parts}
    o, ui, api, bd, st = 110, 360, 640, 920, 1170
    for x, y0, y1 in [(ui, 160, 830), (api, 200, 790), (bd, 260, 320), (bd, 590, 690), (st, 540, 570)]:
        s.rect(x - 7, y0, 14, y1 - y0, rx=0, fill="#dfe7f5", sw=1.1)
    M = lambda x1, x2, y, t, dash=None: s.path([(x1, y), (x2, y)], arrow="filled" if not dash else "open", dash=dash,
                                              label=t, lpos=((x1 + x2) / 2, y - 12), lsize=11)
    M(o, ui - 7, 160, "1: selecionar arquivos e confirmar finalização")
    M(ui + 7, api - 7, 200, "2: POST /api/pedidos/{id}/finalizar_caso/\n(token JWT, updated_at, arquivos)")
    s.path([(api + 7, 228), (api + 60, 228), (api + 60, 248), (api + 7, 248)], label="3: validar token e perfil",
           lpos=(api + 70, 238), lanchor="start", lsize=11)
    M(api + 7, bd - 7, 270, "4: obter pedido com bloqueio (SELECT ... FOR UPDATE)")
    M(bd - 7, api + 7, 310, "5: pedido (status, responsável, updated_at)", dash="6 4")
    # alt
    s.rect(200, 340, 1060, 410, rx=0, fill="none", sw=1.2)
    s.add('<path d="M200,340 L262,340 L262,356 L254,366 L200,366 z" fill="#e8edf6" stroke="#222" stroke-width="1.2"/>')
    s.text(228, 353, "alt", size=12, weight="bold")
    s.text(272, 354, "[estado inválido ou versão divergente]", size=11, anchor="start")
    M(api - 7, ui + 7, 400, "6: 403/409 + mensagem de erro", dash="6 4")
    M(ui - 7, o, 440, "7: exibir aviso e recarregar dados", dash="6 4")
    s.add('<line x1="200" y1="480" x2="1260" y2="480" stroke="#222" stroke-width="1.1" stroke-dasharray="8 5"/>')
    s.text(272, 496, "[válido]", size=11, anchor="start")
    M(api + 7, st - 7, 550, "8: gravar arquivos de entrega")
    M(api + 7, bd - 7, 610, "9: INSERT anexo; UPDATE pedido (EM_APROVACAO, data_finalizacao)")
    M(api + 7, bd - 7, 660, "10: INSERT histórico e notificações")
    M(api - 7, ui + 7, 715, "11: 200 OK (novo status, updated_at)", dash="6 4")
    M(ui - 7, o, 790, "12: exibir caso “Em aprovação”", dash="6 4")
    save("fig_sequencia", s)


# =====================================================================
# 7. DER (modelo lógico implementado)
# =====================================================================
def der():
    s = SVG(1600, 1180)
    tb = s.tablebox
    U = tb(40, 40, 330, "usuario", [("id", "integer", "PK"), ("username", "varchar(150)", "UQ"), ("password", "varchar(128)", ""),
                                     ("first_name", "varchar(150)", ""), ("email", "varchar(254)", ""), ("role", "varchar(20)", ""),
                                     ("telefone", "varchar(20)", ""), ("cro", "varchar(20)", ""), ("is_active", "bool", ""),
                                     ("esta_arquivado", "bool", ""), ("cadastro_confirmado", "bool", "")])
    PD = tb(600, 40, 380, "pedido", [("id", "integer", "PK"), ("dentista_id", "integer", "FK"), ("operador_id", "integer", "FK"),
                                      ("origem_id", "integer", "FK"), ("raiz_id", "integer", "FK"), ("os_cliente", "varchar(100)", ""),
                                      ("nome_paciente", "varchar(100)", ""), ("idade_paciente", "smallint", ""),
                                      ("nome_doutor", "varchar(150)", ""), ("elementos", "text (JSON)", ""),
                                      ("componentes_implante", "text (JSON)", ""), ("status", "varchar(30)", ""),
                                      ("urgente", "bool", ""), ("data_criacao", "datetime", ""), ("data_inicio", "datetime", ""),
                                      ("data_finalizacao", "datetime", ""), ("data_conclusao", "datetime", ""),
                                      ("prazo_ajustado", "datetime", ""), ("valor_total", "decimal(12,2)", ""),
                                      ("updated_at", "datetime", "")])
    IT = tb(1220, 40, 340, "item_pedido", [("id", "integer", "PK"), ("pedido_id", "integer", "FK"), ("servico", "varchar(150)", ""),
                                            ("abrangencia", "varchar(20)", ""), ("alvos", "JSON", ""), ("quantidade", "integer", ""),
                                            ("valor_unitario", "decimal(10,2)", "")])
    AX = tb(1220, 250, 340, "anexo", [("id", "integer", "PK"), ("pedido_id", "integer", "FK"), ("autor_id", "integer", "FK"),
                                       ("retirado_por_id", "integer", "FK"), ("arquivo", "varchar(100)", ""), ("origem", "varchar(10)", ""),
                                       ("entrega", "bool", ""), ("tamanho", "bigint", ""), ("uploaded_at", "datetime", ""),
                                       ("retirado_em", "datetime", ""), ("motivo_retirada", "text", "")])
    SC = tb(1220, 560, 340, "solicitacao_cancelamento", [("id", "integer", "PK"), ("pedido_id", "integer", "FK"),
                                                          ("solicitante_id", "integer", "FK"), ("decisor_id", "integer", "FK"),
                                                          ("motivo", "text", ""), ("estado", "varchar(12)", ""),
                                                          ("criado_em", "datetime", ""), ("decidido_em", "datetime", ""),
                                                          ("justificativa", "text", "")])
    HI = tb(600, 560, 380, "historico_pedidos", [("id", "integer", "PK"), ("pedido_id", "integer", "FK"), ("usuario_id", "integer", "FK"),
                                                   ("status_anterior", "varchar(30)", ""), ("status_novo", "varchar(30)", ""),
                                                   ("motivo_retrabalho", "text", ""), ("detalhes_alteracao", "text", ""),
                                                   ("data_transicao", "datetime", "")])
    NT = tb(40, 400, 330, "notificacao", [("id", "integer", "PK"), ("usuario_id", "integer", "FK"), ("pedido_id", "integer", "FK"),
                                           ("evento_id", "integer", "FK"), ("tipo", "varchar(30)", ""), ("mensagem", "varchar(255)", ""),
                                           ("criado_em", "datetime", ""), ("lido_em", "datetime", "")])
    PF = tb(40, 660, 330, "preferencias_notificacao", [("id", "integer", "PK"), ("usuario_id (único)", "integer", "FK"),
                                                         ("eventos", "JSON", ""), ("somente_urgentes", "bool", "")])
    SV = tb(40, 860, 330, "servico", [("id", "integer", "PK"), ("nome", "varchar(150)", "UQ"), ("valor", "decimal(10,2)", ""),
                                       ("ativo", "bool", ""), ("tipo", "varchar(20)", ""), ("requer_implante", "bool", "")])
    CF = tb(600, 860, 380, "configuracao", [("id", "integer", "PK"), ("inicio_expediente", "time", ""), ("fim_expediente", "time", ""),
                                             ("prazo_urgencia", "integer", "")])
    DE = tb(1220, 860, 340, "dia_excecao", [("id", "integer", "PK"), ("data", "date", "UQ"), ("trabalha", "bool", ""),
                                             ("descricao", "varchar(255)", "")])
    P = s.path
    card = lambda x, y, t, a="middle": s.text(x, y, t, size=12, weight="bold", anchor=a, color="#1f3b73")
    # usuario 1:N pedido (dentista / operador)
    P([(370, 90), (600, 90)], arrow=None, label="solicita (dentista_id)", lpos=(485, 76), lsize=11)
    card(380, 104, "1", "start"); card(590, 104, "N", "end")
    P([(370, 150), (600, 150)], arrow=None, label="produz (operador_id)", lpos=(485, 136), lsize=11)
    card(380, 164, "0..1", "start"); card(590, 164, "N", "end")
    # pedido 1:N item, anexo, cancelamento
    P([(980, 90), (1220, 90)], arrow=None); card(990, 104, "1", "start"); card(1210, 104, "N", "end")
    P([(980, 300), (1220, 300)], arrow=None); card(990, 314, "1", "start"); card(1210, 314, "N", "end")
    P([(980, 420), (1100, 420), (1100, 610), (1220, 610)], arrow=None); card(990, 434, "1", "start"); card(1210, 624, "N", "end")
    # pedido 1:N historico
    P([(790, PD[1] + PD[3]), (790, 560)], arrow=None); card(802, PD[1] + PD[3] + 14, "1", "start"); card(802, 550, "N", "start")
    # usuario 1:N historico
    P([(370, 230), (500, 230), (500, 610), (600, 610)], arrow=None, label="registra", lpos=(500, 380), lsize=11)
    card(380, 244, "1", "start"); card(590, 624, "N", "end")
    # notificacao
    P([(205, U[1] + U[3]), (205, 400)], arrow=None, label="recebe", lpos=(205, 370), lsize=11)
    card(215, U[1] + U[3] + 14, "1", "start"); card(215, 392, "N", "start")
    P([(370, 450), (450, 450), (450, 400), (600, 400)], arrow=None); card(380, 464, "N", "start"); card(590, 414, "1", "end")
    P([(370, 500), (540, 500), (540, 680), (600, 680)], arrow=None); card(380, 514, "N", "start"); card(590, 694, "1", "end")
    # preferencias 1:1
    P([(40, 200), (20, 200), (20, 700), (40, 700)], arrow=None); card(30, 192, "1", "end"); card(30, 716, "1", "start")
    # auto-relacionamento pedido
    P([(980, 140), (1040, 140), (1040, 190), (980, 190)], arrow=None, label="origem / raiz", lpos=(1050, 165), lanchor="start", lsize=11)
    card(990, 132, "0..1", "start"); card(990, 205, "N", "start")
    s.text(800, 1120, "Tabelas sem chave estrangeira: servico (catálogo), configuracao (registro único) e dia_excecao (calendário). "
                      "As colunas autor_id, retirado_por_id, solicitante_id e decisor_id também referenciam usuario.", size=12)
    save("fig_der", s)


for f in (bpmn, estados, casos_uso, classes, atividades, sequencia, der):
    f()
import json
json.dump(SIZES, open(os.path.join(OUT, "sizes.json"), "w"))
print(SIZES)
