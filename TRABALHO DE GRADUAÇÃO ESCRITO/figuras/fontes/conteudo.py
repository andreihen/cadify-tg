# -*- coding: utf-8 -*-
"""Conteúdo do Capítulo 3 do TG (seções 3.2 a 3.12)."""

FONTE = "Fonte: Elaborado pelo autor (2026)."

RF = [
    ("RF001", "Autenticar usuário", "Evidente", "Altíssima",
     "O sistema deve autenticar o usuário por nome de usuário e senha, emitir token de acesso JWT, permitir sua renovação e restringir as funcionalidades de acordo com o perfil autenticado."),
    ("RF002", "Manter usuários", "Evidente", "Alta",
     "O sistema deve permitir que gestores e administradores cadastrem, editem e arquivem usuários, definindo o perfil de cada um: Administrador Geral, Gestor, Operador ou Cliente."),
    ("RF003", "Manter serviços", "Evidente", "Alta",
     "O sistema deve permitir o cadastro do catálogo de serviços, com nome, valor, abrangência (elemento, arcada ou boca toda), situação ativa e indicação de exigência de componentes de implante."),
    ("RF004", "Configurar expediente e dias de exceção", "Evidente", "Média",
     "O sistema deve permitir que o gestor defina o horário de início e de fim do expediente e cadastre dias de exceção, trabalhados ou não, utilizados no cálculo da previsão de entrega."),
    ("RF005", "Registrar ordem de serviço", "Evidente", "Altíssima",
     "O sistema deve permitir que o cliente registre uma ordem de serviço com paciente, idade, sexo, nome do doutor, código de OS do cliente, odontograma, serviços por abrangência, componentes de implante, cor, observações, prioridade e arquivos clínicos."),
    ("RF006", "Calcular orçamento e previsão de entrega", "Oculto", "Alta",
     "O sistema deve calcular o valor dos itens com base no catálogo vigente e a previsão de entrega com base no expediente e nos dias de exceção, preservando os valores registrados no momento da solicitação."),
    ("RF007", "Gerenciar arquivos", "Evidente", "Altíssima",
     "O sistema deve permitir o envio de arquivos clínicos pelo cliente e de arquivos de produção pela equipe, separados por origem, com download autenticado e retirada lógica mediante motivo."),
    ("RF008", "Atribuir ordem de serviço", "Evidente", "Altíssima",
     "O sistema deve permitir que o gestor atribua ou reatribua ordens de serviço a um profissional habilitado, individualmente ou em lote."),
    ("RF009", "Controlar a produção", "Evidente", "Altíssima",
     "O sistema deve permitir que o responsável inicie a produção e a finalize com a seleção dos arquivos de entrega, e que o gestor remova o início com justificativa, registrando as datas de início e de finalização."),
    ("RF010", "Aprovar e liberar entrega", "Evidente", "Altíssima",
     "O sistema deve permitir que o gestor aprove a entrega que está em aprovação e a libere ao cliente, finalizando a ordem de serviço."),
    ("RF011", "Solicitar retrabalho", "Evidente", "Alta",
     "O sistema deve permitir que o gestor, durante a aprovação, ou o cliente, após a liberação, solicite retrabalho ao operador, com motivo obrigatório."),
    ("RF012", "Solicitar e atender informação do cliente", "Evidente", "Alta",
     "O sistema deve permitir que o responsável ou o gestor solicite informação ou correção ao cliente, e que o cliente responda explicitamente, devolvendo a ordem de serviço à fila."),
    ("RF013", "Cancelar ordem de serviço", "Evidente", "Alta",
     "O sistema deve permitir que o cliente solicite o cancelamento com motivo e que o gestor aceite ou recuse a solicitação com justificativa, além de permitir o cancelamento direto pelo gestor."),
    ("RF014", "Registrar histórico e comentários", "Oculto", "Altíssima",
     "O sistema deve registrar automaticamente cada transição de estado e ação relevante, com autor, data e detalhes, e permitir comentários internos da equipe."),
    ("RF015", "Consultar ordens de serviço", "Evidente", "Alta",
     "O sistema deve permitir a consulta paginada das ordens de serviço autorizadas ao usuário, com pesquisa e filtros por código, paciente, doutor, situação, responsável e período."),
    ("RF016", "Emitir notificações", "Evidente", "Média",
     "O sistema deve gerar notificações persistentes para os eventos do fluxo, de acordo com as preferências de cada usuário, e permitir marcá-las como lidas."),
    ("RF017", "Emitir relatório financeiro", "Evidente", "Média",
     "O sistema deve emitir relatório mensal das ordens de serviço finalizadas, com os valores para conferência e exportação em formato CSV."),
    ("RF018", "Alterar prioridade", "Evidente", "Média",
     "O sistema deve permitir que o cliente ou o gestor altere a urgência de uma ordem de serviço editável, o que afeta apenas sua posição na fila."),
]

RNF = [
    ("RNF001", "Controle de acesso",
     "Todas as rotas da API, exceto a autenticação, devem exigir token JWT válido. O token de acesso expira em 60 minutos e o de renovação, em 1 dia. As permissões devem ser verificadas no backend.",
     "Segurança", "Obrigatório", "Permanente"),
    ("RNF002", "Proteção de arquivos",
     "Arquivos só podem ser baixados por rota autenticada, e o acesso direto às pastas de mídia deve ser bloqueado. O tamanho máximo padrão é de 25 MB por arquivo, e apenas extensões permitidas (STL, PLY, OBJ, ZIP, PDF e imagens) são aceitas.",
     "Segurança", "Obrigatório", "Permanente"),
    ("RNF003", "Controle de concorrência",
     "Ações que alteram uma ordem de serviço devem enviar a versão lida e ser recusadas com HTTP 409 quando houver divergência. Operações críticas devem ocorrer em transação com bloqueio do registro.",
     "Confiabilidade", "Obrigatório", "Permanente"),
    ("RNF004", "Preservação do histórico",
     "Ordens de serviço não podem ser excluídas fisicamente, e arquivos retirados devem manter o registro de autor, data e motivo.",
     "Confiabilidade", "Obrigatório", "Permanente"),
    ("RNF005", "Interface responsiva",
     "A interface web deve ser utilizável em monitores e em dispositivos móveis, com tabelas roláveis dentro do próprio contêiner.",
     "Usabilidade", "Obrigatório", "Permanente"),
    ("RNF006", "Arquitetura cliente-servidor",
     "O frontend deve ser uma aplicação de página única em React com TypeScript que consome a API REST desenvolvida em Django REST Framework.",
     "Manutenibilidade", "Obrigatório", "Permanente"),
    ("RNF007", "Persistência de dados",
     "O protótipo utiliza SQLite, e o acesso aos dados deve ocorrer pelo ORM do Django, de modo a permitir a migração para PostgreSQL no ambiente de produção.",
     "Portabilidade", "Obrigatório", "Transitório"),
    ("RNF008", "Fuso horário e calendário",
     "As datas devem ser registradas no fuso America/Sao_Paulo, e a previsão de entrega deve considerar o expediente e os dias de exceção cadastrados.",
     "Adequação funcional", "Obrigatório", "Permanente"),
    ("RNF009", "Testes automatizados",
     "As regras de transição, as permissões e os cálculos devem ser cobertos por testes automatizados, executados antes de cada entrega.",
     "Manutenibilidade", "Desejável", "Permanente"),
    ("RNF010", "Compatibilidade",
     "O sistema deve funcionar em navegadores atuais, sem a instalação de software adicional pelo usuário.",
     "Portabilidade", "Obrigatório", "Permanente"),
]

RN = [
    ("RN001", "Visibilidade por perfil",
     "O cliente visualiza apenas as próprias ordens de serviço; o operador, apenas as ordens atribuídas a ele; gestores e administradores visualizam todas. Comentários internos são restritos à equipe."),
    ("RN002", "Atribuição de responsável",
     "Somente gestores e administradores atribuem ordens de serviço. O responsável deve ter perfil Operador, Gestor ou Administrador Geral, estar ativo e não arquivado. A atribuição individual é aceita em PENDENTE, INICIADO, RETRABALHO_OPERADOR, RETRABALHO_CLIENTE e EM_APROVACAO; a atribuição em lote, apenas em PENDENTE."),
    ("RN003", "Início da produção",
     "A produção só pode ser iniciada pelo responsável atribuído ou por um gestor, nos estados PENDENTE ou RETRABALHO_OPERADOR, e exige responsável definido. O início registra a data de início do ciclo de produção."),
    ("RN004", "Remoção do início",
     "Somente o gestor pode remover o início de uma ordem em INICIADO, mediante motivo. A ordem retorna a PENDENTE, preservando responsável, arquivos e histórico."),
    ("RN005", "Finalização da produção",
     "A finalização é permitida ao responsável ou ao gestor nos estados INICIADO ou RETRABALHO_OPERADOR e exige ao menos um arquivo de entrega ativo enviado pela equipe. A ordem passa para EM_APROVACAO e registra a data de finalização."),
    ("RN006", "Aprovação exclusiva do gestor",
     "Apenas o gestor aprova e libera a entrega, a partir de EM_APROVACAO, desde que não exista solicitação de cancelamento pendente e haja arquivo de entrega ativo. O cliente só acessa os arquivos da equipe após a liberação."),
    ("RN007", "Retrabalho do operador",
     "A solicitação de retrabalho exige motivo. O gestor pode solicitá-la em EM_APROVACAO ou FINALIZADO; o cliente, apenas após a liberação, em FINALIZADO. A ordem passa para RETRABALHO_OPERADOR."),
    ("RN008", "Solicitação de informação ao cliente",
     "O responsável ou o gestor pode solicitar informação ou correção ao cliente nos estados PENDENTE, INICIADO ou RETRABALHO_OPERADOR, com motivo obrigatório. A ordem passa para RETRABALHO_CLIENTE e deixa a fila de produção."),
    ("RN009", "Resposta explícita do cliente",
     "Editar dados ou anexar arquivos não encerra a pendência. Somente a ação Atender solicitação, com resposta não vazia de até 4.000 caracteres, devolve a ordem para PENDENTE e recalcula a previsão de entrega."),
    ("RN010", "Cancelamento",
     "O cliente solicita o cancelamento com motivo de até 2.000 caracteres, sendo permitida uma solicitação pendente por ordem. O gestor aceita ou recusa com justificativa, ou cancela diretamente. Ordens finalizadas ou canceladas não podem ser canceladas, e nenhuma ordem é excluída fisicamente."),
    ("RN011", "Urgência como prioridade",
     "A urgência altera apenas a ordenação da fila, sem modificar o preço ou a previsão de entrega. Pode ser alterada pelo cliente ou pelo gestor enquanto a ordem estiver em PENDENTE ou RETRABALHO_CLIENTE."),
    ("RN012", "Idade do paciente",
     "A idade do paciente é obrigatória em novas ordens de serviço e deve ser maior ou igual a zero."),
    ("RN013", "Previsão de entrega",
     "A previsão de entrega é calculada em horas úteis a partir do expediente configurado, desconsiderando fins de semana e dias de exceção não trabalhados."),
    ("RN014", "Arquivos por origem e estado",
     "O cliente envia e retira arquivos apenas em PENDENTE ou RETRABALHO_CLIENTE; a equipe, em qualquer estado não encerrado. A retirada de arquivo é lógica e exige motivo."),
    ("RN015", "Controle de versão",
     "Toda ação que altera a ordem de serviço deve informar a versão lida. Se o registro tiver sido alterado por outro usuário, a ação é recusada e a tela deve ser atualizada."),
    ("RN016", "Criação de Administrador Geral",
     "Somente um administrador geral pode criar outro usuário com esse perfil."),
    ("RN017", "Preservação de valores",
     "O valor e os itens de cobrança registrados na solicitação não são recalculados por alterações posteriores no catálogo de serviços ou na prioridade."),
]

UC = [
    ("UC01", "Autenticar-se", "Usuário", ["RF001"]),
    ("UC02", "Manter usuários", "Gestor, Administrador Geral", ["RF002"]),
    ("UC03", "Manter serviços", "Gestor", ["RF003"]),
    ("UC04", "Configurar expediente e exceções", "Gestor", ["RF004"]),
    ("UC05", "Registrar ordem de serviço", "Cliente", ["RF005", "RF006", "RF007", "RF018"]),
    ("UC06", "Gerenciar arquivos", "Cliente, Operador", ["RF007"]),
    ("UC07", "Atribuir ordem de serviço", "Gestor", ["RF008"]),
    ("UC08", "Executar produção", "Operador", ["RF009", "RF014"]),
    ("UC09", "Aprovar e liberar entrega", "Gestor", ["RF010", "RF014"]),
    ("UC10", "Solicitar retrabalho", "Cliente, Gestor", ["RF011"]),
    ("UC11", "Solicitar informação ao cliente", "Operador", ["RF012"]),
    ("UC12", "Atender solicitação", "Cliente", ["RF006", "RF012"]),
    ("UC13", "Cancelar ordem de serviço", "Cliente, Gestor", ["RF013"]),
    ("UC14", "Consultar OS e histórico", "Usuário", ["RF014", "RF015"]),
    ("UC15", "Gerenciar notificações", "Usuário", ["RF016"]),
    ("UC16", "Emitir relatório financeiro", "Cliente, Gestor", ["RF017"]),
]

RF_RN = {
    "RF001": ["RN001", "RN016"], "RF002": ["RN016"], "RF003": ["RN017"], "RF004": ["RN013"],
    "RF005": ["RN011", "RN012", "RN013", "RN017"], "RF006": ["RN013", "RN017"],
    "RF007": ["RN001", "RN006", "RN014"], "RF008": ["RN002", "RN015"],
    "RF009": ["RN003", "RN004", "RN005", "RN015"], "RF010": ["RN006", "RN010", "RN015"],
    "RF011": ["RN007", "RN015"], "RF012": ["RN008", "RN009", "RN013", "RN015"],
    "RF013": ["RN010", "RN015"], "RF014": ["RN001", "RN004"], "RF015": ["RN001"],
    "RF016": ["RN001"], "RF017": ["RN001", "RN017"], "RF018": ["RN011", "RN015"],
}

UC_SPECS = [
    {"titulo": "Registrar ordem de serviço", "id": "UC05",
     "descricao": "Permite que o cliente solicite ao laboratório um serviço de modelagem CAD.",
     "ator": "Cliente",
     "pre": "Cliente autenticado e ao menos um serviço ativo no catálogo.",
     "principal": ["1. O cliente seleciona a opção de nova solicitação.",
                   "2. O sistema apresenta o formulário com o odontograma e os serviços ativos.",
                   "3. O cliente informa paciente, idade, sexo, nome do doutor e código de OS do cliente, quando houver.",
                   "4. O cliente define a prioridade e seleciona os serviços com sua abrangência no odontograma.",
                   "5. Quando o serviço exige implante, o cliente informa os componentes ou marca os elementos sem implante.",
                   "6. O cliente anexa os arquivos clínicos e confirma a solicitação.",
                   "7. O sistema valida os dados, calcula o orçamento e a previsão de entrega e registra a ordem de serviço como PENDENTE.",
                   "8. O sistema registra o evento no histórico e exibe a confirmação."],
     "pos": "Ordem de serviço registrada como PENDENTE e disponível na fila do gestor.",
     "alternativo": ["3a. A idade não é informada ou é negativa.", "3a.1. O sistema recusa o envio e indica o campo a corrigir.",
                     "5a. Os componentes de implante se sobrepõem ou estão fora da abrangência selecionada.",
                     "5a.1. O sistema recusa o envio e solicita a correção.",
                     "6a. O arquivo possui extensão não permitida ou excede o limite de tamanho.",
                     "6a.1. O sistema recusa o arquivo e mantém os demais dados preenchidos."]},
    {"titulo": "Executar produção", "id": "UC08",
     "descricao": "Permite que o responsável inicie e conclua a produção de uma ordem de serviço atribuída.",
     "ator": "Operador (ou Gestor)",
     "pre": "Ordem de serviço em PENDENTE ou RETRABALHO_OPERADOR, com responsável atribuído.",
     "principal": ["1. O operador abre a ordem de serviço a partir da sua fila.",
                   "2. O operador aciona a opção Iniciar produção.",
                   "3. O sistema valida o responsável, o estado e a versão, altera o estado para INICIADO e registra a data de início e o histórico.",
                   "4. O operador realiza a modelagem no software CAD, fora do Cadify.",
                   "5. O operador envia os arquivos de produção.",
                   "6. O operador seleciona os arquivos de entrega e aciona a opção Finalizar produção.",
                   "7. O sistema valida os arquivos, altera o estado para EM_APROVACAO, registra a data de finalização e notifica o gestor."],
     "pos": "Ordem de serviço em EM_APROVACAO, com os arquivos de entrega associados.",
     "alternativo": ["3a. A versão exibida está desatualizada.", "3a.1. O sistema recusa a ação e solicita a atualização da tela.",
                     "4a. As informações recebidas são insuficientes.",
                     "4a.1. O operador solicita informação ao cliente (UC11), e a ordem passa para RETRABALHO_CLIENTE.",
                     "6a. Nenhum arquivo de entrega é selecionado.", "6a.1. O sistema recusa a finalização."]},
    {"titulo": "Aprovar e liberar entrega", "id": "UC09",
     "descricao": "Permite que o gestor revise a entrega produzida e a libere ao cliente.",
     "ator": "Gestor",
     "pre": "Ordem de serviço em EM_APROVACAO.",
     "principal": ["1. O gestor abre uma ordem de serviço em aprovação.",
                   "2. O sistema apresenta os dados, os arquivos de entrega e o histórico.",
                   "3. O gestor revisa os arquivos de entrega.",
                   "4. O gestor aciona a opção Aprovar e liberar.",
                   "5. O sistema verifica se não há cancelamento pendente e se existe arquivo de entrega ativo.",
                   "6. O sistema altera o estado para FINALIZADO, registra a data de conclusão, libera os arquivos ao cliente e gera a notificação."],
     "pos": "Ordem de serviço FINALIZADA, com os arquivos de entrega disponíveis ao cliente.",
     "alternativo": ["3a. A entrega não atende ao solicitado.",
                     "3a.1. O gestor solicita retrabalho com motivo (UC10), e a ordem passa para RETRABALHO_OPERADOR.",
                     "5a. Existe solicitação de cancelamento pendente.", "5a.1. O sistema bloqueia a liberação até a decisão do cancelamento.",
                     "5b. Não há arquivo de entrega ativo.", "5b.1. O sistema bloqueia a liberação e orienta a solicitação de retrabalho."]},
    {"titulo": "Atender solicitação", "id": "UC12",
     "descricao": "Permite que o cliente responda a uma solicitação de informação ou correção feita pela equipe.",
     "ator": "Cliente",
     "pre": "Ordem de serviço em RETRABALHO_CLIENTE.",
     "principal": ["1. O cliente acessa a ordem de serviço com pendência.",
                   "2. O sistema exibe o motivo da solicitação.",
                   "3. O cliente, se necessário, edita os dados ou anexa novos arquivos.",
                   "4. O cliente redige a resposta e aciona a opção Atender solicitação.",
                   "5. O sistema valida a resposta e a versão do registro.",
                   "6. O sistema altera o estado para PENDENTE, recalcula a previsão de entrega e registra a resposta no histórico."],
     "pos": "Ordem de serviço de volta à fila, com a resposta registrada.",
     "alternativo": ["3a. O cliente apenas edita os dados ou anexa arquivos, sem responder.",
                     "3a.1. A ordem permanece em RETRABALHO_CLIENTE.",
                     "5a. A resposta está vazia ou excede 4.000 caracteres.", "5a.1. O sistema recusa a ação e solicita a correção.",
                     "5b. A versão exibida está desatualizada.", "5b.1. O sistema solicita a atualização da tela antes da resposta."]},
]

# Blocos: (tipo, ...)
B = []
h = lambda t: B.append(("h2", t))
p = lambda t: B.append(("p", t))
cap = lambda t: B.append(("cap", t))
fonte = lambda t=FONTE: B.append(("fonte", t))
fig = lambda name, rot=False: B.append(("fig", name, rot))

# ---------------- 3.2 BPMN ----------------
h("3.2 BPMN")
p("A Business Process Model and Notation (BPMN) é uma notação padronizada pelo Object Management Group para a modelagem de processos de negócio. Sua especificação define elementos gráficos para eventos, atividades, gateways, fluxos de sequência e raias, com o objetivo de oferecer uma representação compreensível tanto para os analistas de negócio quanto para a equipe técnica responsável pela implementação (OMG, 2011).")
p("Na Engenharia de Requisitos, a modelagem de processos auxilia a compreensão do contexto em que o software será utilizado, uma vez que torna explícitas as atividades executadas, os participantes envolvidos e os pontos de decisão do fluxo (SOMMERVILLE, 2011). Com isso, o diagrama funciona como instrumento de comunicação entre as partes interessadas e como referência para a identificação de requisitos e regras de negócio.")
p("A Figura 2 apresenta o processo de atendimento de uma ordem de serviço no Cadify, organizado em raias que correspondem aos papéis de Cliente, Gestor e Operador.")
cap("Figura 2 – Diagrama BPMN do fluxo da ordem de serviço")
fig("fig_bpmn", True)
fonte("Fonte: Elaborado pelo autor (2026), com base na notação BPMN 2.0 (OMG, 2011).")
p("O processo inicia quando o cliente registra a ordem de serviço com os dados do paciente, o odontograma, os serviços solicitados e os arquivos clínicos. Em seguida, o gestor atribui um responsável pela produção. Ao iniciar o trabalho, o operador avalia se as informações recebidas são suficientes; caso não sejam, solicita ao cliente uma complementação, e a ordem de serviço só retorna à fila após o registro explícito da resposta. Com as informações adequadas, a modelagem é realizada no software CAD, externo ao Cadify, e o operador anexa os arquivos de entrega e finaliza a produção.")
p("A entrega é revisada pelo gestor, que pode aprová-la e liberá-la ao cliente ou devolvê-la ao operador para retrabalho. Após a liberação, o cliente avalia o resultado e, se necessário, solicita um novo ajuste, que retorna ao operador. O cancelamento, que pode ocorrer em diferentes pontos do fluxo, não foi representado no diagrama para preservar sua legibilidade e é tratado nas regras de negócio e no diagrama de estados.")
p("Para o projeto, o BPMN permitiu identificar os pontos de controle que precisavam ser garantidos pelo sistema, como a exigência de um responsável antes do início da produção, a aprovação exclusiva pelo gestor e a separação entre o retrabalho do operador e a pendência de informação do cliente. Esses pontos foram convertidos nos requisitos e nas regras apresentados nas seções seguintes.")

# ---------------- 3.3 RF ----------------
h("3.3 Requisitos Funcionais")
p("Requisitos funcionais descrevem os serviços que o sistema deve oferecer, a forma como deve reagir a entradas específicas e o comportamento esperado em determinadas situações (SOMMERVILLE, 2011). Wiegers e Beatty (2013) acrescentam que esses requisitos expressam aquilo que os desenvolvedores precisam implementar para que os usuários consigam realizar suas tarefas e alcançar os objetivos de negócio.")
p("Os requisitos funcionais do Cadify foram derivados das necessidades levantadas na elicitação e do fluxo representado no BPMN. Cada requisito foi classificado quanto à categoria, sendo evidente quando é percebido diretamente pelo usuário e oculto quando é executado internamente pelo sistema, e quanto à prioridade para o MVP. O Quadro 3 apresenta a documentação desses requisitos.")
cap("Quadro 3 – Requisitos Funcionais do sistema")
B.append(("rf_table",))
fonte()

# ---------------- 3.4 RNF ----------------
h("3.4 Requisitos Não Funcionais")
p("Requisitos não funcionais são restrições sobre os serviços ou as funções oferecidos pelo sistema, como restrições de tempo, de processo de desenvolvimento e de padrões, e frequentemente se aplicam ao sistema como um todo (SOMMERVILLE, 2011). A norma ISO/IEC 25010 organiza a qualidade do produto de software em características como adequação funcional, eficiência de desempenho, compatibilidade, usabilidade, confiabilidade, segurança, manutenibilidade e portabilidade, que servem de referência para a classificação desses requisitos (ISO, 2011).")
p("O Quadro 4 apresenta os requisitos não funcionais definidos para o Cadify, classificados por tipo, obrigatoriedade e permanência. Requisitos transitórios são aqueles válidos apenas para a etapa atual do protótipo.")
cap("Quadro 4 – Requisitos Não Funcionais do sistema")
B.append(("rnf_table",))
fonte()

# ---------------- 3.5 RN ----------------
h("3.5 Regras de Negócio")
p("Regras de negócio são declarações que definem ou restringem algum aspecto do negócio, como políticas, normas e condições que o software deve respeitar, independentemente da forma como será implementado (WIEGERS; BEATTY, 2013). Elas se originam no domínio da organização, e não na tecnologia, e por isso costumam dar origem a requisitos funcionais e a validações específicas do sistema.")
p("Sua documentação explícita é importante porque evita que decisões do negócio fiquem dispersas no código ou dependam do conhecimento de pessoas específicas, além de facilitar a verificação de que o sistema se comporta como esperado (SOMMERVILLE, 2011). No Cadify, as regras são aplicadas no backend, de modo que a interface apenas reflete permissões que são efetivamente verificadas pela API. O Quadro 5 apresenta as regras de negócio do sistema.")
cap("Quadro 5 – Regras de Negócio do sistema")
B.append(("rn_table",))
fonte()

# ---------------- 3.6 Casos de uso ----------------
h("3.6 Casos de Uso")
p("Um caso de uso descreve a interação entre um ator e o sistema para atingir um objetivo, registrando o comportamento do sistema diante das solicitações dos envolvidos, inclusive em cenários alternativos e de exceção (COCKBURN, 2005). Na UML, o diagrama de casos de uso representa os atores, os casos de uso e os relacionamentos entre eles, oferecendo uma visão externa das funcionalidades do sistema (BOOCH; RUMBAUGH; JACOBSON, 2006).")
p("A importância dessa técnica está na capacidade de organizar os requisitos a partir dos objetivos dos usuários, o que facilita a validação com as partes interessadas e serve de base para o projeto, a implementação e os testes (GUEDES, 2018). No Cadify, o ator abstrato Usuário reúne as funcionalidades comuns a todos os perfis. O Gestor especializa o Operador, pois também pode assumir a produção, e o Administrador Geral especializa o Gestor. O Quadro 6 apresenta o índice dos casos de uso, e a Figura 3, o diagrama correspondente.")
cap("Quadro 6 – Índice de Casos de Uso")
B.append(("uc_index",))
fonte()
cap("Figura 3 – Diagrama de Casos de Uso do Cadify")
fig("fig_casos_uso")
fonte()
p("A especificação detalhada foi elaborada para os casos de uso que concentram as principais regras do fluxo da ordem de serviço, apresentados nos Quadros 7 a 10.")
for i, spec in enumerate(UC_SPECS):
    cap(f"Quadro {7 + i} – Caso de Uso {spec['titulo']}")
    B.append(("uc_spec", i))
    fonte()

# ---------------- 3.7 Classes ----------------
h("3.7 Diagrama de Classes")
p("O diagrama de classes descreve os tipos de objetos presentes no sistema e os relacionamentos estáticos existentes entre eles, apresentando atributos, operações e restrições sobre a forma como os objetos se conectam (FOWLER, 2005).")
p("Trata-se de um dos diagramas mais utilizados da UML, pois fornece a base estrutural para a implementação e para o projeto do banco de dados, além de permitir verificar se as informações exigidas pelos requisitos estão representadas no modelo (GUEDES, 2018). A Figura 4 apresenta o diagrama de classes do Cadify, construído a partir dos modelos implementados no Django.")
cap("Figura 4 – Diagrama de Classes do Cadify")
fig("fig_classes", True)
fonte()
p("A classe Pedido concentra os dados da ordem de serviço e é composta por itens de cobrança, anexos, registros de histórico e solicitações de cancelamento, que não existem de forma independente da ordem a que pertencem. A classe Usuario participa como cliente solicitante e como responsável pela produção. As operações do ciclo de vida, como atribuição, início, finalização, aprovação e cancelamento, são implementadas na classe de controle PedidoViewSet, responsável por validar permissões, estados e versões antes de alterar o Pedido e registrar o Historico_Pedidos. Os itens de cobrança armazenam o nome e o valor do serviço no momento da solicitação, o que preserva o valor histórico mesmo que o catálogo seja alterado.")

# ---------------- 3.8 Atividades ----------------
h("3.8 Diagrama de Atividades")
p("O diagrama de atividades representa o fluxo de controle de um processo, mostrando a sequência de ações, os pontos de decisão e as atividades que podem ocorrer em paralelo (BOOCH; RUMBAUGH; JACOBSON, 2006). Com o uso de partições, também permite identificar qual participante é responsável por cada ação.")
p("Sua importância está em detalhar a lógica de casos de uso que envolvem diversas verificações internas, o que nem sempre fica claro na descrição textual (GUEDES, 2018). A Figura 5 apresenta as atividades envolvidas na finalização da produção e na liberação da entrega, que correspondem aos casos de uso UC08 e UC09.")
cap("Figura 5 – Diagrama de Atividades da finalização e liberação da entrega")
fig("fig_atividades")
fonte()
p("Ao receber a solicitação de finalização, a API verifica o perfil do usuário, se ele é o responsável pela ordem de serviço e se o estado atual permite a ação. Em seguida, confere a versão do registro, para evitar que alterações concorrentes sejam sobrescritas. Somente após essas validações os arquivos de entrega são gravados e a ordem passa para EM_APROVACAO. Na revisão, o gestor pode aprovar a entrega ou solicitar retrabalho; ao aprovar, o sistema ainda impede a liberação quando há solicitação de cancelamento pendente ou quando não existe arquivo de entrega ativo.")

# ---------------- 3.9 Estados ----------------
h("3.9 Diagrama de Estados")
p("O diagrama de estados especifica a sequência de estados pelos quais um objeto passa durante sua existência, os eventos que provocam as transições e as condições que devem ser satisfeitas para que elas ocorram (BOOCH; RUMBAUGH; JACOBSON, 2006). A notação tem origem nos statecharts propostos por Harel (1987), que introduziram recursos como os estados compostos para representar sistemas reativos de forma mais compacta.")
p("No Cadify, esse diagrama é central, pois o objetivo de controlar o fluxo das ordens de serviço por meio de uma máquina de estados exige que cada transição seja permitida apenas em estados específicos e para perfis autorizados. A Figura 6 apresenta os estados da classe Pedido.")
cap("Figura 6 – Diagrama de Estados da ordem de serviço")
fig("fig_estados")
fonte()
p("A ordem de serviço é criada no estado PENDENTE e passa para INICIADO quando o responsável inicia a produção. A finalização leva o caso para EM_APROVACAO, a partir do qual o gestor pode liberar a entrega, levando-o para FINALIZADO, ou solicitar retrabalho, levando-o para RETRABALHO_OPERADOR. O estado RETRABALHO_CLIENTE representa a espera por informação do cliente, e apenas a resposta explícita devolve o caso para PENDENTE. Todos os estados agrupados como Em andamento admitem cancelamento, enquanto FINALIZADO só pode ser reaberto por uma solicitação de retrabalho. O estado CANCELADO é final e preserva o histórico da ordem de serviço.")

# ---------------- 3.10 Sequência ----------------
h("3.10 Diagrama de Sequência")
p("O diagrama de sequência representa a interação entre objetos ao longo do tempo, destacando a ordem das mensagens trocadas para realizar um cenário específico (FOWLER, 2005). Cada participante é representado por uma linha de vida, e as mensagens são dispostas de cima para baixo, na ordem em que ocorrem.")
p("Esse diagrama é útil para verificar como as responsabilidades estão distribuídas entre as camadas da arquitetura e para identificar dependências entre componentes (GUEDES, 2018). A Figura 7 apresenta a sequência de mensagens da finalização da produção.")
cap("Figura 7 – Diagrama de Sequência da finalização da produção")
fig("fig_sequencia")
fonte()
p("A interface React envia à API uma requisição HTTP POST para o recurso da ordem de serviço, seguindo o estilo de arquitetura REST, no qual as operações são expressas sobre recursos identificados por URLs (RICHARDSON; RUBY, 2007). A requisição inclui o token JWT, a versão lida do registro e os arquivos selecionados. A API valida o token e o perfil, obtém o pedido com bloqueio do registro e, no fragmento alternativo, devolve um erro quando o estado é inválido ou a versão diverge. No cenário válido, os arquivos são gravados, o pedido é atualizado, o histórico e as notificações são registrados e a interface recebe o novo estado e a nova versão.")

# ---------------- 3.11 Matriz ----------------
h("3.11 Matriz de Rastreabilidade")
p("A rastreabilidade de requisitos é a capacidade de descrever e acompanhar a vida de um requisito, tanto em direção à sua origem quanto em direção aos artefatos que o implementam (GOTEL; FINKELSTEIN, 1994). A matriz de rastreabilidade registra essas relações em forma de tabela, cruzando os requisitos com outros elementos do projeto.")
p("Sua importância está na análise de impacto: quando uma regra ou um requisito muda, a matriz indica quais partes do sistema precisam ser revistas, além de evidenciar requisitos sem implementação ou regras sem requisito associado (SOMMERVILLE, 2011). O Quadro 11 relaciona os requisitos funcionais às regras de negócio, e o Quadro 12, os requisitos funcionais aos casos de uso.")
cap("Quadro 11 – Matriz de Rastreabilidade: Requisitos Funcionais x Regras de Negócio")
B.append(("matrix_rn",))
fonte()
cap("Quadro 12 – Matriz de Rastreabilidade: Requisitos Funcionais x Casos de Uso")
B.append(("matrix_uc",))
fonte()

# ---------------- 3.12 DER ----------------
h("3.12 Diagrama Entidade-Relacionamento")
p("O Diagrama Entidade-Relacionamento (DER) representa os dados de um domínio por meio de entidades, atributos e relacionamentos, abordagem proposta por Chen (1976) com o objetivo de oferecer uma visão unificada dos dados, independente da forma de armazenamento.")
p("O modelo de dados é a base para a criação do banco relacional, pois define tabelas, chaves e cardinalidades e contribui para a integridade das informações (HEUSER, 2009; ELMASRI; NAVATHE, 2005). A Figura 8 apresenta o modelo lógico implementado no Cadify, obtido a partir dos modelos e das migrações do Django. No banco de dados, cada tabela recebe o prefixo do aplicativo, como em pedidos_pedido.")
cap("Figura 8 – Modelo lógico do banco de dados do Cadify")
fig("fig_der", True)
fonte()
p("A tabela pedido é o centro do modelo e se relaciona com usuario em dois papéis: solicitante (dentista_id) e responsável pela produção (operador_id). As tabelas item_pedido, anexo, historico_pedidos e solicitacao_cancelamento dependem do pedido. A tabela notificacao associa cada aviso ao destinatário, ao pedido e ao evento de histórico que o originou, e preferencias_notificacao mantém uma única configuração por usuário. As tabelas servico, configuracao e dia_excecao não possuem chaves estrangeiras e são consultadas no cálculo de valores e prazos. As colunas origem_id e raiz_id vinculam ordens complementares, recurso mantido apenas para a consulta de registros anteriores.")
p("Na disciplina de Banco de Dados II, foi elaborado um modelo lógico mais abrangente, com entidades para empresas, faturas e pagamentos. Esse modelo representa uma possível evolução do produto e não corresponde ao banco implementado no protótipo.")

REFS = [
    ("BOOCH, Grady; RUMBAUGH, James; JACOBSON, Ivar. ", "UML: guia do usuário", ". 2. ed. Rio de Janeiro: Elsevier, 2006."),
    ("CHEN, Peter Pin-Shan. The entity-relationship model: toward a unified view of data. ", "ACM Transactions on Database Systems", ", v. 1, n. 1, p. 9-36, 1976."),
    ("COCKBURN, Alistair. ", "Escrevendo casos de uso eficazes", ": um guia prático para desenvolvedores de software. Porto Alegre: Bookman, 2005."),
    ("GOTEL, Orlena C. Z.; FINKELSTEIN, Anthony C. W. An analysis of the requirements traceability problem. In: IEEE INTERNATIONAL CONFERENCE ON REQUIREMENTS ENGINEERING, 1., 1994, Colorado Springs. ", "Proceedings", " [...]. Los Alamitos: IEEE Computer Society Press, 1994. p. 94-101."),
    ("GUEDES, Gilleanes T. A. ", "UML 2", ": uma abordagem prática. 3. ed. São Paulo: Novatec, 2018."),
    ("HAREL, David. Statecharts: a visual formalism for complex systems. ", "Science of Computer Programming", ", v. 8, n. 3, p. 231-274, 1987."),
    ("HEUSER, Carlos Alberto. ", "Projeto de banco de dados", ". 6. ed. Porto Alegre: Bookman, 2009."),
    ("INTERNATIONAL ORGANIZATION FOR STANDARDIZATION (ISO). ", "ISO/IEC 25010", ": systems and software engineering: systems and software quality requirements and evaluation (SQuaRE): system and software quality models. Geneva: ISO, 2011."),
    ("OBJECT MANAGEMENT GROUP (OMG). ", "Business Process Model and Notation (BPMN)", ": version 2.0. Needham: OMG, 2011. Disponível em: https://www.omg.org/spec/BPMN/2.0/. Acesso em: 6 dez. 2026."),
    ("WIEGERS, Karl; BEATTY, Joy. ", "Software requirements", ". 3. ed. Redmond: Microsoft Press, 2013."),
]
