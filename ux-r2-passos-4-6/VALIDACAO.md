# Passos 4 a 6 — solicitação, urgência e complementares

Implementação local em 08/11/2026. Inclui a correção de responsabilidade da aprovação solicitada pelo usuário nesta rodada.

## Passo 4

- ItemPedido guarda serviço, abrangência, alvos, quantidade e valor unitário preservado. A API aceita itens por elemento, arcada ou boca toda. Elementos geram o odontograma; boca toda não exige dentes artificiais e arcada exige Superior/Inferior. O resumo financeiro mantém compatibilidade com os consumidores anteriores.
- Migração dos snapshots existentes para itens sem reprecificar nem preencher dados clínicos desconhecidos. Pedidos sem snapshot permanecem sem itens inventados.
- Formulário em uma tela, idade opcional não negativa, cor retirada da entrada e valor antigo preservado na edição. Odontograma mantido para elementos. Boca toda possui ação própria e não mostra números de dentes; arcada possui ações Superior/Inferior.
- Resumo identifica serviço e abrangência; previsão usa apresentação discreta. Validações e preservação de anexos continuam ativas.
- Componentes mantidos, com ação para aplicar uma marca/modelo a todos os implantes e possibilidade de editar exceções. Essa alternativa pode ser avaliada pelo usuário antes de uma eventual remoção da funcionalidade.

## Passo 5

- Orçamento calculado pela API, comparando valores e prazos normal/urgente conforme expediente e exceções. Escolha e confirmação na mesma tela antes de salvar; sucesso exibe código, prazo e valor gravados.
- Valor base e fator de urgência separados. Criação, edição e alternância calculam base × 2, sem multiplicação acumulada. Mudança do valor entre orçamento e confirmação é recusada.
- Prioridade operacional por urgência preservada, sem interromper trabalho iniciado. Financeiro continua usando o total efetivo do pedido.
- Não há cobrança retroativa. Pedidos antigos sem base registrada exigem conferência antes da alternância de urgência. Preços de itens já registrados são preservados nas edições.

## Passo 6

- Complementar pode partir dos detalhes ou da pesquisa no novo formulário, por OS, OS Cliente, paciente ou dentista autorizado.
- Origem direta e raiz da família separadas. Códigos públicos raiz-1, raiz-2 etc.; IDs internos e rotas existentes continuam estáveis.
- Pesquisa encontra código complementar e ordena famílias/sequências numericamente. Listas mostram o código público; detalhes oferecem navegação entre os membros da família.
- Nova complementar tem ciclo, cobrança e prazo próprios; não copia anexos, operador ou urgência. Não altera a origem.
- Transação, bloqueio da raiz nos bancos com suporte e unicidade de raiz/sequência evitam números duplicados. Conflito de unicidade ou bloqueio de SQLite retorna 409 para nova tentativa.

## Aprovação e liberação

Operador finaliza → EM_APROVACAO → gestor aprova → FINALIZADO/liberado. Cliente não aprova. Após liberação, pode solicitar retrabalho ao operador; a nova entrega volta à aprovação do gestor.

API e botões seguem essa regra. A API omite o entregável ao dentista antes da liberação; o endpoint de download autenticado também exige liberação e autorização no pedido. O acesso direto a `/media/entregas/` foi bloqueado no servidor de desenvolvimento. **Em implantação com servidor externo de arquivos, esse diretório deve igualmente permanecer privado e os downloads passar pelo endpoint autenticado.** Não houve implantação nesta rodada.

## Validação

- **57 testes aprovados**, abrangendo os cenários anteriores atualizados para aprovação pelo gestor e novos testes de abrangência, idade, preços, alternância, edição preservando preço, orçamento obsoleto, busca de código, família e isolamento, liberação e bloqueio de download.
- Lint sem avisos e build aprovados; Django check, verificação de migrações e diff check aprovados.
- Navegador com aplicação e API reais em banco isolado: edição do caso fictício 52, inclusão de boca toda com elemento, idade, orçamento 375/750, confirmação, retirada da urgência e gravação. Busca do pedido de origem confirmada pela referência da clínica.
- Notebook e celular conferidos. Confirmação no celular com largura 390: documento 382/clientWidth 382, sem excesso horizontal. A conferência visual antecede os últimos ajustes de formatação monetária e código na confirmação de sucesso; esses ajustes passaram por lint/build.
- Criação de complementares, família, permissões e aprovação foram exercitadas nos testes de API. Não foi realizado ensaio com processos simultâneos nem teste de carga; o tratamento de conflitos não foi demonstrado no navegador. A interação por grupos de componentes permanece sujeita à avaliação visual do usuário.

## Banco local

Backup consistente em `frontend/.tmp/db-antes-r2-passos-4-6.sqlite3`; migrações 0018 e 0019 aplicadas. Comparação dos 28 pedidos existentes: todos os campos anteriores idênticos ao backup. Integridade SQLite `ok`; um item derivado do snapshot existente, sem inventar valores nos demais pedidos. Contas, catálogo e pedidos fictícios de validação ficam no banco isolado.

## Evidências

- [Confirmação no notebook](capturas/confirmacao.jpg).
- [Confirmação no celular](capturas/confirmacao-390.jpg).
- [Pesquisa de origem para complementar](capturas/complementar.jpg).

Passos 7 a 9 ainda não executados: detalhes simplificados/cancelamento, notificações e regressão integrada final.
