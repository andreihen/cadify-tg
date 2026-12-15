# Entrega final — passos 7, 8 e 9

Data: 08/11/2026. Os nove incrementos do plano R2 foram implementados localmente. Esta entrega não inclui publicação em produção.

## Detalhes e cancelamento

O cliente passa a ver valor, idade informada, solicitação, previsão e liberação em resumo compacto. Cor e operador ficam fora da apresentação do cliente. O calendário completo e a auditoria continuam disponíveis internamente. O endpoint de histórico recusa acesso do perfil dentista, enquanto a instrução atual do laboratório continua no pedido e no formulário Atender solicitação.

Cancelamento agora é uma solicitação com motivo, estado e decisão auditada. O pedido não muda para CANCELADO ao solicitar. Somente o gestor aceita ou recusa, com justificativa. Pedido duplicado, decisão repetida e versão desatualizada são recusados. A aceitação preserva o valor registrado, sem multa, cobrança ou estorno automático. Uma recusa mantém o estado produtivo. O gestor precisa resolver a solicitação antes de liberar a entrega. Essa regra vale também para pedidos pendentes; não foi presumida uma política financeira de trabalho parcial.

O formulário substitui a confirmação nativa do navegador e apresenta a decisão ao cliente, inclusive após o cancelamento. Pedidos concluídos/cancelados não recebem novas solicitações. A produção pode continuar enquanto a solicitação aguarda avaliação; ela não equivale a uma suspensão automática.

## Notificações

- Avisos persistentes no Início e no Painel, com OS, mensagem, data, leitura e acesso ao caso.
- Eventos: informação/ajuste ao cliente, início de produção, entrega aguardando gestor, liberação e cancelamento.
- Preferências em Meu perfil por evento e opção somente urgentes; permanecem no banco após novo login. Alterações valem para eventos futuros e não removem avisos antigos.
- Destinatários limitados ao cliente/operador do pedido e gestores nos eventos de aprovação/cancelamento. A consulta exige usuário destinatário e acesso atual ao pedido.
- Unicidade por usuário/evento evita duplicação. A gravação acompanha a transação do evento: rollback também remove o aviso. Consultar/atualizar a fila não gera avisos novos.
- Leitura idempotente. A navegação entre Início/Painel compartilha o componente; outras sessões atualizam em até 30 segundos enquanto visíveis, e ao voltar à aplicação.
- Consulta paginada de 50 avisos com acesso aos anteriores; contagem de não lidos considera o acervo autorizado.
- Não há envio por e-mail, WhatsApp ou push, nem geração retroativa de avisos para eventos anteriores à migração.

## Validação integrada

**66 testes aprovados** na suíte `pedidos`, com as configurações isoladas de teste já documentadas nos incrementos anteriores. A suíte abrange acesso por perfil, fluxo operador → gestor → cliente, retrabalho, anexos, preços, abrangências, histórico, sete dias, filtros, financeiro, complementares, notificações e cancelamento.

Novos cenários desta rodada: aceitação/recusa e nova solicitação, justificativa obrigatória, versão desatualizada, isolamento entre clientes, decisão duplicada, auditoria restrita sem perder instruções, leitura persistente/idempotente, preferência de urgência e evento desativado, rollback, deduplicação e aprovação bloqueada por cancelamento pendente. Também foi executado teste transacional com duas criações simultâneas de complementares em threads distintas: ambas foram gravadas, com sequências 1 e 2; conflitos temporários são tratados com 409 e nova tentativa.

Lint sem avisos, build, Django check, verificação de migrações e diff check aprovados.

### Navegador com aplicação e API reais

Ambiente isolado nas portas 5189/8001, contas fictícias. Nenhum pedido real foi usado para as ações abaixo.

1. Aviso de ajuste apareceu no Início, foi marcado como lido e permaneceu lido no Painel.
2. Cliente solicitou cancelamento da OS fictícia 47 com motivo. A tela mostrou espera pelo gestor, mantendo o estado anterior.
3. Preferência somente urgentes salva no perfil; conferida após sair e entrar novamente.
4. Gestor entrou, registrou justificativa e aceitou o cancelamento. OS passou a CANCELADO e os dois eventos apareceram na auditoria interna.
5. Cliente voltou ao pedido cancelado: sem auditoria, cor ou operador; resumo de datas e decisão de cancelamento disponíveis.
6. Detalhes em 1920×1080, 1366×768 e 390×844: documento sem excesso horizontal e auditoria ausente. [Medições](responsividade.json). Avisos também conferidos no celular, com documento/clientWidth de 382 px em viewport de 390 px.
7. Relatório financeiro do mês exportado pelo botão real. CSV conferido: duas OS fictícias de 175,00 e total de 350,00, coerente com a tela. Arquivo em [financeiro-validacao.csv](financeiro-validacao.csv). Códigos complementares também são usados na coluna OS do exportador.

O botão de impressão e os estilos dedicados ao relatório foram revisados no código; **não foi realizada impressão física nem conferência do diálogo/PDF de impressão**. Não foi executado teste de carga de grande volume ou teste com servidor de produção. A última inclusão dos controles de paginação dos avisos passou por lint/build e suíte; não foi exercitada visualmente com mais de 50 avisos.

## Migração local e preservação

Migração 0020 aplicada após backup consistente em `frontend/.tmp/db-antes-r2-passos-7-9.sqlite3`. Os 28 pedidos existentes foram comparados integralmente com o backup: nenhum campo alterado. SQLite integrity_check: `ok`. A migração apenas cria as estruturas de cancelamento, preferências e notificações.

Os servidores temporários e a aba de validação foram encerrados. Dados sintéticos ficam apenas no banco de QA. A restrição de acesso direto aos entregáveis no servidor externo de arquivos, caso exista em produção, continua sendo requisito de implantação conforme o registro dos passos 4 a 6.

## Evidências

- [Notificações no Painel](capturas/notificacoes-painel.jpg).
- [Notificações no Início](capturas/notificacoes-inicio.jpg).
- [Notificações no celular](capturas/notificacoes-390.jpg).
- [Preferências salvas](capturas/preferencias.jpg).
- [Solicitação de cancelamento](capturas/cancelamento-solicitado.jpg).
- [Decisão do gestor](capturas/gestor-cancelado.jpg).
- [Datas e decisão no celular](capturas/datas-cancelamento-390.jpg).
- [Relatório financeiro](capturas/financeiro.jpg).

Não restam incrementos de implementação do plano R2. A avaliação visual do usuário e ajustes que surgirem no uso continuam possíveis; os limites de validação e implantação acima permanecem explícitos.
