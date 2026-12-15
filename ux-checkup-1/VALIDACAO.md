# Checkup 1 — Estrutura responsiva da aplicação

Concluído em 02/11/2026. Escopo: estrutura compartilhada, navegação e largura dos contêineres. Os fluxos de negócio e endpoints não foram alterados.

## Mudanças

- Conteúdo centralizado com largura máxima de 1540 px em monitor amplo.
- Navegação lateral mantida a partir de 1024 px; abaixo disso, cabeçalho compacto e menu lateral acionado por botão. O menu fecha por botão, clique fora, Esc ou mudança de rota. Quando fechado, seus controles não ficam acessíveis por tabulação.
- Componentes reutilizáveis `PageHeader` e `ActionBar` aplicados às telas existentes.
- Grade inicial do pedido passa a uma coluna em telas menores; o odontograma conserva rolagem **interna** e deixa de alargar o documento.
- Grades clínicas e formulários de perfil/usuário passam a respeitar a largura disponível. O calendário de Configurações mantém sete colunas dentro do cartão.

## Verificação

| Critério | Resultado |
| --- | --- |
| Monitor amplo sem controles afastados artificialmente | **Atendido.** Conteúdo limitado a 1540 px; indicadores e filtros ficam próximos. O estado vazio do mês atual continua para os checkups de painel. |
| Notebook com margem interna | **Atendido.** Em 1366 px, o conteúdo fica dentro da área principal com aproximadamente 41 px de margem em cada lado. |
| Menu móvel não ocupa a primeira tela | **Atendido.** Cabeçalho de cerca de 56–60 px; navegação fica recolhida até ser aberta. |
| Sem rolagem horizontal no corpo | **Atendido nas rotas inspecionadas.** Dashboard, pedido novo, detalhe do pedido, Configurações, Usuários e Serviços em 390 px; rotas de gestão também conferidas em 320 px. A tabela e o odontograma ainda têm rolagem **interna**, documentada para os checkups seguintes. |
| Breakpoints consistentes | **Atendido.** Menu compacto até 1023 px; lateral visível a partir de 1024 px. Conferidos 767, 768, 800, 1023, 1024 e 1366 px. |
| Build e lint | **Passaram:** `npm run build` e `npm run lint`. `git diff --check` sem erros de whitespace. |

As medidas do documento em 390 px ficaram entre 382 e 390 px, conforme a presença de barra vertical. Antes, o formulário de novo pedido alcançava 535 px. No formulário atual, o bloco do odontograma mede cerca de 308 px e seu conteúdo de 720 px rola dentro dele.

## Capturas após a mudança

- Painel gestor: [monitor](capturas/gestor-monitor-painel.png), [notebook](capturas/gestor-notebook-painel.png), [celular](capturas/gestor-celular-painel.png).
- [Configurações no celular](capturas/gestor-celular-configuracoes.png).
- [Novo pedido no celular](capturas/dentista-celular-novo-pedido.png).

## Limites mantidos para a próxima etapa

O painel ainda exibe tabela horizontal no celular e o mês corrente vazio pode ocultar casos de meses anteriores. O odontograma ainda exige rolagem interna. Estes pontos dependem da hierarquia dos painéis por perfil e do novo fluxo de pedido, previstos nos checkups 2, 3 e 4. O Checkup 1 encerra apenas a base responsiva.
