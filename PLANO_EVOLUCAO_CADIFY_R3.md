# Cadify R3 — interface e operação por perfil

Atualização posterior: regras de urgência, retorno do retrabalho, densidade das listas, datas e implantes foram substituídas pela solicitação R4. Implementação e testes em [ux-r4/VALIDACAO.md](ux-r4/VALIDACAO.md). Este plano continua como registro das decisões da rodada R3.

Data: 08/11/2026. Estado: **passos 1 a 8 implementados; passo 9 com testes e verificações técnicas concluídos, conferência visual pendente**. A execução conjunta foi autorizada pelo usuário após a revisão do plano. A permissão do navegador recusou abrir a prévia local; não houve tentativa de contorno. Resultados e limites em [validação R3](ux-r3/VALIDACAO.md).

As decisões deste documento substituem as anteriores apenas nos pontos alterados pelo usuário. Nome do doutor foi introduzido como opcional para preservar cadastros anteriores; complementares novas foram desabilitadas e os vínculos existentes preservados. Cancelamento direto pelo gestor exige motivo e registra a decisão; o cliente continua solicitando. Nenhuma implantação foi realizada.

## Direção da interface

Priorizar listas compactas, ações próximas do contexto e filtros acessíveis. Reduzir cartões grandes, textos explicativos repetidos e botões redundantes. Preservar o sino compacto. Manter a diferença entre três contextos: acompanhamento do cliente, produção do laboratório e consulta histórica.

Fluxo preservado: operador ou gestor responsável produz → entrega para aprovação → gestor aprova → cliente recebe a entrega. O cliente solicita retrabalho após liberação. Concluir a produção não equivale a liberar a entrega ao cliente.

## Diagnóstico do código atual

- O cliente tem acompanhamento e histórico expansível no mesmo componente; a operação usa abas por situação, paginação local e coleção completa da API.
- Os filtros têm seletores de ordenação e urgência, período de previsão de entrega e campo chamado Dentista.
- Não existe nome do doutor separado da conta solicitante. A conta usa o papel interno DENTISTA; renomear a apresentação não deve modificar permissões nem presumir compartilhamento entre laboratórios.
- As preferências atuais têm booleanos por evento e um filtro global de urgência. Os destinatários são parcialmente compartilhados; não há ação de marcar todos como lidos.
- A atribuição individual e em lote aceita somente usuários OPERADOR. O gestor já pode executar algumas transições, mas não é selecionável como responsável pela produção.
- Arquivos clínicos e entregável usam estruturas diferentes e listas de extensões. A entrega principal é um campo único; não existe uma coleção de arquivos da equipe com comentários e retirada auditada uniforme.
- O odontograma fica oculto para arcada/boca toda. Complementares continuam disponíveis no formulário e nos detalhes.

## Entregas incrementais

| Passo | Entrega para revisão | Critérios principais |
| --- | --- | --- |
| 1 | Tabelas compactas e abertura da ID | Duplo clique na linha, ID acessível por teclado/toque, financeiro navegável; retirar Ver pedido redundante. |
| 2 | Painel e histórico do cliente separados | Serviços recentes no painel; Histórico em destino próprio; pendências compreensíveis sem grandes blocos. |
| 3 | Filtros e ordenação pelos cabeçalhos | Campos menores, controles rápidos externos, nomes atualizados, ordenação no servidor. |
| 4 | Nova solicitação e odontograma | Nome do doutor, saída das complementares, odontograma permanente e destaque de arcada inteira. |
| 5 | Fila de produção do gestor | Página única, rolagem da tabela, cabeçalho fixo, filtro por responsável e distribuição facilitada. |
| 6 | Detalhes e ações do gestor | Dados acima das ações, gestor como produtor, remover início e calendário retirado do contexto gestor. |
| 7 | Arquivos, comentários e histórico | Abas Arquivos/Histórico; origem dos arquivos separada; formatos diversos e operações auditadas. |
| 8 | Notificações e preferências por perfil | Eventos próprios, três opções por evento e marcar todas como lidas. |
| 9 | Validação integrada e acabamento | Fluxos dos três perfis, permissões, concorrência, grandes filas, responsividade e documentos atualizados. |

### 1. Tabelas compactas e navegação

- Diminuir altura das linhas, espaçamentos e repetição de rótulos; manter ID, paciente, situação, prazo e valores legíveis.
- Duplo clique em qualquer área livre da linha abre a ID, no painel, histórico, produção e financeiro.
- Cliques em checkbox, filtro, menu, link ou botão não podem abrir a ID acidentalmente nem executar ações duas vezes.
- Retirar o botão Ver pedido das linhas. O número da ID permanece um link para abertura com um clique/toque ou Enter, para teclado e celular, onde duplo clique não é uma interação adequada.
- Financeiro mantém relatório, CSV, valores e impressão; linhas compactas permitem entrar no serviço e voltar ao contexto do relatório.
- Validar linhas extensas, seleção de texto, seleção em lote, toque e retorno aos filtros/posição da consulta.

### 2. Painel do cliente e histórico

- Painel de serviços dedicado aos recentes, com Solicitar serviço, Atualizar, sino e indicadores discretos.
- Histórico como aba de navegação/tela própria, com pesquisa independente e acesso pelo menu e pelo estado vazio do painel. Não recriar abas por status.
- Preservar a regra atual de finalizados recentes por até sete dias no painel do cliente; antigos e cancelados permanecem pesquisáveis no histórico.
- Pendências mostram o que está sendo aguardado e de quem: informação/ajuste solicitado ao cliente versus ajuste sendo realizado pela equipe.
- Usar Retrabalho pendente para a resposta exigida do cliente, com destaque discreto na própria linha e acesso à instrução pelo pedido. Manter Atender solicitação para resposta informativa.
- Estado vazio orienta a procurar no Histórico quando o serviço não está entre os recentes.

### 3. Filtros e cabeçalhos

- Retirar o seletor Ordenar por. Cabeçalhos ordenáveis alternam crescente/decrescente, com seta e indicação acessível; incluir OS, solicitação, conclusão, valor e prioridade/situação conforme a coluna disponível.
- Ordenação considera o conjunto completo no servidor, com desempate estável pela ID. A ordenação visual não altera a prioridade produtiva real do caso.
- Filtros rápidos externos: Urgentes, Retrabalho e Situação. Booleanos como botões ligado/desligado; Situação como opções selecionáveis, pois possui mais de dois estados. Todos limpa a restrição.
- No painel avançado, campos menores para OS, OS Cliente, paciente, Cliente e períodos de solicitação/conclusão. Retirar o período de entrega prevista da interface.
- Trocar Dentista por Cliente nos locais que identificam a conta do laboratório/solicitante. Nome do doutor será um dado separado da ID.
- Trocar Aguardando cliente por Retrabalho pendente. Para Sim/Não, usar checkboxes mutuamente exclusivos; nenhuma marcada significa sem restrição. Não confundir Não com limpar o filtro.
- Mostrar filtros aplicados e limpeza individual; não duplicar controles rápidos nos avançados.
- Reutilizar a linguagem e a estrutura dos filtros na fila do gestor, acrescentando responsável/processador e acesso a serviços antigos.

### 4. Solicitação e odontograma

- Acrescentar Nome do doutor no pedido, distinto do paciente e da conta Cliente. Mostrar em detalhes e pesquisa; obrigatoriedade para pedidos novos será apresentada na revisão do formulário. Não preencher registros antigos com nomes presumidos.
- Retirar pesquisa de origem, seleção de vínculo e ação Criar serviço complementar. Desabilitar novas criações desse tipo na API também. Preservar IDs/vínculos já existentes para consulta, sem renumerar ou excluir pedidos.
- Manter o odontograma visível em todos os tipos de aplicação.
- Serviço por elemento: hover/foco e clique afetam o dente.
- Serviço por arcada: hover/foco em um elemento destaca toda a arcada correspondente; clique seleciona/remove a arcada superior ou inferior inteira. Ambas podem ser selecionadas quando permitido.
- Boca toda: destacar a abrangência global e selecionar o conjunto como unidade, mantendo o resumo sem lista de dentes.
- Preservar a representação correta dos itens e quantidades: o efeito visual não pode voltar a criar dentes artificiais no backend para cobrança de arcada ou boca toda.
- Funcionar por teclado e toque, sem depender exclusivamente de hover. Preservar seleções anteriores ao trocar de tipo de serviço.

### 5. Fila do gestor

- Um único espaço de produção, sem fragmentar a fila em páginas de status. Remover calendário da fila; filtros no topo, tabela ocupando a área principal e cabeçalho fixo dentro da rolagem da lista.
- Selecionar um processador mostra sua fila; oferecer Todos, Sem responsável e Minha fila. Permitir selecionar gestores habilitados como responsáveis.
- Seleção em lote e barra de atribuição próximas da tabela; mostrar quantidade selecionada, destino e resultado. Mudança de filtro não pode atribuir IDs escondidas inadvertidamente.
- A fila produtiva padrão reúne casos ainda produtivos. Ao operador finalizar a produção, a ID sai desse conjunto e fica acessível pelo filtro Aguardando aprovação na mesma página; não perde a etapa de aprovação do gestor.
- Após aprovação/liberação ou cancelamento, não aparece na fila produtiva. A pesquisa ampliada encontra também os casos antigos pelo mesmo espaço de filtros.
- Para grandes volumes, carregar resultados em blocos no servidor e usar rolagem contínua/virtualização se necessária. Uma página de trabalho não implica baixar todo o banco nem renderizar milhares de linhas de uma vez.
- Preservar estabilidade da ordenação, versões dos pedidos e distribuição atômica em lote. Atualizar a fila após transições.

### 6. Detalhes e produção pelo gestor

- Paciente, cliente, doutor e dados clínicos acima das ações; retirar o calendário da visão do gestor nos detalhes. No Início do gestor, retirar também o calendário e priorizar indicadores operacionais, conforme a solicitação geral para essa visão.
- Botões consistentes em tamanho, cor e hierarquia: Iniciar Produção, Finalizar Produção, Adicionar Comentário, Ajuste Cliente, Retrabalho Operador, Reatribuir Operador e Cancelar ID.
- Mostrar somente ações válidas para o estado/perfil. Cancelar ID respeita a decisão auditada do gestor; cliente continua solicitando cancelamento.
- Gestor pode receber pedidos em sua fila, iniciar, produzir, enviar arquivos e finalizar; permissões e seletores da API precisam aceitar isso individualmente e em lote.
- Quando INICIADO, trocar Iniciar Produção por Remover início. Proposta: voltar a PENDENTE, preservando responsável e arquivos, com motivo e histórico; não tratar como retrabalho nem apagar o início anterior.
- Remover início não deve permitir alterar casos entregues/liberados nem sobrescrever uma alteração concorrente.
- Finalizar Produção continua enviando para aprovação. Preservar a autorização já existente para aprovação pelo gestor; se ele também produziu o caso, não introduzir restrição adicional sem solicitação.

### 7. Arquivos, comentários e histórico

- Nos detalhes internos, abas Arquivos e Histórico, com conteúdo e contagem próprios. Manter a auditoria interna restrita ao laboratório.
- Em Arquivos, separar Arquivos do cliente e Arquivos da equipe. Cada arquivo indica nome, tamanho, autor, data e situação.
- Enquanto a ID não estiver finalizada/cancelada, permitir envio e retirada de arquivos ao gestor e ao operador autorizado, conforme a origem e a responsabilidade no caso.
- Operador pode enviar formatos diversos: RAR/ZIP, imagens, áudio, vídeo, PDF, arquivos CAD e outros tipos. Atualizar backend e formulário, evitando continuar limitando o envio aos tipos atuais de STL/entregável.
- Manter limite de tamanho explícito e download autenticado. Tipos sem visualizador são baixados, sem tentar abri-los como modelo 3D. Arquivos de trabalho da equipe não são automaticamente entregas liberadas ao cliente.
- Associar os arquivos que compõem a entrega à finalização, preservando a aprovação antes da liberação e a compatibilidade dos entregáveis antigos.
- Retirada não apaga silenciosamente o registro: registrar autor, horário, nome e motivo; definir como indisponível com rastreabilidade. Arquivos do cliente continuam identificados como origem cliente quando uma retirada for autorizada.
- Adicionar Comentário registra texto, autor e horário no histórico interno. Comunicação visível ao cliente continua por ações explicitamente destinadas ao cliente; não publicar comentário interno automaticamente.
- Testar múltiplos arquivos, envio parcial/falha, repetição, download, retirada, cliente alheio, operador não responsável e envio simultâneo à finalização.

### 8. Notificações por perfil

Manter o sino compacto; acrescentar Marcar todas como lidas, atingindo todo o acervo autorizado, não apenas os 50 avisos da página. Eventos posteriores à ação continuam não lidos. Persistir a leitura e refletir a contagem em outras telas/sessões.

Cada evento tem sua própria opção: **Nenhuma / Todas as IDs / Apenas urgentes**. O filtro global de urgência deixa de ser a única forma de configuração. Todas as IDs significa todas as IDs autorizadas ao usuário, nunca as de outros clientes.

| Perfil | Eventos propostos |
| --- | --- |
| Cliente/dentista | Ajuste ou solicitação de informação; início da produção; entrega finalizada e liberada pelo gestor; cancelamento da ID pelo gestor. |
| Gestor | Novas solicitações; produção entregue aguardando aprovação; resposta do cliente; retrabalho solicitado; pedido de cancelamento; atribuição/retribuição de sua própria fila. |
| Operador | Atribuição/reatribuição de caso; resposta do cliente; retrabalho direcionado ao operador; retirada de sua responsabilidade; cancelamento de caso sob sua responsabilidade. |

Os eventos do cliente foram solicitados explicitamente. A seleção de eventos internos acima é uma proposta para revisão. Evitar avisos de ações praticadas pelo próprio destinatário quando não houver utilidade operacional. Mudança de responsável exige identificar destinatário anterior/novo sem divulgar casos a terceiros.

Cliente não recebe entrega como liberada quando o operador apenas finaliza: esse evento é para o gestor; a liberação ocorre após aprovação.

Migrar preferências existentes preservando intenção: evento desativado → Nenhuma; ativado com urgência global → Apenas urgentes; demais ativados → Todas as IDs. Eventos novos usam padrões documentados e distintos por perfil. Não apagar notificações antigas nem regenerar avisos ao atualizar a tela.

### 9. Validação e entrega

- Testar API e interface por cliente, gestor e operador; manter isolamento dos acervos.
- Fluxo integrado: criar com doutor → atribuir ao gestor/operador → iniciar/remover início → comentar/anexar → finalizar → aprovar → liberar → solicitar retrabalho.
- Regressão de preço urgente, expediente, cancelamento, sete dias do cliente, financeiro/CSV e IDs antigas/complementares preservadas.
- Verificar ordenação global, filtros combinados, fila extensa, rolagem e seleção em lote; duplo clique sem interferir em ações.
- Notificações por evento/perfil, três preferências, deduplicação, marcar todas com mais de uma página e evento concorrente à leitura.
- Arquivos variados e limites, origem, retirada, histórico e bloqueio antes da liberação.
- Responsividade em monitor, notebook e celular; teclado, foco e cabeçalhos ordenáveis acessíveis.
- Testes automatizados relacionados, lint/build, migrações com backup e comparação de dados; capturas em banco isolado. Não confundir teste local com implantação.

## Ordem e acompanhamento

Executar um incremento por vez após a revisão do plano. Apresentar resultado, evidências e limites antes do seguinte, como solicitado. Passos 1 a 3 definem a estrutura visual usada no 5; passo 4 fornece os novos dados; passos 6 e 7 definem eventos e autoria usados no 8. Em cada incremento, testes relacionados são executados imediatamente; o passo 9 consolida a regressão.

O plano anterior permanece como registro histórico. As alterações implementadas e os testes desta rodada estão no registro R3. A sequência acima descreve a decomposição aprovada; a autorização posterior do usuário permitiu executar todos os incrementos na mesma rodada. A etapa de conferência visual permanece explicitamente pendente.
