# -*- coding: utf-8 -*-
"""Conteúdo do Capítulo 6 - Resultados e Discussão."""

FONTE = "Fonte: Elaborado pelo autor (2026)."
B = []
h = lambda t: B.append(("h2", t))
p = lambda t: B.append(("p", t))
cap = lambda t: B.append(("cap", t))
fonte = lambda t=FONTE: B.append(("fonte", t))
tab = lambda name: B.append(("tab", name))


def brl(v, dec=2):
    s = f"{v:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return "R$ " + s


def num(v):
    return f"{v:,}".replace(",", ".")


# ---------------- APF ----------------
PESO = {"ALI": {"Baixa": 7, "Média": 10, "Alta": 15}, "AIE": {"Baixa": 5, "Média": 7, "Alta": 10},
        "EE": {"Baixa": 3, "Média": 4, "Alta": 6}, "SE": {"Baixa": 4, "Média": 5, "Alta": 7},
        "CE": {"Baixa": 3, "Média": 4, "Alta": 6}}


def cx_ali(ret, det):
    col = 0 if det < 20 else (1 if det <= 50 else 2)
    row = 0 if ret == 1 else (1 if ret <= 5 else 2)
    return [["Baixa", "Baixa", "Média"], ["Baixa", "Média", "Alta"], ["Média", "Alta", "Alta"]][row][col]


def cx_ee(ftr, det):
    col = 0 if det <= 4 else (1 if det <= 15 else 2)
    row = 0 if ftr <= 1 else (1 if ftr == 2 else 2)
    return [["Baixa", "Baixa", "Média"], ["Baixa", "Média", "Alta"], ["Média", "Alta", "Alta"]][row][col]


def cx_se(ftr, det):  # SE e CE
    col = 0 if det <= 5 else (1 if det <= 19 else 2)
    row = 0 if ftr <= 1 else (1 if ftr <= 3 else 2)
    return [["Baixa", "Baixa", "Média"], ["Baixa", "Média", "Alta"], ["Média", "Alta", "Alta"]][row][col]


# (nome, RET, DET)
DADOS = [
    ("Usuário (inclui preferências de notificação)", 2, 19),
    ("Serviço", 1, 7),
    ("Ordem de serviço (itens, anexos, histórico e cancelamentos)", 5, 55),
    ("Expediente e dias de exceção", 2, 6),
    ("Notificação", 1, 7),
]
DADOS_ROWS = []
for n, r, d in DADOS:
    c = cx_ali(r, d)
    DADOS_ROWS.append((n, "ALI", r, d, c, PESO["ALI"][c]))

# (RF, função, tipo, FTR, DET)
TRANS = [
    ("RF001", "Autenticar usuário", "EE", 1, 3),
    ("RF002", "Incluir usuário", "EE", 1, 12),
    ("RF002", "Alterar usuário", "EE", 1, 12),
    ("RF002", "Arquivar usuário", "EE", 1, 3),
    ("RF002", "Alterar perfil pessoal", "EE", 1, 8),
    ("RF002", "Consultar usuários", "CE", 1, 10),
    ("RF003", "Incluir serviço", "EE", 1, 7),
    ("RF003", "Alterar serviço", "EE", 1, 7),
    ("RF003", "Desativar serviço", "EE", 1, 3),
    ("RF003", "Consultar serviços", "CE", 1, 7),
    ("RF004", "Alterar expediente", "EE", 1, 3),
    ("RF004", "Incluir dia de exceção", "EE", 1, 4),
    ("RF004", "Excluir dia de exceção", "EE", 1, 2),
    ("RF004", "Consultar expediente e exceções", "CE", 1, 6),
    ("RF005", "Registrar ordem de serviço", "EE", 4, 22),
    ("RF005", "Editar ordem de serviço", "EE", 4, 22),
    ("RF006", "Calcular orçamento e previsão de entrega", "SE", 3, 10),
    ("RF007", "Enviar arquivo", "EE", 2, 6),
    ("RF007", "Baixar arquivo", "CE", 1, 4),
    ("RF007", "Retirar arquivo", "EE", 2, 5),
    ("RF008", "Atribuir responsável", "EE", 2, 4),
    ("RF008", "Atribuir em lote", "EE", 2, 4),
    ("RF009", "Iniciar produção", "EE", 3, 3),
    ("RF009", "Finalizar produção", "EE", 3, 6),
    ("RF009", "Remover início da produção", "EE", 3, 5),
    ("RF010", "Aprovar e liberar entrega", "EE", 3, 3),
    ("RF011", "Solicitar retrabalho", "EE", 3, 5),
    ("RF012", "Solicitar informação ao cliente", "EE", 3, 5),
    ("RF012", "Atender solicitação", "EE", 4, 5),
    ("RF013", "Solicitar cancelamento", "EE", 3, 5),
    ("RF013", "Decidir cancelamento", "EE", 3, 6),
    ("RF013", "Cancelar pelo gestor", "EE", 3, 5),
    ("RF014", "Registrar comentário interno", "EE", 3, 4),
    ("RF014", "Consultar histórico", "CE", 2, 8),
    ("RF015", "Consultar fila com filtros e indicadores", "SE", 2, 22),
    ("RF015", "Consultar detalhes da ordem de serviço", "CE", 3, 30),
    ("RF016", "Consultar notificações", "CE", 2, 7),
    ("RF016", "Marcar notificação como lida", "EE", 1, 2),
    ("RF016", "Marcar todas como lidas", "EE", 1, 1),
    ("RF016", "Alterar preferências de notificação", "EE", 1, 8),
    ("RF017", "Emitir relatório financeiro", "SE", 2, 10),
    ("RF017", "Exportar relatório em CSV", "SE", 2, 10),
    ("RF018", "Alterar prioridade", "EE", 3, 3),
]
TRANS_ROWS = []
for rf, n, t, ftr, det in TRANS:
    c = cx_ee(ftr, det) if t == "EE" else cx_se(ftr, det)
    TRANS_ROWS.append((rf, n, t, ftr, det, c, PESO[t][c]))

PF_DADOS = sum(r[-1] for r in DADOS_ROWS)
PF_TRANS = sum(r[-1] for r in TRANS_ROWS)
PF = PF_DADOS + PF_TRANS
RESUMO = []
for t in ["ALI", "AIE", "EE", "SE", "CE"]:
    rows = [r for r in DADOS_ROWS if r[1] == t] + [r for r in TRANS_ROWS if r[2] == t]
    cnt = {c: sum(1 for r in rows if r[-2] == c) for c in ["Baixa", "Média", "Alta"]}
    RESUMO.append((t, cnt["Baixa"], cnt["Média"], cnt["Alta"], len(rows), sum(r[-1] for r in rows)))

# ---------------- estimativa ----------------
H_PF = 10          # premissa: horas por ponto de função
H_DIA = 6          # horas produtivas por dia
DIAS_MES = 21
EQUIPE = 3
VALOR_H = 80.0     # premissa: custo da hora de desenvolvimento
HORAS = PF * H_PF
MESES = HORAS / (H_DIA * DIAS_MES * EQUIPE)
CUSTO = HORAS * VALOR_H
ESTIMATIVA = [
    ("Tamanho funcional", f"{PF} PF", "Contagem apresentada no Quadro 24"),
    ("Produtividade adotada", f"{H_PF} horas por PF", "Premissa de referência, sem base histórica própria"),
    ("Esforço estimado", f"{num(HORAS)} horas", f"{PF} PF × {H_PF} h/PF"),
    ("Equipe considerada", f"{EQUIPE} desenvolvedores", f"{H_DIA} horas produtivas por dia e {DIAS_MES} dias úteis por mês"),
    ("Prazo estimado", f"{MESES:.1f} meses".replace(".", ","), f"{num(HORAS)} h ÷ ({EQUIPE} × {H_DIA} h × {DIAS_MES} dias)"),
    ("Custo da hora", brl(VALOR_H), "Premissa de mercado, a ser validada"),
    ("Custo estimado de desenvolvimento", brl(CUSTO), f"{num(HORAS)} h × {brl(VALOR_H)}"),
]

PRODUTO = [
    ("Requisitos funcionais implementados", "18 de 18", "Quadro 3"),
    ("Regras de negócio implementadas", "17", "Quadro 5"),
    ("Tamanho funcional", f"{PF} pontos de função", "Seção 6.2"),
    ("Código Python (backend, incluindo testes)", "cerca de 3.400 linhas", "Pasta src"),
    ("Código TypeScript (frontend)", "cerca de 7.800 linhas", "Pasta frontend/src"),
    ("Recursos da API", "4 recursos REST e 28 ações de negócio", "PedidoViewSet e demais ViewSets"),
    ("Telas", "12", "Pasta frontend/src/views"),
    ("Tabelas do domínio", "11", "Figura 8"),
    ("Migrações do banco de dados", "25", "Pasta src/pedidos/migrations"),
    ("Casos de teste automatizados", "95, todos aprovados", "Execução de 6 dez. 2026"),
]

# ---------------- portabilidade ----------------
PORTA = [
    ("Navegador e instalação no cliente", "Aplicação web de página única, sem instalação. Verificada no Microsoft Edge (Chromium), em computador e em emulação de celular.", "Testar no Firefox e no Safari antes da implantação."),
    ("Tamanhos de tela", "Layout responsivo para monitor, notebook e celular; tabelas viram cartões em telas estreitas.", "Adequado. Ampliar a verificação em dispositivos reais."),
    ("Sistema operacional do servidor", "Python e Node.js são multiplataforma; o desenvolvimento ocorreu no Windows 11, sem dependência de recursos do sistema.", "Validar a execução em Linux, ambiente usual de hospedagem."),
    ("Banco de dados", "Acesso pelo ORM do Django; o SQLite está definido diretamente no arquivo de configurações.", "Ler a conexão de variáveis de ambiente, migrar para PostgreSQL e executar os testes nesse banco."),
    ("Armazenamento de arquivos", "Arquivos clínicos e de entrega gravados no disco local do servidor.", "Usar armazenamento de objetos em nuvem, com cópia de segurança."),
    ("Configuração", "Chave secreta, modo de depuração, hosts e origens permitidas lidos do arquivo .env.", "Adequado. Estender o mesmo tratamento ao banco de dados."),
    ("Implantação", "Versões das dependências fixadas; o frontend gera arquivos estáticos com o Vite.", "Incluir um servidor de aplicação para produção, como o Gunicorn, configurar os arquivos estáticos e criar um contêiner."),
    ("Idioma e fuso horário", "Interface em português e fuso America/Sao_Paulo.", "Adequado ao mercado brasileiro; outros fusos exigiriam ajustes no cálculo de prazos."),
    ("Substituição e saída de dados", "Relatório financeiro exportável em CSV.", "Oferecer exportação completa das ordens de serviço e dos arquivos ao fim do contrato."),
]

# ---------------- proposta ----------------
PLANOS = [
    ("Essencial", "até 3", "ilimitados", "20 GB", "E-mail, em horário comercial", 249.0),
    ("Profissional", "até 8", "ilimitados", "60 GB", "E-mail e chat, em horário comercial", 499.0),
    ("Laboratório Plus", "ilimitados", "ilimitados", "200 GB", "Prioritário, com atendimento por telefone", 899.0),
]
IMPLANTACAO = 1500.0
PLANOS_ROWS = [(n, u, c, a, s, brl(m), brl(m * 10)) for n, u, c, a, s, m in PLANOS]

CUSTOS = [
    ("Infraestrutura em nuvem (servidor, banco PostgreSQL e armazenamento)", 900.0),
    ("Domínio, e-mail e ferramentas de suporte", 150.0),
    ("Manutenção evolutiva e suporte (dedicação parcial de um desenvolvedor)", 4000.0),
]
CUSTO_MES = sum(v for _, v in CUSTOS)
EQUILIBRIO = CUSTO_MES / PLANOS[1][-1]
CUSTOS_ROWS = [(n, brl(v)) for n, v in CUSTOS] + [("Total mensal", brl(CUSTO_MES))]

OS_MES, MIN_OS, CUSTO_H_LAB = 300, 5, 25.0
HORAS_ECON = OS_MES * MIN_OS / 60
ECON = HORAS_ECON * CUSTO_H_LAB

# ======================= texto =======================
p("Este capítulo apresenta os resultados obtidos com o desenvolvimento do Cadify. São apresentados a análise de portabilidade do protótipo, as métricas de tamanho, esforço e custo, as métricas do produto e a proposta comercial elaborada a partir do modelo de negócio definido no Capítulo 2. Ao final, os resultados são discutidos em relação aos objetivos do trabalho.")

h("6.1 Análise de Portabilidade")
p("A portabilidade é a característica de qualidade que indica o grau de eficácia e eficiência com que um sistema pode ser transferido de um ambiente de hardware, software ou operação para outro. A norma ISO/IEC 25010 a divide em três subcaracterísticas: adaptabilidade, capacidade de ser instalado e capacidade de substituir outro produto com a mesma finalidade (ISO, 2011).")
p("Para o Cadify, a análise considerou os ambientes em que o sistema precisa funcionar: o navegador e o dispositivo do usuário, o servidor que executa a API, o banco de dados e o armazenamento dos arquivos. O Quadro 21 apresenta a situação do protótipo em cada aspecto e a ação recomendada para o ambiente de produção.")
cap("Quadro 21 – Análise de portabilidade do protótipo")
tab("porta")
fonte()
p("No lado do usuário, a portabilidade é favorecida pela arquitetura adotada: por ser uma aplicação web responsiva, o Cadify não exige instalação e se adapta a diferentes tamanhos de tela, o que atende ao requisito RNF010. No lado do servidor, o uso do ORM e de bibliotecas multiplataforma reduz a dependência do ambiente, mas a análise identificou pontos que precisam ser resolvidos antes da implantação em produção: a configuração fixa do banco de dados, o armazenamento local dos arquivos e a ausência de uma configuração de implantação. Esses pontos não afetam o funcionamento do protótipo, mas determinam o esforço necessário para hospedá-lo em um provedor de nuvem.")

h("6.2 Métricas de tamanho: Análise de Pontos de Função")
p("A Análise de Pontos de Função (APF) mede o tamanho funcional de um software a partir da visão do usuário, independentemente da linguagem ou da tecnologia utilizada. O método, mantido pelo International Function Point Users Group (IFPUG), classifica as funcionalidades em funções de dados, divididas em Arquivos Lógicos Internos (ALI) e Arquivos de Interface Externa (AIE), e funções de transação, divididas em Entradas Externas (EE), Saídas Externas (SE) e Consultas Externas (CE). Cada função recebe uma complexidade baixa, média ou alta, de acordo com a quantidade de tipos de dados (DET), de registros lógicos (RET) e de arquivos referenciados (FTR), e essa complexidade determina sua quantidade de pontos (IFPUG, 2010).")
p("Segundo Vazquez, Simões e Albert (2013), a medição do tamanho funcional permite estimar esforço, prazo e custo de forma independente da tecnologia, além de servir de base para comparar projetos e acompanhar a produtividade. Neste trabalho, foi realizada a contagem da aplicação na versão descrita no Capítulo 5, a partir dos requisitos funcionais do Quadro 3 e do modelo de dados da Figura 8. Foi utilizado o tamanho não ajustado, uma vez que o fator de ajuste se tornou opcional nas versões recentes do método.")
p("As funções de dados correspondem aos grupos de dados mantidos pelo sistema e reconhecidos pelo usuário. Tabelas que só existem em função de outra, como os itens, anexos, histórico e solicitações de cancelamento da ordem de serviço, foram consideradas registros lógicos do mesmo arquivo. O Cadify não utiliza dados mantidos por outros sistemas, por isso não há Arquivos de Interface Externa. O Quadro 22 apresenta as funções de dados.")
cap("Quadro 22 – Contagem das funções de dados")
tab("dados")
fonte()
p("As funções de transação foram identificadas a partir de cada requisito funcional. As transições de estado foram contadas como entradas externas, pois alteram a ordem de serviço, registram o histórico e geram notificações. Os relatórios e a consulta da fila foram contados como saídas externas, pois apresentam dados calculados, como totais e indicadores. O Quadro 23 apresenta essas funções.")
cap("Quadro 23 – Contagem das funções de transação")
tab("trans")
fonte()
p(f"O Quadro 24 resume a contagem. O Cadify possui {PF} pontos de função não ajustados, dos quais {PF_DADOS} correspondem às funções de dados e {PF_TRANS} às funções de transação.")
cap("Quadro 24 – Resumo da contagem de pontos de função")
tab("resumo")
fonte()

h("6.3 Estimativa de esforço, prazo e custo")
p("A partir do tamanho funcional, o esforço pode ser estimado multiplicando-se a quantidade de pontos de função por um índice de produtividade, expresso em horas por ponto de função. Vazquez, Simões e Albert (2013) recomendam que esse índice seja obtido do histórico da própria organização, pois varia com a tecnologia, a experiência da equipe e o processo adotado. Como este é o primeiro projeto medido, não há histórico disponível, e foram adotadas as premissas apresentadas no Quadro 25.")
cap("Quadro 25 – Estimativa de esforço, prazo e custo")
tab("estimativa")
fonte("Fonte: Elaborado pelo autor (2026). As premissas de produtividade e de custo da hora são valores de referência e devem ser revistas quando houver dados históricos.")
p(f"O resultado indica que uma equipe de {EQUIPE} desenvolvedores levaria cerca de {MESES:.1f} meses para construir as funcionalidades do Cadify em um projeto comercial, com custo aproximado de {brl(CUSTO)}. Esse valor não corresponde às horas gastas neste trabalho, que não foram controladas, mas representa o investimento necessário para reproduzir o produto e serve de referência para a proposta comercial da seção 6.5.".replace(f"{MESES:.1f}", f"{MESES:.1f}".replace(".", ",")))

h("6.4 Métricas do produto")
p("Além do tamanho funcional, foram levantadas métricas que descrevem o produto entregue e o grau de atendimento à especificação. O Quadro 26 apresenta esses valores.")
cap("Quadro 26 – Métricas do produto")
tab("produto")
fonte()
p("Todos os requisitos funcionais e regras de negócio especificados no Capítulo 3 foram implementados, e o conjunto de 95 testes automatizados verifica as regras de transição, as permissões e o controle de concorrência. A existência de 25 migrações reflete a evolução incremental descrita no Capítulo 4: cada rodada de revisão alterou o modelo de dados sem perda dos registros existentes.")

h("6.5 Proposta Comercial")
p("A proposta comercial segue o modelo de negócio definido no Business Model Canvas do Capítulo 2, que prevê a oferta do Cadify como software como serviço (SaaS), com planos mensais e anuais. Nesse modelo, o laboratório de prótese é o cliente contratante, e os dentistas e clínicas que enviam ordens de serviço acessam o sistema sem custo, o que estimula sua adesão e aumenta o valor da plataforma para o laboratório.")
p("O serviço contratado inclui o acesso ao sistema pela internet, a hospedagem, as cópias de segurança diárias, as atualizações e o suporte técnico. Os planos foram definidos pela quantidade de usuários internos do laboratório, que são os gestores e operadores, e pelo espaço de armazenamento, já que os arquivos de escaneamento e de projeto representam o principal consumo de recursos. O Quadro 27 apresenta os planos propostos.")
cap("Quadro 27 – Planos propostos para o Cadify")
tab("planos")
fonte("Fonte: Elaborado pelo autor (2026). Valores propostos, sujeitos a validação com laboratórios.")
p(f"A contratação inclui uma taxa única de implantação de {brl(IMPLANTACAO)}, que cobre a configuração do expediente e dos dias de exceção, o cadastro do catálogo de serviços e dos usuários e um treinamento remoto de quatro horas. O plano anual corresponde a dez mensalidades, o que equivale a dois meses de desconto. As demais condições propostas são: contrato mensal sem fidelidade, reajuste anual pelo IPCA, disponibilidade mínima de 99% ao mês, exportação dos dados ao fim do contrato e validade da proposta de 30 dias.")
p("Como as ordens de serviço contêm dados de pacientes, incluindo informações sobre sua saúde, o tratamento desses dados está sujeito à Lei Geral de Proteção de Dados Pessoais, que classifica dados referentes à saúde como dados pessoais sensíveis (BRASIL, 2018). Por isso, o contrato deve definir o laboratório como controlador dos dados e o Cadify como operador, além de descrever as medidas de segurança adotadas, como o acesso autenticado aos arquivos e o registro das operações.")
p(f"Para avaliar a viabilidade da proposta, foram estimados os custos mensais de operação apresentados no Quadro 28. Com esses custos, o ponto de equilíbrio é atingido com cerca de {round(EQUILIBRIO)} laboratórios no plano Profissional.")
cap("Quadro 28 – Custos mensais estimados de operação")
tab("custos")
fonte("Fonte: Elaborado pelo autor (2026). Valores estimados, sujeitos a cotação com fornecedores.")
p(f"Do ponto de vista do laboratório, o retorno pode ser estimado pelo tempo economizado na comunicação e no controle das ordens de serviço. Considerando, como exemplo, um laboratório que recebe {OS_MES} ordens de serviço por mês e economiza {MIN_OS} minutos em cada uma com a centralização das informações e dos arquivos, a economia seria de {num(int(HORAS_ECON))} horas mensais. Com um custo de {brl(CUSTO_H_LAB)} por hora de trabalho, isso representa {brl(ECON)} por mês, valor superior à mensalidade do plano Profissional. Esses números são ilustrativos e devem ser confirmados com dados de laboratórios reais.")
p("Antes da comercialização, alguns requisitos técnicos precisam ser atendidos. O protótipo atende a um único laboratório por instalação, de modo que a oferta como SaaS exige separar os dados de cada laboratório, seja por instalações independentes, seja por um modelo com vários laboratórios no mesmo banco, como o elaborado na disciplina de Banco de Dados II. Também são necessários a migração para o PostgreSQL, o armazenamento de arquivos em nuvem, a ativação das regras de complexidade de senha e a documentação exigida pela LGPD.")

h("6.6 Discussão dos resultados")
p("O objetivo geral do trabalho, desenvolver uma aplicação web para centralizar e gerenciar o ciclo de vida das ordens de serviço de laboratórios de prótese dentária, foi atingido no nível de protótipo. O sistema implementa o fluxo completo, do registro pelo cliente até a liberação da entrega, com controle de estados, rastreabilidade pelo histórico, tratamento separado do retrabalho do operador e das pendências do cliente, e controle de acesso por perfil.")
p("Os resultados também evidenciam limitações. O limite de trabalho em andamento, previsto nos princípios Kanban, não foi implementado; a visualização dos arquivos STL e PLY ainda depende de software externo; e a verificação da interface foi feita em um único navegador. Além disso, as métricas de esforço e custo dependem de premissas que precisam ser validadas, e a proposta comercial ainda não foi apresentada a laboratórios. Esses pontos, junto com os requisitos técnicos para a comercialização, orientam os trabalhos futuros apresentados nas Considerações finais.")

REFS = [
    ("BRASIL. Lei nº 13.709, de 14 de agosto de 2018. Lei Geral de Proteção de Dados Pessoais (LGPD). ", "Diário Oficial da União", ": seção 1, Brasília, DF, 15 ago. 2018. Disponível em: https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm. Acesso em: 6 dez. 2026."),
    ("INTERNATIONAL FUNCTION POINT USERS GROUP (IFPUG). ", "Function point counting practices manual", ": release 4.3.1. Princeton Junction: IFPUG, 2010."),
    ("VAZQUEZ, Carlos Eduardo; SIMÕES, Guilherme Siqueira; ALBERT, Renato Machado. ", "Análise de pontos de função", ": medição, estimativas e gerenciamento de projetos de software. 13. ed. São Paulo: Érica, 2013."),
]
