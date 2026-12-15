# Relatório de validação do protótipo Cadify

Data da revisão: 26 de setembro de 2026.

## 1. Escopo da avaliação

Foram confrontados os documentos existentes, modelos, serializers, endpoints, rotas, telas React, autenticação, cálculo de prazo, anexos e testes. A revisão preservou as alterações locais anteriores e concentrou-se nos fluxos indispensáveis à demonstração do TG.

## 2. Problemas encontrados e tratamento

| Severidade | Problema encontrado | Impacto | Tratamento aplicado |
|---|---|---|---|
| Crítica | Endpoints de status não validavam papel nem estado de origem | Um dentista poderia chamar ações de produção diretamente pela API | Matriz de autorização e transição aplicada no backend |
| Crítica | Primeira configuração armazenava horários como texto em memória | O primeiro pedido podia falhar com erro 500 | Defaults convertidos para `datetime.time` e singleton recarregado |
| Alta | Operador recebia opção de “assumir”, mas só enxerga casos atribuídos | Fluxo impossível/incoerente | Fluxo oficial definido como atribuição pelo gestor; texto da interface corrigido |
| Alta | DELETE de pedido existia por herança do `ModelViewSet` | Perda da OS e do histórico | Exclusão bloqueada; cancelamento é o encerramento permitido |
| Alta | DELETE de usuário era físico | Risco de perda ou efeito cascata sobre pedidos | Alterado para inativação e arquivamento lógico |
| Alta | Upload aceitava qualquer extensão e tamanho | Risco de abuso e inconsistência | Lista de extensões e limite padrão de 25 MB |
| Alta | Prazo era calculado sobre UTC com horas comerciais locais | Possível prazo incorreto | Fuso `America/Sao_Paulo` e conversão local explícita |
| Média | Comparação de concorrência descartava microssegundos | Alterações no mesmo segundo podiam passar | Comparação integral de `updated_at` |
| Média | Odontograma era confiado ao frontend | JSON ou dentes inválidos podiam ser persistidos | Validação estrutural e numeração FDI no serializer |
| Média | CRO podia ser apagado em atualização parcial | Perfil de dentista inválido | Validação considera também o papel da instância existente |
| Média | Perfil era descoberto buscando uma lista de usuários | Acoplamento e risco de escolha incorreta | Endpoint `/api/usuarios/me/` |
| Média | URL da API era fixa | Frontend não funcionava fora da máquina local padrão | `VITE_API_URL` configurável |
| Média | `ALLOWED_HOSTS`, CORS, idioma e fuso não correspondiam ao contexto | Configuração insegura ou inconsistente | Variáveis por ambiente, `pt-br` e São Paulo |
| Documental | Estados antigos (`EM_PRODUCAO`, `CONCLUIDO`, `APROVADO`) | Texto não correspondia ao banco | Documentação atualizada para os sete estados reais |
| Documental | Texto afirmava auto-cadastro, lixeira completa, Bootstrap e Django 5 | Funcionalidades/tecnologias inexistentes ou antigas | Escopo e tecnologias corrigidos |

## 3. Testes automatizados

A suíte passou de um teste de modelo para 14 testes cobrindo:

- criação básica do modelo;
- prazo que atravessa fim de semana;
- fluxo principal completo e auditado;
- visibilidade do operador atribuído;
- bloqueio do operador não atribuído;
- bloqueio de ação de produção por dentista;
- bloqueio de criação de OS por operador;
- rejeição de aprovação em estado incorreto;
- validação da numeração do odontograma;
- rejeição de extensão não permitida;
- conflito por versão antiga;
- bloqueio da exclusão de pedidos;
- endpoint do perfil autenticado;
- inativação lógica de usuário e obrigatoriedade do CRO.

Comandos de evidência:

```powershell
.\venv\Scripts\python.exe src\manage.py check
.\venv\Scripts\python.exe src\manage.py makemigrations --check --dry-run
.\venv\Scripts\python.exe src\manage.py test pedidos
cd frontend
npm run lint
npm run build
```

## 4. Avaliação por dimensão

Também foi realizado um ensaio no navegador com backend e frontend locais. Foram confirmados:

- login bem-sucedido como Gestor, Dentista e Operador;
- menus diferentes conforme o perfil;
- redirecionamento do Dentista ao tentar abrir diretamente a gestão de usuários;
- carregamento do dashboard, usuários e formulário com odontograma;
- carregamento de serviços, configuração e calendário pela API;
- ausência de erros no console durante o percurso;
- remoção do atalho “Novo Pedido” do painel do Operador.

| Dimensão | Avaliação | Justificativa |
|---|---|---|
| Aderência ao problema | Boa | O ciclo laboratório–dentista está representado e possui retornos de retrabalho |
| Completude do fluxo essencial | Boa | Criação, distribuição, produção, aprovação e cancelamento estão presentes |
| Segurança de autorização | Adequada ao protótipo após correção | Regras passaram para o backend; produção ainda precisa de hardening operacional |
| Integridade e auditoria | Boa para demonstração | Histórico e concorrência cobrem ações críticas |
| Qualidade de dados | Adequada | Odontograma, CRO, componentes, arquivos e expediente possuem validações básicas |
| Testabilidade | Adequada | Fluxo central está automatizado; cobertura total ainda não foi medida |
| Implantação produtiva | Insuficiente | SQLite, arquivos locais, ausência de backup/HTTPS/antivírus/observabilidade |
| Consistência documental | Boa após revisão | Termos, estados, atores e funcionalidades foram reconciliados |

## 5. Backlog recomendado

### Antes da apresentação

1. Executar a migração 0014 e 0015 no banco local.
2. Fazer ensaio manual com Dentista, Gestor e Operador em navegadores/sessões diferentes.
3. Usar dados totalmente fictícios na banca.
4. Capturar evidências de cada estado e do histórico para o capítulo de resultados.
5. Remover ou identificar explicitamente os templates Django antigos como legado.

### Evolução de produto

1. PostgreSQL e armazenamento privado de objetos.
2. HTTPS, backup, logs estruturados, monitoramento e política de retenção.
3. Verificação de conteúdo/antivírus nos uploads e URLs assinadas.
4. Recuperação de senha e MFA. A política de senha foi implementada na R5 ([ux-r5/VALIDACAO.md](ux-r5/VALIDACAO.md)).
5. Notificações e confirmação de leitura.
6. Visualizador 3D. O download consolidado em ZIP foi implementado na R5.
7. Itens de pedido normalizados, tabela de preço histórica e orçamento total.
8. Métricas de SLA, capacidade por operador e relatórios de retrabalho.
9. Avaliação formal de LGPD, base legal, minimização, descarte e atendimento ao titular.

## 6. Conclusão

O Cadify é coerente como protótipo acadêmico de gestão do fluxo digital de próteses dentárias. Após as correções, o caminho principal está protegido e verificável. A documentação deve descrevê-lo como um protótipo funcional validado, sem afirmar que recursos planejados ou requisitos de produção já estão concluídos.
