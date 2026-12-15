# Plano incremental de UX e responsividade — Cadify

> Atualização de 08/11/2026: a nova solicitação do usuário substitui o fluxo de três etapas por formulário único e inclui início com calendário, financeiro, perfil pessoal e reorganização das filas e da administração. O registro abaixo permanece como histórico dos checkups anteriores. O estado atual e os testes estão em [ux-revisao-2026-11-08/VALIDACAO.md](ux-revisao-2026-11-08/VALIDACAO.md).

## Objetivo deste documento

Este plano organiza a evolução da interface do Cadify em entregas pequenas e verificáveis. A intenção não é refazer todo o sistema de uma vez, mas corrigir um fluxo por etapa, validar nos três tamanhos de tela e somente então avançar.

As referências analisadas foram:

- o sistema atual do Cadify em monitor de 27 polegadas, notebook e celular;
- os três prints enviados do painel atual;
- as 15 telas do arquivo `exemplo.zip`;
- os fluxos já implementados no projeto: criação, atribuição, produção, retrabalho, aprovação e finalização.

O sistema de exemplo foi usado somente como referência de disposição, hierarquia e sequência. Financeiro, cadastro público, tema claro e outros recursos vistos nele não entram automaticamente no Cadify.

---

## Leitura do problema atual

### Monitor de 27 polegadas

- O conteúdo se espalha por toda a largura e perde unidade visual.
- Os indicadores ficam isolados à esquerda enquanto busca e filtros ficam distantes à direita.
- A tabela assume uma largura muito grande, mas nem sempre usa esse espaço de maneira útil.
- Quando não existem resultados, o vazio ocupa quase toda a tela sem orientar o usuário.

### Notebook

- É o tamanho em que o painel funciona melhor atualmente.
- Mesmo assim, o bloco de indicadores e a barra de ferramentas parecem pertencer a áreas diferentes.
- A tabela possui informação suficiente, mas exige leitura horizontal de muitas colunas.
- Filtros e indicadores competem pela atenção antes da lista de trabalho.

### Celular

- A tabela de desktop continua sendo a estrutura principal.
- Colunas importantes ficam fora da área visível.
- O usuário vê apenas partes das linhas e precisa rolar horizontalmente.
- A navegação ocupa muito espaço antes do conteúdo.
- O resumo superior e os filtros empurram os casos para baixo.
- Uma tabela não deve ser apenas “encolhida” no celular; ela precisa se transformar em cartões de caso.

---

## Decisão principal de produto

O Cadify terá duas experiências operacionais distintas, usando os mesmos dados e o mesmo backend.

### 1. Portal do cliente / dentista

Objetivo principal: criar uma solicitação correta e acompanhar seus próprios casos.

Prioridades da interface:

1. Criar novo pedido.
2. Ver pedidos que precisam de resposta do cliente.
3. Acompanhar prazo e situação.
4. Abrir um caso e consultar arquivos, histórico e entrega.

Essa experiência não deve exibir controles internos de distribuição de trabalho.

### 2. Bancada do operador / designer

Objetivo principal: saber qual trabalho executar agora e avançar o caso com segurança.

Prioridades da interface:

1. Minha fila de trabalho.
2. Casos em retrabalho.
3. Prazo e prioridade.
4. Acesso rápido aos arquivos e especificações.
5. Ação operacional correspondente ao estado atual.

Essa experiência não deve usar a mesma página do dentista apenas escondendo alguns botões. A ordem das informações e a ação principal são diferentes.

### Papel do gestor

O gestor continua com uma visão administrativa própria para distribuir casos, consultar o fluxo geral, gerenciar usuários e serviços. Ele não é uma terceira experiência a ser redesenhada agora; será tratado depois que os dois fluxos principais estiverem estáveis.

---

## Estrutura proposta

### Portal do cliente

- Início
  - ação “Novo pedido” em destaque;
  - pedidos que aguardam resposta do cliente;
  - resumo curto: pendentes, em produção e finalizados;
  - últimos pedidos.
- Pedidos
  - busca;
  - filtros de situação simples;
  - lista responsiva;
  - criação de novo pedido.
- Novo pedido
  - Etapa 1: paciente e serviços;
  - Etapa 2: detalhes clínicos, urgência e arquivos;
  - Etapa 3: revisão e envio;
  - confirmação com número da OS.
- Detalhes do pedido
  - cabeçalho com OS, paciente, status e prazo;
  - andamento;
  - serviços e elementos;
  - arquivos;
  - histórico e ações permitidas ao cliente.

### Bancada do operador

- Minha fila
  - “Próximo trabalho” ou “Continuar trabalho”;
  - retrabalhos em primeiro plano;
  - trabalhos iniciados;
  - trabalhos aguardando início.
- Caso de produção
  - identificação essencial;
  - serviço, dentes e componentes;
  - arquivos clínicos;
  - observações;
  - histórico curto;
  - ação principal fixa conforme o estado.
- Entrega
  - envio do arquivo produzido;
  - observação de entrega;
  - confirmação antes de encaminhar para aprovação.

---

## Regras responsivas

### Monitor amplo — a partir de 1600 px

- O conteúdo não deve ocupar toda a largura disponível.
- Usar uma área central com largura máxima entre 1440 e 1600 px.
- Não afastar filtros e indicadores somente para preencher espaço.
- Usar duas colunas apenas quando houver relação real entre os blocos.
- A tabela pode permanecer em formato tabular, com densidade confortável.

### Notebook — entre 1024 e 1599 px

- A navegação lateral pode permanecer aberta.
- Indicadores devem formar uma linha ou grade compacta.
- Busca, filtros e ação principal precisam ficar no mesmo contexto visual.
- Colunas secundárias da tabela podem ser resumidas.

### Tablet — entre 768 e 1023 px

- A navegação deve recolher.
- Tabelas devem reduzir colunas e permitir abertura de detalhes.
- Formulários de duas colunas passam para uma coluna quando necessário.

### Celular — até 767 px

- Não utilizar a tabela de desktop com rolagem horizontal como solução principal.
- Cada pedido vira um cartão com:
  - OS e paciente;
  - status;
  - prazo;
  - serviço principal;
  - alerta de urgência ou retrabalho;
  - uma única ação principal.
- Filtros abrem em painel inferior ou área expansível.
- A navegação deve ser compacta, por menu ou barra inferior.
- A ação “Continuar” do formulário deve ficar acessível sem cobrir campos.
- Alvos de toque devem ter pelo menos 44 px.

---

## Prompt-base para executar uma melhoria por vez

```text
Você está trabalhando no projeto Cadify, uma plataforma de fluxo de prótese dentária.

Antes de alterar código, leia o PLANO_UX_INCREMENTAL.md, a documentação funcional e os arquivos envolvidos no fluxo solicitado.

Execute somente o checkup informado nesta solicitação. Não antecipe etapas futuras e não faça uma reforma geral do sistema.

Princípios obrigatórios:
- preservar as regras de negócio, permissões por perfil e endpoints existentes;
- manter a identidade visual atual do Cadify: escura, sóbria e com azul-ardósia;
- separar a experiência do dentista/cliente da experiência do operador/designer;
- não copiar o sistema de referência, usando-o somente para hierarquia, agrupamento e progressão;
- priorizar a tarefa principal da tela;
- eliminar informação duplicada antes de acrescentar componentes;
- não resolver celular apenas com rolagem horizontal;
- testar em 1920×1080, 1366×768 e 390×844;
- manter acessibilidade por teclado, foco visível e contraste adequado;
- não alterar backend ou modelo de dados sem justificar a necessidade.

Processo:
1. Faça um diagnóstico curto do checkup.
2. Liste os arquivos que serão alterados.
3. Implemente apenas o escopo autorizado.
4. Execute lint, build e os testes relacionados.
5. Valide visualmente nos três tamanhos de tela.
6. Compare o resultado com os critérios de aceite do checkup.
7. Entregue um resumo do que mudou, o que foi validado e o que ficou para a próxima etapa.

Checkup autorizado: [INSERIR NÚMERO E NOME]
```

---

## Checkups de melhoria

### Checkup 0 — Registrar a linha de base

**Objetivo:** preservar uma referência confiável antes de mudar a estrutura.

**Escopo:**

- capturar as telas atuais de dentista e operador nos três tamanhos;
- listar tarefas principais de cada perfil;
- registrar quantidade de cliques e campos para criar e iniciar um caso;
- registrar problemas visuais e funcionais sem implementar correções.

**Critérios de aceite:**

- seis conjuntos de capturas: dois perfis × três tamanhos;
- lista das tarefas críticas;
- nenhum código de interface alterado.

### Checkup 1 — Estrutura responsiva da aplicação

**Objetivo:** corrigir a base que sustenta todas as páginas.

**Escopo:**

- definir largura máxima do conteúdo em monitor amplo;
- criar breakpoints consistentes;
- recolher a navegação no tablet e celular;
- preservar a navegação lateral no notebook e desktop;
- criar componentes de cabeçalho e barra de ações reutilizáveis.

**Não inclui:** redesenho do dashboard ou do formulário.

**Critérios de aceite:**

- sem grandes vazios causados por elementos afastados no monitor de 27 polegadas;
- conteúdo não encosta nas bordas no notebook;
- menu não ocupa a primeira tela inteira no celular;
- nenhuma página apresenta rolagem horizontal no corpo.

### Checkup 2 — Início do cliente / dentista

**Objetivo:** transformar o painel do dentista em um ponto de partida para solicitar e acompanhar.

**Escopo:**

- ação “Novo pedido” como elemento principal;
- mostrar casos aguardando resposta do cliente;
- resumo de situações limitado ao que ajuda o dentista;
- lista curta de pedidos recentes;
- remover controles de operador e gestor dessa experiência.

**Critérios de aceite:**

- o dentista identifica em até cinco segundos como criar um pedido;
- retrabalho do cliente aparece antes de informações apenas estatísticas;
- a tela não exibe distribuição de operador;
- o celular usa cartões, não tabela horizontal.

### Checkup 3 — Criação do pedido em três etapas

**Objetivo:** reduzir a carga cognitiva do formulário atual.

**Etapa 1 — Paciente e serviços:**

- dados essenciais do paciente;
- escolha da abrangência: dente, arcada ou total;
- odontograma quando aplicável;
- seleção de serviços;
- resumo dos serviços adicionados.

**Etapa 2 — Detalhes e arquivos:**

- componentes de implante quando necessários;
- cor e informações clínicas;
- observações;
- urgência;
- upload de STL, PLY, imagens e documentos.

**Etapa 3 — Revisão e envio:**

- paciente;
- serviços e dentes;
- componentes;
- prazo estimado;
- urgência;
- arquivos;
- ação final clara.

**Critérios de aceite:**

- progresso “Etapa 1 de 3” sempre visível;
- voltar não apaga dados;
- continuar fica desabilitado com explicação quando faltam dados;
- serviços escolhidos aparecem em resumo editável;
- no celular cada etapa usa uma coluna;
- após envio, mostrar número da OS e próximo passo.

### Checkup 4 — Lista de pedidos do cliente

**Objetivo:** facilitar busca e acompanhamento sem sobrecarregar a tela.

**Escopo:**

- busca como primeiro controle;
- filtros rápidos por situação;
- filtros avançados recolhidos;
- tabela no desktop;
- cartões no celular;
- estado vazio com ação para limpar filtros ou criar pedido.

**Critérios de aceite:**

- o mesmo conjunto de filtros funciona em todos os tamanhos;
- filtro ativo permanece evidente;
- a tela vazia explica o motivo provável e oferece ação;
- nenhum dado essencial depende de rolagem horizontal no celular.

### Checkup 5 — Bancada do operador / designer

**Objetivo:** criar uma fila realmente orientada à execução.

**Escopo:**

- separar retrabalhos, iniciados e aguardando início;
- ordenar por prioridade e prazo;
- destacar um próximo trabalho sugerido sem iniciar automaticamente;
- mostrar apenas dados necessários para escolher o caso;
- permitir abrir rapidamente a bancada do caso.

**Critérios de aceite:**

- retrabalhos ficam visíveis sem filtro manual;
- operador entende qual caso está atrasado ou urgente;
- ação “Continuar” aparece para o caso já iniciado;
- ação “Iniciar” aparece apenas quando permitida;
- operador não vê controles administrativos.

### Checkup 6 — Bancada do caso em produção

**Objetivo:** concentrar em uma tela tudo o que o designer precisa para produzir.

**Escopo:**

- cabeçalho compacto com OS, paciente, prazo e estado;
- especificações e odontograma;
- componentes de implante;
- arquivos clínicos;
- observações;
- histórico resumido;
- ação operacional fixa e coerente com o estado.

**Critérios de aceite:**

- nenhuma informação clínica crítica fica escondida em painel secundário;
- arquivos podem ser identificados antes do download;
- a ação principal é única e previsível;
- ações destrutivas ou de devolução exigem confirmação e motivo.

### Checkup 7 — Detalhes e acompanhamento do pedido

**Objetivo:** criar uma leitura comum do caso, adaptada às permissões do perfil.

**Escopo:**

- cabeçalho do caso;
- linha do tempo do andamento;
- resumo de serviços;
- arquivos clínicos e de entrega;
- ações específicas do perfil;
- edição somente quando o estado permitir.

**Critérios de aceite:**

- cliente e operador veem o mesmo estado com linguagem compreensível;
- cada perfil vê apenas ações autorizadas;
- prazo original e prazo ajustado não se confundem;
- histórico permanece auditável.

### Checkup 8 — Validação final entre dispositivos

**Objetivo:** garantir que as melhorias funcionam juntas.

**Cenários obrigatórios:**

1. Dentista cria pedido normal com um serviço e arquivo.
2. Dentista cria pedido com implante, componentes e urgência.
3. Dentista corrige um pedido devolvido.
4. Operador encontra, inicia e continua um caso.
5. Operador envia entrega para aprovação.
6. Gestor atribui operador sem perder a visão geral.
7. Todos os cenários em 1920×1080, 1366×768 e 390×844.

**Critérios de aceite:**

- sem rolagem horizontal no corpo da página;
- sem ações fora da tela ou cobertas;
- sem perda de dados ao voltar etapas;
- foco por teclado acompanha a ordem visual;
- lint, build e testes automatizados aprovados;
- nenhuma regressão nas permissões ou transições de estado.

---

## Prompt recomendado para iniciar agora

```text
Execute o Checkup 0 — Registrar a linha de base, conforme o arquivo PLANO_UX_INCREMENTAL.md.

Não altere a interface ainda. Analise separadamente os perfis DENTISTA e OPERADOR em 1920×1080, 1366×768 e 390×844. Registre capturas, tarefas críticas, quantidade aproximada de interações e problemas encontrados.

Entregue um relatório curto contendo:
- evidências por tamanho de tela;
- problemas classificados em bloqueador, alto, médio ou baixo;
- comparação entre o que o dentista precisa fazer e o que o operador precisa fazer;
- recomendação objetiva para o Checkup 1.

Não implemente o Checkup 1 sem uma nova autorização.
```

---

## Forma de condução

Ao final de cada checkup, decidir apenas uma das opções:

- **Aprovado:** avançar ao próximo checkup.
- **Aprovado com ajustes pequenos:** corrigir somente os itens registrados e repetir a validação.
- **Reprovado:** voltar ao objetivo do mesmo checkup, sem abrir nova frente.

Esse mecanismo evita que uma etapa incompleta seja escondida por uma nova mudança visual.
