# Cadify — Gestão do fluxo digital de próteses dentárias

O Cadify é o protótipo desenvolvido para o Trabalho de Graduação em Análise e Desenvolvimento de Sistemas da FATEC. O sistema centraliza a abertura, distribuição, produção, revisão e conclusão de ordens de serviço de prótese dentária entre dentistas e um laboratório CAD.

## Escopo implementado

- autenticação por JWT;
- perfis de Dentista, Operador, Gestor e Administrador Geral;
- cadastro de pedidos com odontograma FDI, serviços e componentes de implante;
- arquivos do cliente/equipe separados, retirada auditada e entrega de múltiplos arquivos;
- atribuição individual e em lote a operadores ou gestores;
- produção, aprovação, retrabalho do operador e correção pelo cliente;
- cancelamento sem exclusão física do pedido;
- histórico auditável das principais ações;
- cálculo de prazo em horas úteis, com urgência e dias de exceção;
- gestão de usuários e catálogo de serviços.
- início por perfil com relógio e indicadores; calendário para cliente e operador;
- solicitação de serviço em formulário único, sem etapas;
- painel recente e histórico do cliente separados; fila de produção com filtros, cabeçalhos ordenáveis e carregamento progressivo;
- nome do doutor por pedido e odontograma visível para elementos, arcadas e boca toda;
- gestor pode produzir, remover início e comentar; aprovação permanece com a gestão;
- notificações com eventos por perfil, três opções por evento e leitura de todo o acervo autorizado;
- perfil pessoal separado das configurações administrativas;
- relatório financeiro mensal de pedidos finalizados, com valores preservados no pedido;
- download de todos os arquivos visíveis do caso num único ZIP;
- confirmação do cadastro do dentista (CRO) pelo gestor;
- controle de concorrência com versão obrigatória (`updated_at`) em toda alteração de ordem de serviço;
- política de complexidade de senha aplicada pela API.

## Segurança e integridade

- **Autenticação:** JWT (Simple JWT); token de acesso de 60 minutos e de renovação de 1 dia. Permissões verificadas no backend em todas as rotas.
- **Concorrência:** toda alteração de OS envia a versão lida (`updated_at`). Versão ausente, inválida ou desatualizada → HTTP 409, e a interface recarrega os dados. Ações críticas rodam em `transaction.atomic` com `select_for_update`. Ordem das verificações: permissão → estado → versão → regras da ação.
- **Senhas:** validadores do Django ativos (mínimo de 8 caracteres, senhas comuns, só números, semelhança com os dados do usuário). Senha recusada → HTTP 400 no campo `password`.
- **Auditoria:** ordens de serviço nunca são excluídas; cancelamento é um estado e todas as transições ficam no histórico.

## Documentação do projeto

| Documento | Conteúdo |
|---|---|
| [DOCUMENTACAO_TG.md](DOCUMENTACAO_TG.md) | Fluxo funcional, estados, regras e rastreabilidade entre documentação e código |
| [VALIDACAO_PROTOTIPO.md](VALIDACAO_PROTOTIPO.md) | Revisão técnica do protótipo e evolução de produto |
| [TRABALHO DE GRADUAÇÃO ESCRITO/](TRABALHO%20DE%20GRADUA%C3%87%C3%83O%20ESCRITO/) | Texto do TG (`.docx`), prévia em PDF, figuras, capturas de tela e scripts que geram as figuras |
| [documents/](documents/) | Modelagem de banco de dados (DER conceitual, modelo lógico e trabalho de Banco de Dados II) |
| [PLANO_UX_INCREMENTAL.md](PLANO_UX_INCREMENTAL.md), [PLANO_EVOLUCAO_CADIFY_R2.md](PLANO_EVOLUCAO_CADIFY_R2.md), [PLANO_EVOLUCAO_CADIFY_R3.md](PLANO_EVOLUCAO_CADIFY_R3.md) | Planos das rodadas de evolução |
| [PROXIMOS_PASSOS_CADIFY.md](PROXIMOS_PASSOS_CADIFY.md) | Próximos passos planejados |
| `ux-*/` | Registro de validação de cada rodada, com capturas feitas com dados fictícios |

### Histórico de rodadas

| Rodada | Registro | Resumo |
|---|---|---|
| Linha de base e checkups | [ux-checkup-0](ux-checkup-0/RELATORIO_LINHA_DE_BASE.md), [1](ux-checkup-1/VALIDACAO.md), [2](ux-checkup-2/COMPARACAO_E_VALIDACAO.md), [3](ux-checkup-3/VALIDACAO.md) | Diagnóstico inicial de interface e correções incrementais |
| R2 | [passo 1](ux-r2-passo-1/VALIDACAO.md), [2](ux-r2-passo-2/VALIDACAO.md), [3](ux-r2-passo-3/VALIDACAO.md), [4–6](ux-r2-passos-4-6/VALIDACAO.md), [7–9](ux-r2-passos-7-9/VALIDACAO.md), [notificações](ux-notificacoes-botao/VALIDACAO.md) | Início por perfil, calendário, notificações, perfil e financeiro |
| Revisão 08/11 | [ux-revisao-2026-11-08](ux-revisao-2026-11-08/VALIDACAO.md) | Revisão de interface e responsividade |
| R3 | [ux-r3](ux-r3/VALIDACAO.md) | Listas compactas, histórico, filtros, gestor produtor, arquivos separados e avisos por evento; 82 testes |
| R4 | [ux-r4](ux-r4/VALIDACAO.md) | Fila, resposta obrigatória do cliente, urgência só como prioridade; 90 testes |
| R5 | [ux-r5](ux-r5/VALIDACAO.md) | Versão obrigatória nas alterações, política de senhas, download em ZIP e confirmação de CRO; 110 testes |

O fluxo funcional e a rastreabilidade entre documentação e código estão em [DOCUMENTACAO_TG.md](DOCUMENTACAO_TG.md). O resultado da revisão técnica está em [VALIDACAO_PROTOTIPO.md](VALIDACAO_PROTOTIPO.md).

A revisão de interface e os testes de 08/11/2026 estão em [ux-revisao-2026-11-08/VALIDACAO.md](ux-revisao-2026-11-08/VALIDACAO.md). A migração `0016` acrescenta os valores de cobrança sem preencher preços históricos: pedidos anteriores ficam identificados como valores a conferir.

A evolução R3 está em [PLANO_EVOLUCAO_CADIFY_R3.md](PLANO_EVOLUCAO_CADIFY_R3.md) e [ux-r3/VALIDACAO.md](ux-r3/VALIDACAO.md): 82 testes aprovados, lint/build concluídos e banco local migrado com backup. A conferência visual R3 permanece pendente porque a permissão do navegador recusou abrir a prévia. Novas complementares foram desabilitadas; pedidos vinculados antigos foram preservados.

A revisão seguinte está em [ux-r4/VALIDACAO.md](ux-r4/VALIDACAO.md): 90 testes aprovados. Retrabalho ao cliente sai da produção e exige resposta explícita para voltar; urgência passa a definir somente prioridade; idade é obrigatória nos novos pedidos; datas de produção e classificação de implantes foram acrescentadas. O registro R4 substitui as regras conflitantes dos incrementos anteriores. Conferência visual da tela em execução ainda pendente.

A rodada R5 está em [ux-r5/VALIDACAO.md](ux-r5/VALIDACAO.md): 110 testes aprovados. A versão `updated_at` passou a ser obrigatória em toda alteração de ordem de serviço, e os validadores de senha do Django foram ativados e aplicados pela API. A rodada também integrou o histórico do `main` remoto e portou dele o download dos arquivos em ZIP e a confirmação de cadastro (CRO) pelo gestor.

## Tecnologias

- Python 3.12 e Django 6;
- Django REST Framework e Simple JWT;
- React 19, TypeScript e Vite;
- Axios;
- SQLite no protótipo, com migração planejada para PostgreSQL em produção.

Os templates Django em `src/pedidos/templates/` pertencem à versão anterior e não representam a interface SPA atual.

## Execução local

1. Crie e ative um ambiente virtual.
2. Instale as dependências:

   ```powershell
   pip install -r requirements.txt
   ```

3. Crie o arquivo `.env` na raiz:

   ```text
   SECRET_KEY=troque-por-uma-chave-segura
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1
   CORS_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
   ```

4. Prepare e execute o backend:

   ```powershell
   .\venv\Scripts\python.exe src\manage.py migrate
   .\venv\Scripts\python.exe src\manage.py runserver
   ```

5. Em outro terminal, execute o frontend:

   ```powershell
   cd frontend
   npm install
   npm run dev
   ```

Por padrão, o frontend usa `http://127.0.0.1:8000`. Para outro endereço, defina `VITE_API_URL` no ambiente do frontend.

## Validação

```powershell
.\venv\Scripts\python.exe src\manage.py check
.\venv\Scripts\python.exe src\manage.py makemigrations --check --dry-run
.\venv\Scripts\python.exe src\manage.py test pedidos
cd frontend
npm run lint
npm run build
```

Resultado em 15/12/2026: 110 testes aprovados, `check` sem problemas, lint sem avisos e build concluído.

Senhas cadastradas pela interface precisam atender à política de senhas. As contas criadas por `src/create_test_users.py` e `src/populate_data.py` são geradas diretamente no banco e servem apenas para testes locais.

O protótipo deve ser apresentado como ambiente acadêmico validado, não como produto pronto para armazenar dados clínicos reais. A preparação para produção ainda exige banco e armazenamento gerenciados, HTTPS, política de backup, observabilidade e avaliação formal de privacidade/LGPD.
