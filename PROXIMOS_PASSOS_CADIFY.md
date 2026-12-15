# Cadify — próximos passos recomendados

Plano de continuidade em 06/12/2026. Os passos abaixo distinguem tarefas já identificadas de decisões que dependem de validação com usuários. Não pressupõem implantação autorizada nem uso de dados clínicos reais.

## P0 — Fechar a versão local atual

1. **Conferência visual e funcional R4:** percorrer Cliente, Gestor e Operador em 1920×1080, 1366×768 e 390×844. Verificar tabela, rolagem, foco/teclado, toque, odontograma por abrangência, implantes, notificações, upload/download, retrabalho e cancelamento. Registrar capturas novas da versão atual. Critério: nenhuma ação essencial inacessível ou elemento cortado; problemas reproduzidos e corrigidos.
2. **Regressão integrada:** criar OS fictícia, atribuir, iniciar, anexar, finalizar, aprovar, liberar e solicitar retrabalho; testar solicitação de informação ao cliente, resposta explícita e cancelamento. Conferir status, datas, preço, permissões e auditoria após cada transição. Critério: testes automatizados e ensaio de navegador concordam.
3. **Reconciliar documentação:** atualizar `DOCUMENTACAO_TG.md`, README e material de apresentação com regra R4: formulário único, aprovação pelo gestor, urgência somente como prioridade, idade obrigatória e resposta explícita ao retrabalho. Critério: nenhuma instrução vigente contradiz código e testes.
4. **Higiene do checkout:** revisar os muitos arquivos modificados/não rastreados, separar código, relatórios, capturas e artefatos de apresentação; preparar commits pequenos após revisão humana dos diffs. Critério: histórico rastreável, sem apagar trabalho anterior ou incluir bancos, mídias clínicas e segredos por engano.

## P1 — Completar o escopo acadêmico e medir valor

5. **Cronograma:** preencher evidências para cada entrega e distinguir presença atual de cumprimento na data. Busca, fluxo, retrabalhos e relatório financeiro têm evidência técnica; PostgreSQL, painel de pagamento completo e análise gerencial por tipo de serviço precisam de definição ou conclusão. Critério: matriz planejado × realizado × evidência × pendência, sem inferir datas.
6. **Relatórios gerenciais:** decidir quais métricas interessam ao gestor: tipos de serviço, volume, tempo em cada estado, prazo e retrabalho. Implementar após validar as definições com o orientador/usuário. Critério: números reproduzíveis a partir de pedidos autorizados, com filtros e período claros.
7. **Financeiro:** decidir se o TG exige apenas relatório de serviços ou também contas a receber, baixa de pagamento e apontamentos. O estado atual só faz conferência e CSV. Critério: requisito aprovado, modelo de dados e fluxo de autorização antes da implementação.
8. **Avaliação com usuários:** conduzir tarefas observadas com pelo menos representantes dos três papéis, usando dados fictícios; registrar dificuldade, tempo, erros e sugestões. Critério: feedback datado, correções priorizadas e distinção entre opinião e resultado medido.

## P2 — Preparação para uso real

9. **Dados e arquivos:** migrar para PostgreSQL gerenciado e armazenamento privado de objetos; validar migração, recuperação e backup. Acesso a arquivo deve continuar autenticado com servidor externo. Critério: restauração testada e nenhum arquivo acessível por URL pública direta.
10. **Segurança e privacidade:** HTTPS, política de senha, recuperação de conta, proteção de uploads por conteúdo/antivírus, limites, logs, monitoramento, retenção e avaliação LGPD com base legal e minimização. Critério: revisão de segurança e plano de incidentes antes de dados reais.
11. **Implantação e operação:** ambientes separados, variáveis seguras, CI para testes/build/migrações, observabilidade e ensaio de carga com volume representativo. Critério: deploy reproduzível, alertas e recuperação documentados.
12. **Piloto controlado:** somente depois dos passos de segurança, operar com cliente parceiro e termo/escopo apropriado. Medir taxa de conclusão, tempo de resposta, retrabalho e problemas de uso. Critério: resultados reais documentados e decisão explícita sobre expansão.

## Decisões que precisam ser respondidas pelo responsável

- O público-alvo inicial é um laboratório com seus clientes, uma equipe CAD independente ou múltiplos laboratórios? O modelo atual não oferece compartilhamento amplo entre contas.
- O “painel de pagamentos” do cronograma significa conferência, cobrança, recebimento ou integração financeira?
- Quais métricas gerenciais são exigidas para o TG e qual período de comparação?
- Há cliente real disposto a testar? Hoje não existe piloto documentado.
- Quais campos clínicos e arquivos precisam de retenção, por quanto tempo e com que acesso?

Essas respostas devem orientar o escopo seguinte; não é necessário travar a revisão visual e documental enquanto elas não chegam.
