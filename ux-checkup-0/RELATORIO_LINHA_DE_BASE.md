# Checkup 0 — Linha de base de UX do Cadify

Registro em 02/11/2026. Ambiente local: frontend em `127.0.0.1:5173` e API em `127.0.0.1:8000`. Perfis de teste: dentista e operador. Nenhum pedido foi criado, iniciado ou modificado nesta avaliação.

## Capturas

| Perfil | Tamanho | Painel | Fluxo principal |
| --- | --- | --- | --- |
| Dentista | 1920 × 1080 | [Painel](capturas/dentista-monitor-painel.png) | [Novo pedido](capturas/dentista-monitor-novo-pedido.png) |
| Dentista | 1366 × 768 | [Painel](capturas/dentista-notebook-painel.png) | [Novo pedido](capturas/dentista-notebook-novo-pedido.png) |
| Dentista | 390 × 844 | [Painel](capturas/dentista-celular-painel.png) | [Novo pedido](capturas/dentista-celular-novo-pedido.png) |
| Operador | 1920 × 1080 | [Painel](capturas/operador-monitor-painel.png) | [Caso #28](capturas/operador-monitor-caso.png) |
| Operador | 1366 × 768 | [Painel](capturas/operador-notebook-painel.png) | [Caso #28](capturas/operador-notebook-caso.png) |
| Operador | 390 × 844 | [Painel](capturas/operador-celular-painel.png) | [Caso #28](capturas/operador-celular-caso.png) |

O painel foi capturado após limpar o filtro de mês, para mostrar a fila existente. O caso #28 é um caso de teste em **Retrabalho ao Operador**; a ação de iniciar produção foi observada, sem ser executada.

## Tarefas críticas

**Dentista / cliente:** criar um pedido com paciente, serviço, dente e arquivo clínico; identificar casos que pedem resposta; acompanhar status, prazo, entregáveis e histórico; responder a solicitações de novo escaneamento ou aprovar o resultado quando permitido.

**Operador / designer:** identificar o próximo caso atribuído e retrabalhos; abrir especificações e arquivos; iniciar produção; entregar o desenho CAD para aprovação; consultar o motivo de retrabalho e retomar o caso.

**Gestor:** atribuir casos, administrar usuários e serviços e acompanhar o fluxo geral. Este perfil fica fora da primeira sequência de redesenho, conforme o plano.

## Esforço dos fluxos principais

| Fluxo | Passos mínimos observados | Estimativa de interação | Limite desta medição |
| --- | --- | --- | --- |
| Criar pedido simples | Abrir **Novo pedido** → selecionar serviço → marcar ao menos um dente → informar nome do paciente → anexar arquivo → enviar | Cerca de **7–9 ações de ponteiro/toque**, incluindo abertura e escolha de serviço/arquivo, mais **1 campo de texto obrigatório**. Sexo já vem selecionado; implante exige campos adicionais. | Sequência inferida da tela e das validações em `NovoPedido.tsx`; não foi enviada uma OS para evitar alterar os dados de teste. |
| Iniciar caso atribuído | Limpar mês, se a fila estiver vazia → localizar e abrir caso → **Iniciar Produção** | Cerca de **3–4 ações** quando o caso já está na lista. Nenhum campo obrigatório nessa transição. | A conta de operador usada tinha um retrabalho atribuído, mas nenhum pendente. O botão de iniciar foi observado no caso #28; a transição não foi executada. |

As estimativas medem o caminho simples; busca, rolagem, escolha de múltiplos serviços/dentes, upload de mais arquivos e preenchimento de componentes de implante aumentam o esforço. O custo maior é localizar e interpretar as ações, mais do que o número bruto de cliques.

## Achados e gravidade

Critério: **bloqueante** impede ou inviabiliza a tarefa na tela; **alto** prejudica diretamente o fluxo principal; **médio** impõe esforço ou ambiguidade; **baixo** é ajuste de acabamento.

| ID | Gravidade | Evidência | Efeito no uso | Etapa indicada |
| --- | --- | --- | --- | --- |
| 01 | **Bloqueante** | No formulário móvel, a largura do documento chega a **535 px** em uma viewport de **390 px**. O odontograma se comprime em uma faixa estreita; o envio aparece perto de **1.853 px** de rolagem vertical. | Selecionar o dente e concluir o pedido no celular torna-se impraticável. | Checkup 1 corrige o transbordamento estrutural; Checkup 3 reorganiza o formulário e o odontograma. |
| 02 | **Alto** | No painel móvel, a tabela do dentista tem cerca de **1.135 px** de conteúdo em **306 px** de área visível; a do operador, cerca de **953 px** em **306 px**. Só OS e paciente aparecem de imediato. | Status, prazo e ações ficam escondidos em rolagem horizontal; a fila não comunica o próximo passo. | Checkups 2 e 4: listas móveis em cartões por perfil. |
| 03 | **Alto** | No celular, a primeira linha surge por volta de **768 px** no dentista e **704 px** no operador. Navegação, resumo e filtros ocupam quase toda a primeira tela. | Usuário chega à fila somente após rolar, mesmo sendo a tarefa principal do operador. | Checkup 1 compacta navegação; Checkups 2 e 4 priorizam o conteúdo. |
| 04 | **Alto** | O filtro inicia no mês corrente e mostra vazio, enquanto os indicadores resumem casos existentes em outros meses. Limpar o mês revela os casos. | O estado vazio sugere ausência de trabalho e conflita com o resumo. | Checkups 2 e 4: revisar padrão do filtro e contextualizar os indicadores. |
| 05 | **Médio** | Em **1366 × 768**, a tabela do dentista tem aproximadamente **1.167 px** de conteúdo dentro de **1.004 px**. A coluna de serviço estreita quebra palavras e produz linhas muito altas. | Comparar pedidos fica lento; informações e botão de ação podem sair da área visível. | Checkups 2 e 4: reduzir colunas e definir densidade por perfil. |
| 06 | **Médio** | Em **1920 × 1080**, indicadores ficam isolados à esquerda, filtros à direita e a tabela se espalha pela largura. | Controles relacionados exigem varredura visual longa. | Checkup 1: largura máxima e agrupamento da estrutura. |
| 07 | **Médio** | O novo pedido coloca seleção de serviço/odontograma antes de dados do paciente; nome e anexos ficam abaixo. Em notebook, envio aparece abaixo do primeiro viewport, perto de **1.044 px**. | O usuário precisa memorizar as escolhas e percorrer uma página longa sem indicação de etapas. | Checkup 3: criação em três etapas com revisão. |
| 08 | **Médio** | No caso de retrabalho, **Iniciar Produção**, **Finalizar e Entregar Desenho CAD** e **Pedir Novo Escaneamento** aparecem juntas, com destaque visual semelhante. | A próxima ação não fica clara, sobretudo na tela móvel. A coexistência é da apresentação; não foi constatada falha de transição. | Checkup 5: ação principal por estado e ações secundárias claras. |
| 09 | **Médio** | O detalhe móvel do operador tem cerca de **2.524 px** de altura; o título longo ocupa várias linhas, e especificações, arquivos e motivo do retrabalho ficam espalhados. | É preciso percorrer quase toda a página para recompor o contexto de produção. | Checkup 5: resumo clínico e arquivos antes do histórico extenso. |
| 10 | **Baixo** | O painel de ações do caso ainda usa verde e ciano muito saturados e sombras fortes. | Destaca três ações simultaneamente e destoa da identidade escura e sóbria proposta. | Checkup 5: hierarquia de cor e ação. |

## Validação deste checkup

- **Seis conjuntos de capturas:** concluídos, com painel e fluxo principal para cada combinação de perfil e tamanho (12 imagens).
- **Tarefas críticas:** registradas para dentista e operador; contexto do gestor delimitado.
- **Cliques e campos:** estimados para criação e início, com limitações explícitas por não executar ações que mudam o estado.
- **Código de interface alterado:** nenhum. Este arquivo e as capturas são apenas documentação da linha de base.

## Próxima etapa recomendada

Executar **Checkup 1 — Estrutura responsiva da aplicação**, limitado à largura máxima do conteúdo, breakpoints, navegação compacta e estrutura compartilhada de cabeçalho/ações. A validação deve repetir os mesmos três tamanhos e confirmar ausência de rolagem horizontal no corpo. O odontograma e as listas por perfil permanecem como problemas documentados para os checkups 2, 3 e 4; corrigir apenas o contêiner global não garante que esses fluxos fiquem utilizáveis.
