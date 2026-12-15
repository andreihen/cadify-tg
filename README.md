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
- relatório financeiro mensal de pedidos finalizados, com valores preservados no pedido.

O fluxo funcional e a rastreabilidade entre documentação e código estão em [DOCUMENTACAO_TG.md](DOCUMENTACAO_TG.md). O resultado da revisão técnica está em [VALIDACAO_PROTOTIPO.md](VALIDACAO_PROTOTIPO.md).

A revisão de interface e os testes de 08/11/2026 estão em [ux-revisao-2026-11-08/VALIDACAO.md](ux-revisao-2026-11-08/VALIDACAO.md). A migração `0016` acrescenta os valores de cobrança sem preencher preços históricos: pedidos anteriores ficam identificados como valores a conferir.

A evolução R3 está em [PLANO_EVOLUCAO_CADIFY_R3.md](PLANO_EVOLUCAO_CADIFY_R3.md) e [ux-r3/VALIDACAO.md](ux-r3/VALIDACAO.md): 82 testes aprovados, lint/build concluídos e banco local migrado com backup. A conferência visual R3 permanece pendente porque a permissão do navegador recusou abrir a prévia. Novas complementares foram desabilitadas; pedidos vinculados antigos foram preservados.

A revisão seguinte está em [ux-r4/VALIDACAO.md](ux-r4/VALIDACAO.md): 90 testes aprovados. Retrabalho ao cliente sai da produção e exige resposta explícita para voltar; urgência passa a definir somente prioridade; idade é obrigatória nos novos pedidos; datas de produção e classificação de implantes foram acrescentadas. O registro R4 substitui as regras conflitantes dos incrementos anteriores. Conferência visual da tela em execução ainda pendente.

## Tecnologias

- Python 3.12 e Django 6;
- Django REST Framework e Simple JWT;
- React 19, TypeScript e Vite;
- Axios;
- SQLite no protótipo.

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

O protótipo deve ser apresentado como ambiente acadêmico validado, não como produto pronto para armazenar dados clínicos reais. A preparação para produção ainda exige banco e armazenamento gerenciados, HTTPS, política de backup, observabilidade e avaliação formal de privacidade/LGPD.
