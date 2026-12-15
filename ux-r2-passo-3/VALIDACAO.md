# Cadify R2 — passo 3: filtros, acervo e atendimento de solicitações

Data: 08/11/2026. Escopo autorizado: passo 3 e botão para atender uma pendência fornecendo somente uma informação. Passos 4 a 9 permanecem pendentes de revisão.

## Entrega

- Filtros combináveis por OS, OS Cliente, paciente, dentista autorizado, situação, urgência, retrabalho e pendência de resposta do cliente.
- Três períodos independentes: solicitação, conclusão e entrega prevista. Datas finais incluem o dia inteiro no fuso America/Sao_Paulo; intervalos invertidos são recusados. A entrega considera prazo ajustado antes do original.
- Ordenação determinística por OS crescente/decrescente, entrega prevista, solicitação ou conclusão. Prazo/conclusão ausentes ficam ao final nas respectivas ordenações.
- Filtros aplicados aparecem como marcadores removíveis; limpar filtros restaura o conjunto. Acompanhamento e histórico têm filtros e paginação independentes.
- Consulta no servidor, com 20 resultados por página. O painel do dentista deixa de carregar a coleção inteira. O contrato antigo da listagem continua disponível para seus outros consumidores.
- OS Cliente opcional na criação/edição, lista e detalhes. Não possui unicidade global; pedidos antigos permanecem sem referência.
- Finalizados permanecem no acompanhamento por menos de sete dias completos desde a conclusão. Ao completar sete dias, saem da lista diária; continuam no histórico e não são apagados nem recebem outro status. Cancelados ficam no histórico.
- **Atender solicitação** abre a pendência atual do laboratório e um campo de informação. Não exige modificar dados ou anexos. Ao enviar uma resposta válida, registra o texto, retorna a PENDENTE e recalcula o prazo pelo expediente atual. Preserva operador, serviços, arquivos, observações, valor e urgência. A edição clínica permanece disponível separadamente.
- A resposta usa controle de versão e transação; respostas vazias, duplicadas, desatualizadas, em estado indevido ou sem autorização são recusadas.
- A edição aguarda o carregamento inicial dos dados antes de exibir o formulário, evitando que uma resposta atrasada sobrescreva um campo que o usuário acabou de preencher.

## Testes automatizados

**47 testes de pedidos aprovados**, incluindo os 35 anteriores e os cenários acrescentados nesta entrega:

- Sete dias exatos e limites imediatamente antes/depois; preservação no acervo.
- Combinação de filtros, parâmetros inválidos, filtros booleanos ausentes e negativos, datas inclusivas no fuso e precedência do prazo ajustado.
- Paginação de 45 registros em 20/20/5 sem repetição, desempate estável e contrato antigo preservado.
- Isolamento das consultas e dos metadados entre dentistas; operador restrito aos atribuídos e gestor com sua abrangência autorizada.
- OS Cliente opcional e referências iguais em pedidos distintos.
- Resposta por informação, preservação dos dados, resposta obrigatória, limite de texto, permissão, estado, concorrência e prevenção de duplicação.
- Motivo atual do laboratório preservado mesmo após um evento que não muda o status, como alteração da urgência.

Comando da suíte: `venv/Scripts/python.exe src/manage.py test pedidos --noinput --settings=r2_test_settings --pythonpath=frontend/.tmp`. As configurações temporárias usam um hasher rápido apenas nos testes, sem alterar as configurações da aplicação. Login e fluxo de interface foram testados com a configuração normal de autenticação.

Também aprovados: `npm --prefix frontend run lint`, `npm --prefix frontend run build`, `manage.py check`, `manage.py makemigrations --check --dry-run` e `git diff --check`.

## Validação no navegador com API real

Foi usado banco SQLite isolado, contas fictícias e a aplicação real: frontend em 5189 e API Django em 8001, sem simular respostas. O suporte temporário está em `frontend/.tmp/`, ignorado pelo Git.

O dentista de validação possui 52 pedidos; outro cliente possui um pedido separado. O acompanhamento contém 49 casos: ativos e um finalizado recente. Os finalizados com sete e dez dias e um cancelado ficam somente no histórico.

1. Login, lista inicial e destaque de respostas; busca por referência encontra o pedido próprio.
2. Pesquisa pela referência exclusiva de outro cliente não retorna resultados; opções de dentista também respeitam o acesso.
3. Intervalo de datas inválido mostra erro; limpar restaura os resultados.
4. Ação de atender abre o motivo correto; envio fica desativado sem texto.
5. Envio de informação na OS fictícia 52 retorna à fila e registra a resposta. Conferência no banco: PENDENTE, mesmo valor de 175, um STL, referência e observações preservados.
6. Edição de OS Cliente na mesma OS salva a referência e mantém os demais dados. Essa conferência revelou e permitiu corrigir a corrida do carregamento inicial do formulário.
7. Finalizado recente aparece no acompanhamento; finalizado de dez dias é encontrado na pesquisa histórica.
8. Paginação real de 49 resultados em 20/20/9 e ordenação crescente começando pela OS 1.
9. Painel e filtros conferidos em 1920×1080, 1366×768 e 390×844. Sem excesso horizontal; medidas em [responsividade.json](responsividade.json). Formulário de atendimento também conferido em notebook e celular.

Não foi realizado teste de carga de grande volume nem ensaio de concorrência com processos simultâneos. Os testes automatizados cobrem versões desatualizadas e repetição de solicitações.

## Migração e preservação do banco local

A migração `0017` acrescenta `os_cliente` vazio e índices de consulta. Antes da aplicação, foi feito backup consistente de SQLite em `frontend/.tmp/db-antes-r2-passo-3.sqlite3`.

A migração foi aplicada ao banco local. Os **28 pedidos existentes** foram comparados com o backup: todos os campos anteriores permaneceram idênticos; a nova referência iniciou vazia em todos. `PRAGMA integrity_check` retornou `ok`. Os pedidos fictícios usados no navegador permanecem exclusivamente no banco isolado de validação.

## Evidências visuais

- [Filtros no monitor](capturas/filtros-1920.jpg).
- [Filtros no notebook](capturas/filtros-1366.jpg).
- [Filtros no celular](capturas/filtros-390.jpg).
- [Painel no monitor](capturas/painel-1920.jpg).
- [Painel no notebook](capturas/painel-1366.jpg).
- [Painel no celular](capturas/painel-390.jpg).
- [Atender solicitação no notebook](capturas/atender-solicitacao-1366.jpg).
- [Atender solicitação no celular](capturas/atender-solicitacao-390.jpg).
- [Solicitação atendida no teste real](capturas/solicitacao-atendida.jpg).

O próximo incremento previsto é o passo 4: modelo de itens e reformulação do formulário, incluindo abrangência, idade, resumo de serviços e componentes. A cobrança de urgência, complementares, cancelamento, detalhes simplificados e notificações continuam nos respectivos passos posteriores.
