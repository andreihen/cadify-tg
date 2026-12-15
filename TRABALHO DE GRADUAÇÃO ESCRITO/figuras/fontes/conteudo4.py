# -*- coding: utf-8 -*-
"""Conteúdo do Capítulo 4 - Ferramentas e Métodos."""

FONTE = "Fonte: Elaborado pelo autor (2026)."
B = []
h = lambda t: B.append(("h2", t))
p = lambda t: B.append(("p", t))
cap = lambda t: B.append(("cap", t))
fonte = lambda t=FONTE: B.append(("fonte", t))
fig = lambda name, rot=False: B.append(("fig", name, rot))

FERRAMENTAS = [
    ("Python", "3.12.10", "PSF License", "Linguagem de programação do backend"),
    ("Django", "6.0", "BSD-3-Clause", "Framework web: ORM, migrações, autenticação e testes"),
    ("Django REST Framework", "3.17.1", "BSD-3-Clause", "Construção da API REST, serializers e permissões"),
    ("Simple JWT", "5.5.1", "MIT", "Autenticação por tokens JWT"),
    ("SQLite", "3.49.1", "Domínio público", "Banco de dados do protótipo"),
    ("PostgreSQL", "A definir", "PostgreSQL License", "Banco de dados previsto para o ambiente de produção"),
    ("Node.js", "24.18.0", "MIT", "Ambiente de execução das ferramentas do frontend"),
    ("React", "19.2.8", "MIT", "Biblioteca da interface de página única"),
    ("TypeScript", "6.0.3", "Apache-2.0", "Tipagem estática do código do frontend"),
    ("Vite", "8.1.5", "MIT", "Servidor de desenvolvimento e geração dos arquivos de produção"),
    ("React Router", "7.18.1", "MIT", "Navegação entre telas e rotas por perfil"),
    ("Axios", "1.18.1", "MIT", "Requisições HTTP à API"),
    ("Lucide", "1.25.0", "ISC", "Ícones da interface"),
    ("Oxlint", "1.75.0", "MIT", "Análise estática do código do frontend"),
    ("Git", "2.55.0", "GPL-2.0", "Controle de versão do código"),
    ("GitHub", "Serviço web", "Proprietária (plano gratuito)", "Hospedagem do repositório remoto"),
    ("draw.io", "Aplicação web", "Apache-2.0", "Modelo conceitual elaborado em Banco de Dados II"),
]

p("Este capítulo descreve os métodos adotados na condução do projeto e as ferramentas utilizadas no desenvolvimento do protótipo do Cadify. Para cada ferramenta são apresentados a versão utilizada, o tipo de licença e a justificativa de sua escolha. Ao final, são descritos os métodos empregados no projeto da interface.")

# ---------------- 4.1 ----------------
h("4.1 Processo de desenvolvimento")
p("O desenvolvimento seguiu o modelo incremental, no qual as atividades de especificação, desenvolvimento e validação são intercaladas e o sistema é construído como uma série de versões, cada uma acrescentando funcionalidades à anterior (SOMMERVILLE, 2011). Segundo Pressman (2011), cada incremento produz uma versão operacional do software, o que permite avaliar o produto e ajustar o planejamento antes do incremento seguinte.")
p("No Cadify, os marcos 1 a 3, apresentados no Capítulo 1, resultaram na primeira versão funcional, com o registro de ordens de serviço, a API e a interface web. A partir dela, a evolução foi organizada em rodadas de revisão, identificadas como R2, R3 e R4. Cada rodada partiu de um plano escrito com as alterações solicitadas, foi implementada e testada e terminou com um registro de validação. Quando uma rodada alterava uma regra definida anteriormente, o novo registro passava a prevalecer, como ocorreu com a urgência, que deixou de alterar o prazo e o valor da ordem de serviço e passou a definir apenas a sua prioridade.")
p("A modelagem do fluxo de trabalho foi orientada pelos princípios do Kanban e do pensamento enxuto. O Kanban aplicado ao trabalho do conhecimento propõe visualizar o fluxo, limitar o trabalho em andamento e gerenciar o fluxo para reduzir o tempo de atendimento (ANDERSON, 2011). O pensamento enxuto, por sua vez, orienta a organização a definir o valor do ponto de vista do cliente, identificar o fluxo de valor, eliminar desperdícios e fazer o trabalho fluir de acordo com a demanda (WOMACK; JONES, 1998).")
p("Esses princípios aparecem no Cadify de três formas. Os estados da ordem de serviço correspondem às colunas de um quadro de produção, e a fila de cada operador mostra o trabalho atribuído a ele. Os retrabalhos e as pendências de informação do cliente são estados próprios, o que torna visível o tipo de desperdício que o laboratório deseja reduzir. O histórico de transições registra as datas de cada etapa e permite, futuramente, medir o tempo de atendimento. O limite de trabalho em andamento por operador não foi implementado no protótipo e permanece como evolução prevista.")
p("O código foi mantido sob controle de versão com o Git, que registra cada alteração em commits e permite recuperar estados anteriores do projeto, e o repositório remoto foi hospedado no GitHub (CHACON; STRAUB, 2014).")

# ---------------- 4.2 ----------------
h("4.2 Arquitetura do protótipo")
p("O Cadify adota a arquitetura cliente-servidor. O cliente é uma aplicação de página única executada no navegador, que se comunica com uma API no servidor por meio de requisições HTTP com dados no formato JSON, seguindo o estilo REST (RICHARDSON; RUBY, 2007). A Figura 9 apresenta os componentes dessa arquitetura.")
cap("Figura 9 – Arquitetura do protótipo do Cadify")
fig("fig_arquitetura")
fonte()
p("A autenticação utiliza JSON Web Tokens (JWT), um formato compacto para transmitir declarações entre duas partes, assinado digitalmente para garantir sua integridade (JONES; BRADLEY; SAKIMURA, 2015). Após o login, a API emite um token de acesso válido por 60 minutos e um token de renovação válido por um dia. A interface envia o token de acesso em cada requisição, e a API identifica o usuário e o seu perfil para aplicar as permissões descritas no Capítulo 3.")
p("As regras de transição de estado são verificadas no servidor, e não apenas na interface. Dessa forma, uma requisição enviada a partir de uma tela desatualizada, ou fora da interface, também é validada. Quando duas pessoas alteram a mesma ordem de serviço ao mesmo tempo, a API recusa a segunda alteração com o código HTTP 409 (conflito), e a interface recarrega os dados antes de permitir uma nova ação. O acesso ao banco ocorre pelo ORM do Django, o que mantém o código independente do sistema gerenciador de banco de dados.")

# ---------------- 4.3 ----------------
h("4.3 Ferramentas utilizadas")
p("As ferramentas foram escolhidas considerando a adequação à arquitetura definida, a maturidade de cada projeto, a disponibilidade de documentação oficial e a experiência prévia do autor. O Quadro 13 apresenta as ferramentas, suas versões e licenças.")
cap("Quadro 13 – Ferramentas utilizadas no desenvolvimento")
B.append(("tools_table",))
fonte("Fonte: Elaborado pelo autor (2026), com base na documentação oficial de cada ferramenta.")
p("No servidor, foi utilizada a linguagem Python (PYTHON SOFTWARE FOUNDATION, 2026) com o framework Django (DJANGO SOFTWARE FOUNDATION, 2026). O Django foi escolhido por oferecer, em um mesmo pacote, o mapeamento objeto-relacional, as migrações de banco de dados, o sistema de autenticação e a estrutura de testes automatizados, recursos usados diretamente no projeto. A API foi construída com o Django REST Framework, que fornece serializers para validar os dados recebidos, classes de permissão e conjuntos de visões (ViewSets) para os recursos REST (DJANGO REST FRAMEWORK, 2026). A autenticação por tokens foi implementada com a biblioteca Simple JWT, integrada ao Django REST Framework (SIMPLE JWT, 2026). Também foram utilizadas bibliotecas auxiliares registradas no arquivo de dependências do projeto: django-cors-headers, que permite o acesso da interface à API quando ambas são executadas em endereços diferentes; python-decouple, que separa as configurações sensíveis do código-fonte; e Pillow, biblioteca de processamento de imagens.")
p("Para a persistência, o protótipo utiliza o SQLite, um banco de dados relacional armazenado em um único arquivo, que dispensa a instalação de um servidor e facilita a execução local e os testes (SQLITE, 2026). Para o ambiente de produção, está prevista a migração para o PostgreSQL, sistema gerenciador de banco de dados de código aberto projetado para o acesso simultâneo de muitos usuários (POSTGRESQL GLOBAL DEVELOPMENT GROUP, 2026). Como o acesso aos dados ocorre pelo ORM do Django, essa migração exige principalmente a alteração das configurações de conexão. A migração também fortalece o controle de concorrência: o bloqueio de registros utilizado nas transições de estado atua sobre linhas individuais no PostgreSQL, enquanto no SQLite a escrita bloqueia o arquivo inteiro do banco.")
p("No cliente, a interface foi desenvolvida com a biblioteca React, que organiza a tela em componentes reutilizáveis (META, 2026), e escrita em TypeScript, que acrescenta tipagem estática ao JavaScript e permite detectar erros de tipo antes da execução (MICROSOFT, 2026). O Vite foi utilizado como servidor de desenvolvimento e para gerar os arquivos estáticos de produção (VITE, 2026), executado sobre o Node.js (OPENJS FOUNDATION, 2026). A navegação entre telas utiliza o React Router (REACT ROUTER, 2026), as requisições à API são feitas com o Axios (AXIOS, 2026) e os ícones vêm da biblioteca Lucide (LUCIDE, 2026). O Oxlint foi utilizado na análise estática do código, apontando erros e padrões problemáticos antes da compilação (OXC, 2026).")
p("Os diagramas do Capítulo 3 e a Figura 9 foram produzidos em formato SVG por scripts em Python, o que permite gerá-los novamente sempre que o modelo for alterado e mantê-los coerentes com o código. O modelo conceitual elaborado na disciplina de Banco de Dados II foi feito no draw.io (JGRAPH, 2026).")
p("Com exceção do GitHub, utilizado no plano gratuito, todas as ferramentas possuem licença de código aberto e podem ser usadas sem custo, inclusive para fins comerciais, o que está de acordo com a previsão de custos do plano de ação apresentado no Capítulo 2.")

# ---------------- 4.4 ----------------
h("4.4 Testes e validação")
p("A verificação do software busca demonstrar que ele atende à sua especificação e revelar defeitos antes da entrega (SOMMERVILLE, 2011). Pressman (2011) recomenda que os testes sejam planejados desde o início do projeto e conduzidos de forma incremental, começando pelos componentes individuais e avançando para a integração entre eles.")
p("No Cadify, as regras de negócio foram verificadas com testes automatizados escritos com o framework de testes do Django e as classes de teste do Django REST Framework. Os testes cobrem o modelo de dados, o cálculo de prazos em horas úteis, as transições de estado permitidas e proibidas para cada perfil, a visibilidade das ordens de serviço, o tratamento de arquivos e o controle de concorrência. Na versão descrita neste trabalho, o conjunto possui 95 casos de teste, todos aprovados na execução de 6 de dezembro de 2026.")
p("Além dos testes, cada rodada de revisão incluiu a análise estática do frontend com o Oxlint, a compilação do TypeScript, a verificação de configuração do Django e a conferência de que os modelos não possuíam migrações pendentes. Antes de aplicar migrações ao banco local, foi feita uma cópia de segurança, e os registros existentes foram comparados com essa cópia para confirmar que nenhum dado havia sido alterado indevidamente.")

# ---------------- 4.5 ----------------
h("4.5 Métodos de projeto da interface")
p("O projeto da interface partiu dos perfis de usuário e dos casos de uso descritos no Capítulo 3. Como cliente e laboratório realizam tarefas diferentes, foram definidas duas experiências sobre os mesmos dados: o portal do cliente, voltado a registrar ordens de serviço, acompanhar prazos e responder solicitações, e a área do laboratório, voltada à fila de produção, à atribuição de responsáveis e à aprovação das entregas. Cada perfil vê apenas as ações que pode executar no estado atual da ordem de serviço.")
p("As decisões de interface foram orientadas pelas heurísticas de usabilidade de Nielsen (1993), especialmente a visibilidade do estado do sistema, a prevenção de erros, a consistência entre as telas e o reconhecimento em vez da memorização. No Cadify, essas heurísticas aparecem nos indicadores de estado e de prazo de cada ordem de serviço, nas notificações de eventos, na exibição das ações apenas quando a transição é permitida, na exigência de motivo para retrabalho e cancelamento e nos componentes de cabeçalho, filtros e barra de ações compartilhados entre as telas.")
p("A interface também segue os princípios do design responsivo, em que o layout se adapta à largura da tela por meio de grades flexíveis e consultas de mídia (media queries) (MARCOTTE, 2011). As telas foram projetadas para três tamanhos de referência: monitor de 27 polegadas, notebook e celular. No celular, as linhas das tabelas de ordens de serviço são exibidas como cartões, para que as informações principais fiquem visíveis sem rolagem horizontal.")
p("A interface foi desenvolvida de forma incremental, em ciclos de revisão. Em cada ciclo, os problemas de uso eram registrados por tela e por tamanho de dispositivo, as alterações eram implementadas e o resultado era documentado em um registro de validação antes do ciclo seguinte. As telas resultantes são apresentadas no Capítulo 5.")

AC = "Acesso em: 6 dez. 2026."
REFS = [
    ("AXIOS. ", "Axios", f": promise based HTTP client for the browser and node.js. 2026. Disponível em: https://axios-http.com/. {AC}"),
    ("CHACON, Scott; STRAUB, Ben. ", "Pro Git", f". 2. ed. Berkeley: Apress, 2014. Disponível em: https://git-scm.com/book. {AC}"),
    ("DJANGO REST FRAMEWORK. ", "Django REST framework", f". 2026. Disponível em: https://www.django-rest-framework.org/. {AC}"),
    ("JGRAPH. ", "draw.io", f". 2026. Disponível em: https://www.drawio.com/. {AC}"),
    ("JONES, Michael B.; BRADLEY, John; SAKIMURA, Nat. ", "RFC 7519", f": JSON Web Token (JWT). [S. l.]: Internet Engineering Task Force, 2015. Disponível em: https://www.rfc-editor.org/rfc/rfc7519. {AC}"),
    ("LUCIDE. ", "Lucide icons", f". 2026. Disponível em: https://lucide.dev/. {AC}"),
    ("MARCOTTE, Ethan. ", "Responsive web design", ". New York: A Book Apart, 2011."),
    ("MICROSOFT. ", "TypeScript", f": JavaScript with syntax for types. 2026. Disponível em: https://www.typescriptlang.org/. {AC}"),
    ("NIELSEN, Jakob. ", "Usability engineering", ". San Francisco: Morgan Kaufmann, 1993."),
    ("OPENJS FOUNDATION. ", "Node.js", f". 2026. Disponível em: https://nodejs.org/. {AC}"),
    ("OXC. ", "Oxlint", f". 2026. Disponível em: https://oxc.rs/. {AC}"),
    ("POSTGRESQL GLOBAL DEVELOPMENT GROUP. ", "PostgreSQL", f". 2026. Disponível em: https://www.postgresql.org/. {AC}"),
    ("PYTHON SOFTWARE FOUNDATION. ", "Python", f". 2026. Disponível em: https://www.python.org/. {AC}"),
    ("REACT ROUTER. ", "React Router", f". 2026. Disponível em: https://reactrouter.com/. {AC}"),
    ("SIMPLE JWT. ", "Simple JWT", f". 2026. Disponível em: https://django-rest-framework-simplejwt.readthedocs.io/. {AC}"),
    ("SQLITE. ", "SQLite", f". 2026. Disponível em: https://www.sqlite.org/. {AC}"),
    ("VITE. ", "Vite", f": the build tool for the web. 2026. Disponível em: https://vite.dev/. {AC}"),
]
