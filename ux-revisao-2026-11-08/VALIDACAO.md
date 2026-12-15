# Cadify — revisão de interface e fluxos

Data: 08/11/2026. Implementação local baseada na solicitação desta conversa, preservando as alterações que já existiam no checkout.

## Funcionalidades

| Requisito | Resultado | Validação |
| --- | --- | --- |
| RF-001 — Início por perfil | Boas-vindas, relógio, indicadores de fluxo, prioridades e calendário de entregas. Os indicadores abrem a fila filtrada. | Navegador e medidas responsivas. |
| RF-002 — Solicitar serviço em uma tela | Paciente, odontograma, serviços, componentes, urgência, observações e anexos no mesmo formulário. Removidas as etapas e a revisão duplicada. | Duas criações reais na base isolada: OS 32 e 33, uma simples e outra com implante e urgência. |
| RF-003 — Painel de serviços | Abas por situação, busca, urgência, filtros secundários e paginação visual de 20 casos. Cartões no celular. | Navegador e medidas nos três tamanhos. |
| RF-004 — Perfil pessoal | Nome, e-mail, telefone, CRO e alteração de senha. Dados de conta separados das configurações do laboratório. Atualização do perfil em segundo plano preserva campos em edição. | Telefone salvo pelo navegador e conferido no banco isolado; senha e permissões cobertas pela suíte. |
| RF-005 — Administração agrupada | Menu expansível para configurações, usuários, serviços/valores e financeiro geral. Expediente e prazo urgente possuem formulário próprio. | Navegação e restrições por perfil. |
| RF-006 — Fila operacional | Ordenação por retrabalho, urgência e prazo; sem coluna de serviço/cor; detalhes laterais com informações clínicas e calendário; ações de abrir, iniciar ou continuar. | Gestor distribuiu dois casos; operador abriu e iniciou o trabalho; Escape fechou o painel e devolveu o foco ao caso. |
| RF-007 — Distribuição em lote | Seleção de pendentes, operador com carga atual e atribuição transacional de até 100 casos, com versões e histórico. | Navegador com dois casos e testes de sucesso, conflito, permissões, payload e operador inativo. |
| RF-008 — Financeiro | Relatório por mês de conclusão; gestor consulta todos os dentistas, dentista somente seus pedidos. Total e indicação de valores ausentes. Impressão e exportação CSV disponíveis. | Relatório exibiu as duas OS finalizadas: R$ 12,00 + R$ 15,00 = R$ 27,00. Isolamento e limites mensais testados na API. |
| RF-009 — Aprovação | Confirmação dentro da tela do caso, com possibilidade de voltar à revisão antes de concluir. | Na OS 33, confirmação aberta, cancelada e depois confirmada; estado final e histórico conferidos no navegador. |

## Regras de negócio

- RN-001: o relatório inclui pedidos `FINALIZADO` pela data de conclusão no fuso `America/Sao_Paulo`. A aprovação registra essa data. Cancelados e casos em andamento ficam fora do total.
- RN-002: preços são registrados no pedido, por elemento, arcada ou boca, conforme o catálogo. Alterar o catálogo não modifica pedidos existentes. Ao editar quantidades, preserva-se o preço unitário já registrado para o mesmo serviço; novos serviços usam o catálogo vigente.
- RN-003: preços históricos ausentes permanecem nulos e aparecem como **A conferir**. Não são estimados a partir do catálogo atual. O total conhecido é identificado como parcial quando houver valores ausentes.
- RN-004: lote só aceita pedidos pendentes, operador ativo e versões atuais. Qualquer erro impede todas as atribuições do lote; cada atribuição bem-sucedida gera histórico.
- RN-005: continuam válidos os estados e as permissões do fluxo anterior. Correção do cliente devolve o caso a `PENDENTE`, preserva o operador e registra novo prazo e histórico.

## Testes executados

```powershell
.\venv\Scripts\python.exe src\manage.py test pedidos --noinput
.\venv\Scripts\python.exe src\manage.py check
.\venv\Scripts\python.exe src\manage.py makemigrations --check --dry-run
cd frontend
npm run lint
npm run build
```

Resultado da suíte: **35 testes passaram**. Cobertura de criação, atribuição, início, entrega, aprovação, ambos os retrabalhos, cancelamento, permissões, concorrência, histórico, arquivos, perfil, calendário, cobrança por abrangência, preservação de preços, legado e relatório financeiro.

No navegador, foram exercitados criação simples, criação com implante/urgência, distribuição em lote, início de produção, entrega, devolução ao cliente, correção do cliente, aprovação com confirmação e gravação do perfil. A OS 32 teve a aprovação final conferida também pela API; a OS 33 foi aprovada pela nova confirmação da interface.

Os testes automatizados usam o banco de testes do Django. As interações do navegador utilizaram uma cópia isolada em `frontend/.tmp/ux-review.sqlite3`, backend na porta 8001 e frontend na porta 5188. Os novos usuários e casos não foram inseridos na base normal do projeto. A base normal recebeu apenas a migração aditiva `0016`, com backup anterior em `frontend/.tmp/db-antes-revisao-2026-11-08.sqlite3`.

## Responsividade e evidências

Foram verificadas larguras de documento e conteúdo em **1920×1080, 1366×768 e 390×844**, para solicitação, início do dentista, filas de gestor e operador, perfil e financeiro: **18 verificações sem excesso horizontal**. As medidas estão em [responsividade.json](responsividade.json).

As capturas de início, solicitação, perfil e financeiro foram refeitas após o término da animação de entrada. Evidências principais:

- [Início no notebook](capturas/dentista-inicio-1366.jpg).
- [Início no celular](capturas/dentista-inicio-390.jpg).
- [Solicitação no monitor](capturas/solicitacao-1920.jpg).
- [Confirmação de criação no celular](capturas/dentista-confirmacao-celular.jpg).
- [Detalhes laterais no celular](capturas/caso-lateral-celular.jpg).
- [Perfil no notebook](capturas/perfil-1366.jpg).
- [Financeiro no notebook](capturas/financeiro-1366.jpg).
- [Financeiro no celular](capturas/financeiro-390.jpg).
- [Caso aprovado](capturas/aprovacao-concluida.jpg).

## Limites da validação

O relatório na tela e os valores retornados pela API foram conferidos. O botão de exportação CSV foi acionado, mas o ambiente de automação não confirmou o arquivo baixado; o salvamento do CSV e a impressão ainda precisam de conferência manual. O financeiro desta entrega é um relatório para conferência, sem baixa de pagamento ou emissão fiscal.

A paginação da fila é visual; a API continua retornando a coleção completa, conforme o contrato existente. Esta entrega não constitui um teste de carga para milhares de pedidos.
