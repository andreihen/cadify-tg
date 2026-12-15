# -*- coding: utf-8 -*-
"""Conteúdo do Capítulo 5 - Desenvolvimento."""

FONTE = "Fonte: Elaborado pelo autor (2026)."
FONTE_COD = "Fonte: Elaborado pelo autor (2026), a partir do código-fonte do Cadify."
B = []
h = lambda t: B.append(("h2", t))
p = lambda t: B.append(("p", t))
cap = lambda t: B.append(("cap", t))
fonte = lambda t=FONTE: B.append(("fonte", t))
fig = lambda name, rot=False: B.append(("fig", name, rot))
code = lambda txt: B.append(("code", txt.strip("\n")))

ESTRUTURA = [
    ("src/core", "Configurações do projeto Django: banco de dados, autenticação JWT, CORS, fuso horário, limites de upload e rotas da API."),
    ("src/pedidos/models.py", "Modelos de dados: usuário, serviço, ordem de serviço, itens, anexos, histórico, cancelamento e notificações."),
    ("src/pedidos/serializers.py", "Validação dos dados recebidos e conversão das entidades para JSON."),
    ("src/pedidos/api_views.py, production.py e interactions.py", "Recursos da API e ações de transição de estado, divididos entre o fluxo principal, a produção e as interações com o cliente."),
    ("src/pedidos/notifications.py, billing.py e order_queries.py", "Geração de notificações, cálculo de valores e consultas da fila com filtros."),
    ("src/pedidos/migrations", "Histórico das alterações do banco de dados (25 migrações)."),
    ("src/pedidos/tests.py, test_r3.py e test_r4.py", "Testes automatizados da API e das regras de negócio."),
    ("frontend/src/views", "Telas da aplicação, como início, fila, nova solicitação, detalhes, financeiro e administração."),
    ("frontend/src/components e services", "Componentes reutilizáveis, como cabeçalho, filtros, odontograma e arquivos, e serviços de acesso à API."),
]

p("Este capítulo descreve a implementação do protótipo do Cadify. São apresentados a organização do código, os trechos que implementam as principais regras de negócio e as telas do sistema. Os trechos de código foram resumidos para facilitar a leitura, e os comentários iniciados por # ou // foram acrescentados para este trabalho.")

# ---------------- 5.1 ----------------
h("5.1 Organização do projeto")
p("O repositório é dividido em duas partes: a pasta src contém o backend em Django, e a pasta frontend contém a aplicação React. No backend, as regras do negócio estão concentradas no aplicativo pedidos, enquanto a pasta core reúne as configurações gerais. Na versão descrita neste trabalho, o backend possui cerca de 3.400 linhas de código Python, incluindo os testes, e o frontend cerca de 7.800 linhas de TypeScript. O Quadro 14 apresenta a função de cada parte.")
cap("Quadro 14 – Organização do código-fonte do Cadify")
B.append(("estrutura_table",))
fonte()

# ---------------- 5.2 ----------------
h("5.2 Modelo de dados e estados da ordem de serviço")
p("O modelo de dados foi implementado com as classes de modelo do Django, que o ORM converte em tabelas do banco relacional. Cada alteração nos modelos gera uma migração, arquivo que registra a mudança no esquema e permite reproduzi-la em outro banco de dados (DJANGO SOFTWARE FOUNDATION, 2026). O Quadro 15 mostra a definição dos estados da ordem de serviço, que correspondem ao diagrama de estados apresentado no Capítulo 3.")
cap("Quadro 15 – Estados da ordem de serviço no modelo Pedido")
code('''
class Pedido(models.Model):
    # Cada estado tem um código gravado no banco e um rótulo exibido na tela
    STATUS_CHOICES = (
        ('PENDENTE', 'Pendente'),
        ('INICIADO', 'Iniciado'),
        ('RETRABALHO_OPERADOR', 'Retrabalho Operador'),
        ('RETRABALHO_CLIENTE', 'Retrabalho Cliente'),
        ('EM_APROVACAO', 'Em Aprovação'),
        ('FINALIZADO', 'Finalizado'),
        ('CANCELADO', 'Cancelado'),
    )
    dentista = models.ForeignKey(Usuario, ...)   # cliente solicitante
    operador = models.ForeignKey(Usuario, ...)   # responsável pela produção
    status = models.CharField(choices=STATUS_CHOICES, default='PENDENTE', ...)
    updated_at = models.DateTimeField(auto_now=True)  # versão do registro
''')
fonte(FONTE_COD)
p("O campo updated_at é atualizado automaticamente a cada gravação e funciona como a versão do registro. Ele é a base do controle de concorrência descrito na seção 5.4. As ordens de serviço nunca são excluídas: o cancelamento é um estado, e a API responde com erro a qualquer tentativa de exclusão, o que preserva o histórico.")

# ---------------- 5.3 ----------------
h("5.3 Controle de acesso por perfil")
p("Toda requisição à API exige um token JWT válido. Depois de identificar o usuário, a API restringe as ordens de serviço que ele pode consultar ou alterar. Essa restrição foi implementada no método get_queryset do PedidoViewSet, apresentado no Quadro 16, que é usado por todas as ações sobre ordens de serviço. Dessa forma, uma ordem que não pertence ao usuário não é encontrada, mesmo que o identificador seja informado diretamente na URL.")
cap("Quadro 16 – Restrição das ordens de serviço visíveis para cada perfil")
code('''
def get_queryset(self):
    user = self.request.user
    queryset = Pedido.objects.select_related('dentista', 'operador')
    # Nas ações que alteram a ordem, a linha fica bloqueada até o fim da transação
    if self.action in ACOES_DE_ALTERACAO:
        queryset = queryset.select_for_update(of=('self',))
    if is_gestor(user):                  # gestor e administrador: todas as ordens
        return queryset.order_by('-urgente', '-data_criacao')
    elif user.role == 'OPERADOR':        # operador: apenas as atribuídas a ele
        return queryset.filter(operador=user).order_by('-urgente', '-data_criacao')
    else:                                # cliente: apenas as que ele registrou
        return queryset.filter(dentista=user).order_by('-urgente', '-data_criacao')
''')
fonte(FONTE_COD)
p("Além da visibilidade, cada ação verifica o papel do usuário em relação à ordem de serviço, por meio de funções auxiliares como is_gestor, is_owner e is_assigned_operator. Quando a verificação falha, a API responde com o código HTTP 403 (proibido).")

# ---------------- 5.4 ----------------
h("5.4 Transições de estado e controle de concorrência")
p("Cada transição de estado é uma ação da API, como iniciar_producao, finalizar_caso e aprovar_caso. Todas seguem a mesma sequência de verificações: permissão do usuário, estado atual da ordem, versão do registro e regras específicas da ação. Somente depois dessas verificações o novo estado é gravado e o evento é registrado no histórico. O Quadro 17 apresenta a ação de aprovação, executada pelo gestor.")
cap("Quadro 17 – Ação de aprovação e liberação da entrega")
code('''
@action(detail=True, methods=['post'])
@transaction.atomic                       # tudo ou nada: falhas desfazem a gravação
def aprovar_caso(self, request, pk=None):
    pedido = self.get_object()            # já filtrado e bloqueado (Quadro 16)
    if not is_gestor(request.user):       # 1. permissão (RN: aprovação exclusiva)
        return forbidden('Apenas o gestor pode aprovar e liberar o caso.')
    erro = invalid_transition(pedido, {'EM_APROVACAO'})   # 2. estado de origem
    if erro:
        return erro                       # HTTP 409 com os estados aceitos
    if not check_concurrency(pedido, request):            # 3. versão do registro
        return Response({'error': 'Este caso foi modificado.'}, status=409)
    if pedido.cancelamentos.filter(estado='PENDENTE').exists():   # 4. regras
        return Response({'error': 'Decida a solicitação de cancelamento ...'}, status=409)
    status_anterior = pedido.status
    pedido.status = 'FINALIZADO'
    pedido.data_conclusao = timezone.now()
    pedido.save()                         # updated_at recebe uma nova versão
    registrar_historico(pedido, request.user, status_anterior, 'FINALIZADO')
    return Response({'status': 'Caso aprovado'})
''')
fonte(FONTE_COD)
p("A função check_concurrency compara a versão enviada pela interface com o valor de updated_at gravado no banco. Se outra pessoa alterou a ordem de serviço depois que a tela foi carregada, as versões são diferentes e a ação é recusada com o código HTTP 409. Esse mecanismo é conhecido como controle de concorrência otimista, porque não impede a leitura simultânea e só detecta o conflito no momento da gravação. Ele é complementado pelo bloqueio da linha com select_for_update, que impede que duas transações alterem a mesma ordem ao mesmo tempo, e pelo decorador transaction.atomic, que desfaz todas as gravações da ação caso alguma etapa falhe.")
p("A função registrar_historico grava a transição na tabela de histórico, com o usuário, os estados anterior e novo e o motivo, quando houver. Em seguida, ela gera as notificações para os envolvidos, de acordo com as preferências de cada usuário. Assim, o histórico e as notificações são produzidos pelo mesmo ponto do código, o que evita que uma transição seja registrada sem o aviso correspondente.")

# ---------------- 5.5 ----------------
h("5.5 Cálculo do prazo em horas úteis")
p("A previsão de entrega é calculada em horas úteis, considerando o horário de expediente do laboratório, os fins de semana e os dias de exceção cadastrados pelo gestor, como feriados ou sábados com expediente extra. O Quadro 18 apresenta o laço principal do cálculo.")
cap("Quadro 18 – Cálculo da previsão de entrega em horas úteis")
code('''
def calcular_prazo_horas_uteis(inicio, horas, inicio_expediente, fim_expediente):
    atual = ajustar_ao_expediente(timezone.localtime(inicio))
    restante = int(horas * 3600)               # prazo do serviço em segundos
    while restante > 0:
        atual = ajustar_ao_expediente(atual)   # pula noites, fins de semana e
                                               # dias sem expediente (DiaExcecao)
        fim_do_dia = atual.replace(hour=fim_expediente.hour,
                                   minute=fim_expediente.minute, second=0)
        disponivel = int((fim_do_dia - atual).total_seconds())
        if disponivel >= restante:             # o prazo termina hoje
            atual += timedelta(seconds=restante)
            restante = 0
        else:                                  # consome o dia e passa ao seguinte
            restante -= disponivel
            atual = (atual + timedelta(days=1)).replace(hour=inicio_expediente.hour,
                                                         minute=inicio_expediente.minute)
    return atual
''')
fonte("Fonte: Elaborado pelo autor (2026), a partir do código-fonte do Cadify, com nomes de variáveis traduzidos.")
p("Quando o cliente atende a uma solicitação de informação, o prazo é recalculado a partir do momento da resposta, porque o tempo em que a ordem de serviço aguardou o cliente não deve ser contado contra o laboratório.")

# ---------------- 5.6 ----------------
h("5.6 Integração do frontend com a API")
p("No frontend, o acesso à API é centralizado em uma instância do Axios. Um interceptador de requisições acrescenta o token de acesso a todas as chamadas, e um interceptador de respostas solicita um novo token quando o atual expira, repetindo a requisição original sem que o usuário precise entrar novamente. O Quadro 19 mostra esse mecanismo e o tratamento do conflito de versão na tela de detalhes.")
cap("Quadro 19 – Envio do token e tratamento do conflito de versão no frontend")
code('''
// services/api.ts: o token é anexado a todas as requisições
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// views/DetalhesPedido.tsx: execução de uma ação sobre a ordem de serviço
try {
  // a versão lida na tela acompanha a requisição
  await api.post(`/pedidos/${id}/${endpoint}/`, { ...payload, updated_at: version });
  setSuccess('Ação registrada.');
  await fetchData();
} catch (e) {
  setError(apiError(e, 'Não foi possível concluir a ação.'));
  // conflito: outra pessoa alterou a ordem; a tela é recarregada
  if (e.response?.status === 409) await fetchData();
}
''')
fonte(FONTE_COD)
p("A interface também usa o estado da ordem de serviço e o perfil do usuário para decidir quais botões exibir. Essa verificação melhora a experiência de uso, mas não substitui a validação do servidor: mesmo que um botão seja exibido indevidamente, a API recusa a ação.")

# ---------------- 5.7 ----------------
h("5.7 Testes automatizados")
p("Os testes foram escritos com a classe APITestCase do Django REST Framework, que cria um banco de dados temporário para cada execução e permite simular requisições autenticadas com diferentes perfis. O Quadro 20 apresenta um teste que verifica se a aprovação é recusada quando a ordem de serviço não está aguardando a revisão do gestor.")
cap("Quadro 20 – Teste da regra de aprovação")
code('''
def test_aprovacao_fora_de_em_aprovacao_e_rejeitada(self):
    pedido = self.create_order()          # ordem recém-criada, em PENDENTE
    self.authenticate(self.gestor)
    response = self.client.post(
        f'/api/pedidos/{pedido.id}/aprovar_caso/',
        {'updated_at': self.version(pedido)},
        format='json',
    )
    self.assertEqual(response.status_code, 409)   # transição recusada
    pedido.refresh_from_db()
    self.assertEqual(pedido.status, 'PENDENTE')   # nada foi alterado
''')
fonte(FONTE_COD)
p("Testes desse tipo foram escritos para as transições permitidas e proibidas de cada perfil. Também há testes que simulam requisições simultâneas, executadas em paralelo, para verificar que o sistema não grava duas alterações conflitantes. O conjunto completo é executado com o comando python manage.py test pedidos.")

# ---------------- 5.8 ----------------
h("5.8 Telas do sistema")
p("Esta seção apresenta as principais telas do protótipo. As capturas foram feitas com um banco de dados de demonstração, com clientes, pacientes e profissionais fictícios, para não expor dados reais.")

p("A Figura 10 mostra a tela de acesso. O usuário informa suas credenciais e é direcionado para a tela inicial correspondente ao seu perfil.")
cap("Figura 10 – Tela de acesso")
fig("t_login"); fonte()

p("A tela inicial do gestor, apresentada na Figura 11, resume a situação do laboratório: serviços na fila, em produção, retrabalhos a realizar e pendências, além do fluxo dos serviços por etapa e das ordens prioritárias. Cada indicador leva à lista correspondente.")
cap("Figura 11 – Tela inicial do gestor")
fig("t_gestor_inicio"); fonte()

p("A fila de produção, apresentada na Figura 12, é a principal tela de trabalho do laboratório. Ela permite pesquisar por identificador, paciente, cliente ou doutor, filtrar por situação e por responsável e ordenar as colunas. As ordens urgentes aparecem primeiro. O gestor pode selecionar várias ordens pendentes e atribuí-las de uma vez a um operador.")
cap("Figura 12 – Fila de produção")
fig("t_gestor_fila"); fonte()

p("Para o cliente, a tela inicial apresentada na Figura 13 destaca os serviços em andamento, as correções que dependem de sua resposta e um calendário com as entregas previstas.")
cap("Figura 13 – Tela inicial do cliente")
fig("t_cliente_inicio"); fonte()

p("A solicitação de serviço, apresentada na Figura 14, foi organizada em um único formulário. O cliente informa os dados do paciente, escolhe o serviço, seleciona os elementos no odontograma, informa os componentes de implante quando o serviço exigir e anexa os arquivos do escaneamento. A previsão de entrega é exibida antes do envio.")
cap("Figura 14 – Solicitação de serviço com odontograma")
fig("t_cliente_novo"); fonte()

p("A Figura 15 mostra os detalhes de uma ordem de serviço aguardando a revisão do gestor. A tela reúne os dados do pedido, os arquivos do cliente e da equipe e as ações disponíveis no estado atual, como aprovar e liberar a entrega ou solicitar retrabalho ao operador.")
cap("Figura 15 – Detalhes da ordem de serviço na revisão do gestor")
fig("t_gestor_detalhe"); fonte()

p("A aba de histórico, apresentada na Figura 16, lista todas as transições da ordem de serviço, com o responsável, a data e o motivo. No exemplo, o gestor devolveu a entrega ao operador para ajustar o ponto de contato, e a solicitação também aparece na área de comentários.")
cap("Figura 16 – Histórico de uma ordem de serviço em retrabalho")
fig("t_gestor_hist"); fonte()

p("Quando o operador precisa de uma informação, a ordem de serviço fica aguardando o cliente. A Figura 17 mostra a visão do cliente nessa situação: o motivo da solicitação aparece em destaque, e a ordem só volta à fila quando o cliente usa a opção Atender solicitação.")
cap("Figura 17 – Ordem de serviço aguardando informação do cliente")
fig("t_cliente_resp"); fonte()

p("As notificações, apresentadas na Figura 18, avisam os usuários sobre os eventos que exigem sua ação, como uma produção finalizada aguardando revisão. Cada usuário pode configurar quais eventos deseja receber.")
cap("Figura 18 – Painel de notificações")
fig("t_gestor_notif"); fonte()

p("O relatório financeiro, apresentado na Figura 19, lista as ordens de serviço finalizadas no mês, com os valores registrados no momento da solicitação. O relatório pode ser filtrado por cliente, impresso ou exportado em formato CSV.")
cap("Figura 19 – Relatório financeiro mensal")
fig("t_gestor_fin"); fonte()

p("Por fim, a Figura 20 apresenta o painel do cliente em um celular. Nessa largura, o menu lateral é recolhido e as linhas da tabela são exibidas como cartões.")
cap("Figura 20 – Painel do cliente em um celular")
fig("t_cliente_mobile"); fonte()

REFS = []
