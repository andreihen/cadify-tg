# Cadify — plano de evolução R2

Data: 08/11/2026. Estado: **passos 1 a 9 implementados e validados localmente**, após autorização do usuário. Evidências e limites: [passos 4 a 6](ux-r2-passos-4-6/VALIDACAO.md) e [entrega final, passos 7 a 9](ux-r2-passos-7-9/VALIDACAO.md). Não houve implantação em produção.

Regra aplicada no passo 7: toda solicitação de cancelamento exige motivo e decisão do gestor, inclusive quando a OS está pendente. Não são calculadas multas, estornos ou cobranças por trabalho parcial automaticamente. O pedido continua no estado produtivo até a decisão; solicitações pendentes precisam ser decididas antes da liberação da entrega. A auditoria fica disponível para operação/gestão; o cliente continua recebendo a instrução da pendência atual.

Correção operacional solicitada durante os passos 4 a 6: o operador entrega para aprovação do gestor; somente o gestor libera o pedido. O cliente pode solicitar retrabalho após a liberação. As referências anteriores deste plano a aprovação pelo cliente ficam substituídas por essa regra.

Registro do passo 1: [validação do calendário](ux-r2-passo-1/VALIDACAO.md).

Registro do passo 2 e do ajuste dos fins de semana: [validação do painel](ux-r2-passo-2/VALIDACAO.md).

Registro do passo 3 e da resposta por informação: [validação dos filtros e atendimento](ux-r2-passo-3/VALIDACAO.md).

Este plano registra a nova solicitação do usuário. As decisões anteriores continuam válidas quando não forem substituídas aqui. A entrega deve ocorrer por incrementos, com demonstração e validação de cada um antes de iniciar o próximo.

## 1. Diagnóstico verificado no código

- O calendário já consulta dias de exceção e identifica fins de semana sem expediente. O problema principal é a diferenciação visual discreta.
- O painel compartilha a estrutura de abas por situação entre dentista e operação. Os filtros atuais são limitados; a paginação é feita no navegador sobre a coleção completa.
- Não existem campos de OS Cliente, idade do paciente ou vínculo de complementar no modelo Pedido.
- Não há entidade de notificação nem preferências de avisos por usuário.
- Boca toda e arcada são atualmente representadas por repetição do serviço nos dentes. O serializer exige um odontograma com dentes, inclusive para essas abrangências. Mudar só a aparência deixaria essa dependência no backend.
- O preço é preservado no pedido. A urgência altera prazo, ordenação e histórico, mas ainda não aplica multiplicador ao valor. Isso deve ser corrigido nos caminhos de criação, edição e alteração de urgência.
- O histórico completo está disponível para o proprietário do pedido. Ele também contém os motivos de correção; ocultá-lo exige manter uma forma clara de apresentar ao cliente o que precisa responder.
- O cancelamento atual muda diretamente a OS para CANCELADO. Não existe solicitação pendente de decisão, justificativa estruturada ou política de cobrança por trabalho já realizado.
- O formulário já é uma página única e tem validações. A nova organização deve preservar o odontograma, os anexos, os componentes já cadastrados e a edição de pedidos devolvidos.

## 2. Experiência proposta para o dentista

O Início permanece como visão geral. O Painel passa a ser uma área de acompanhamento diário, sem as abas atuais por status. No topo ficam Solicitar serviço, Atualizar fila, notificações e um destaque para os casos que precisam de resposta.

Abaixo haverá uma lista única de acompanhamento, filtros combináveis e ordenação explícita. A busca histórica fica numa seção expansível **Todos os serviços**, dentro do mesmo contexto. Essa seção consulta o acervo completo autorizado, independentemente da regra de visibilidade da lista diária.

| Local | Conteúdo proposto |
| --- | --- |
| Início | Indicadores atuais, notificações resumidas e calendário com fechamentos cadastrados evidentes; fins de semana habituais discretos e inativos, sem rótulo de folga. |
| Painel diário | Ações principais, pedidos que aguardam resposta, filtros, lista única e ordenação. |
| Todos os serviços | Busca histórica aprofundada e paginada, incluindo finalizados antigos e cancelados. |
| Solicitação | Formulário único, resumo dos serviços, dados do paciente, vínculo opcional, anexos e confirmação final de prazo e preço. |
| Detalhes da OS | Dados relevantes ao cliente, pendência atual, entrega, valor, vínculos, datas compactas e ações permitidas. |
| Meu perfil | Dados pessoais e preferências de notificações. |

## 3. Requisitos e critérios de aceitação

Os RF-R2-01 a RF-R2-08 estão **implementados e validados para as OS atuais**. O passo 3 substitui a busca, ordenação e paginação locais do painel do dentista por consultas no servidor; acrescenta OS Cliente e a permanência dos finalizados por sete dias. A busca e ordenação de códigos complementares dependem do passo 6. Os demais requisitos continuam planejados para os próximos passos.

Pedido adicional incorporado ao passo 3: **Atender solicitação** permite informar o que o laboratório pediu sem alterar dados clínicos ou arquivos. A resposta obrigatória é registrada e o pedido retorna a PENDENTE, com nova previsão pelo expediente; são preservados preço, urgência e responsável. A edição clínica continua disponível quando a correção exigir alterações.

| ID | Requisito | Critério de aceitação |
| --- | --- | --- |
| RF-R2-01 | Evidenciar dias sem expediente no calendário inicial. | Fechamentos e feriados cadastrados têm contraste, marcação e descrição acessível; trabalho extra continua distinguível. Fins de semana habituais ficam discretos e desativados, sem texto de folga, conforme ajuste solicitado pelo usuário. |
| RF-R2-02 | Retirar as abas por status do painel do dentista. | Lista única com ações próximas da busca; a fila do operador não recebe essa alteração automaticamente. |
| RF-R2-03 | Evidenciar retrabalhos que exigem resposta. | Contador e bloco de atenção abrem os pedidos correspondentes; pendência do cliente e ajuste interno aparecem com nomes distintos. |
| RF-R2-04 | Oferecer filtros combináveis. | Períodos de solicitação, conclusão e previsão de entrega, paciente, dentista autorizado, OS, OS Cliente, situação, retrabalho interno, resposta do cliente e urgência podem ser combinados e limpos. Filtros ativos ficam visíveis. |
| RF-R2-05 | Permitir ordenar a lista. | OS crescente/decrescente, solicitação e entrega prevista têm ordenação determinística. Códigos complementares respeitam sequência numérica, não ordem alfabética de texto. |
| RF-R2-06 | Acrescentar informações úteis na lista. | OS, OS Cliente, paciente, serviço/abrangência resumidos, situação, solicitação, entrega prevista e valor ficam disponíveis; entrega realizada/conclusão é distinguida da previsão. No celular há cartões legíveis. |
| RF-R2-07 | Criar a consulta Todos os serviços. | Pesquisa histórica encontra pedidos antigos e complementares sem depender do painel diário; resultado paginado no servidor e com os mesmos limites de acesso. |
| RF-R2-08 | Retirar finalizados antigos do acompanhamento diário. | Após sete dias corridos completos da conclusão, o pedido deixa essa lista, mas continua no acervo, financeiro e vínculos. Não excluir nem criar novo status de produção. |
| RF-R2-09 | Exibir notificações persistentes no início e no painel. | Avisos possuem OS, descrição, data, estado lido/não lido e acesso ao caso. Ler em uma tela atualiza a outra; atualizar a fila não duplica avisos. |
| RF-R2-10 | Configurar notificações por usuário. | Ativar/desativar eventos de correção ao cliente, início de produção, entrega para aprovação e conclusão; permitir somente urgentes. Preferências persistem após novo login. |
| RF-R2-11 | Criar serviço complementar pelos detalhes da OS. | Nova OS vinculada ao caso autorizado, com ciclo, preço e prazo próprios, acessível nos dois sentidos do vínculo. |
| RF-R2-12 | Permitir complementar pelo formulário de solicitação. | Busca por OS, OS Cliente, paciente e dentista autorizado; seleção mostra o caso de origem antes da confirmação. |
| RF-R2-13 | Numerar complementares de maneira estável. | Exibição como 92302-1, 92302-2; IDs internos existentes permanecem estáveis; criações simultâneas não geram números repetidos. |
| RF-R2-14 | Representar a abrangência nos itens do pedido. | Por elemento exige dentes; arcada exige Superior/Inferior; boca toda não exige seleção de dentes. Preço e quantidade são coerentes com a abrangência. |
| RF-R2-15 | Reformular serviços selecionados. | Itens têm nome, abrangência, quantidade, preço e ações de editar/remover; boca toda mostra o serviço e a abrangência, sem lista de dentes; arcada mostra o arco selecionado. |
| RF-R2-16 | Retirar a cor do formulário. | Não solicitar nova cor; informações antigas permanecem preservadas nos dados para compatibilidade, sem exigir preenchimento. |
| RF-R2-17 | Padronizar previsão de entrega. | Resumo sóbrio, com data e hora, usando a regra de expediente e exceções do servidor; aparência integrada aos demais componentes. |
| RF-R2-18 | Acrescentar idade do paciente. | Idade em anos na data da solicitação, com validação de inteiro não negativo; pedidos antigos podem permanecer sem idade. Obrigatoriedade para novos pedidos a definir. |
| RF-R2-19 | Melhorar a orientação de campos obrigatórios. | Rótulos claros, indicação do que falta, mensagens próximas aos campos, foco no primeiro erro ao tentar enviar e preservação do preenchimento. Backend também rejeita dados inválidos. |
| RF-R2-20 | Simplificar componentes de implante. | Proposta inicial: escolher dentes e aplicar uma marca/modelo ao grupo, com ação rápida para aplicar a todos os implantes e editar exceções. Diferenciar explicitamente pôntico e implante. Validar um protótipo antes de decidir pela remoção. |
| RF-R2-21 | Confirmar urgência ao terminar o preenchimento. | Exibir comparativo normal/urgente com prazo e preço; usuário confirma conscientemente antes de efetivar a escolha. A confirmação não exige um assistente com várias etapas. |
| RF-R2-22 | Aplicar cobrança de urgência. | Total urgente = total base × 2, sem multiplicação acumulativa; criação, edição, alternância, detalhes e financeiro concordam. Preços antigos não são dobrados retroativamente. |
| RF-R2-23 | Priorizar urgentes na operação. | Urgência define prioridade na fila de trabalhos aptos a iniciar, sem interromper automaticamente um trabalho já em execução. Exceções de prioridade de retrabalho precisam ser explicitadas. |
| RF-R2-24 | Simplificar os detalhes para o cliente. | Ocultar auditoria operacional completa, preservar motivo e instruções da pendência atual e substituir calendário grande por resumo de solicitação e entrega prevista/realizada. |
| RF-R2-25 | Melhorar cancelamento. | Solicitação com motivo e confirmação dentro da aplicação; retorno claro, prevenção de envio duplicado e decisão do gestor quando exigida pela política definida. Preservar auditoria. |

## 4. Regras recomendadas

- **Acesso:** dentistas consultam somente o acervo que já têm autorização para acessar. O filtro por dentista não concede acesso a outros clientes. Não existe hoje um modelo de clínica/equipe que autorize compartilhamento automático.
- **Datas:** filtros devem nomear o que medem: solicitação, entrega prevista ou conclusão. Usar o fuso do projeto; incluir o dia final inteiro em intervalos por data e testar o limite dos sete dias.
- **Sete dias:** ocultação calculada na consulta do painel, sem exclusão física, alteração de status ou rotina agendada. Na busca histórica, o pedido continua disponível.
- **Complementar:** é novo serviço, não retrabalho. Recomenda-se uma família com OS raiz e sequência única dentro da família; uma complementar de outra complementar continua na mesma família e pode registrar sua origem direta.
- **Cópia de dados:** paciente e referências podem vir preenchidos para revisão. Não copiar silenciosamente entregáveis, anexos clínicos, urgência ou cobranças do pedido anterior.
- **Preço:** manter preço base, fator de urgência e total de forma rastreável. Usar Decimal no backend; o navegador apresenta a prévia, mas não determina o valor final.
- **Urgência:** não é novo estado da OS. Se o preço ou prazo mudar entre a prévia e a confirmação, mostrar os valores atuais e pedir nova confirmação antes de gravar a escolha.
- **Histórico:** preservar a auditoria para operação/gestão. A visibilidade do cliente deve ser tratada também na API. Os motivos necessários para responder uma correção não podem desaparecer junto do histórico completo.
- **Notificações:** começar com avisos dentro do sistema. Gerar a partir de eventos efetivamente gravados, com controle para não repetir avisos por atualização de tela; não notificar operações revertidas. Não incluir e-mail, WhatsApp ou push nesta entrega.
- **Cancelamento:** tratar a solicitação separadamente do estado produtivo. A OS só se torna CANCELADO após a decisão aplicável. Não presumir estorno, multa ou cobrança por trabalho parcial sem uma regra validada.

## 5. Impactos técnicos e sequência de entregas

| Passo | Entrega demonstrável | Alterações principais | Validação antes de seguir |
| --- | --- | --- | --- |
| 1 | Calendário inicial com dias sem expediente evidentes. | ServiceCalendar e estilos, preservando DiaExcecao e expediente. | Feriado, fim de semana, trabalho extra e acessibilidade nos três tamanhos. |
| 2 | Painel do dentista com lista única e atenção às respostas. | Separar apresentação do dentista da fila operacional; retirar abas por status; manter Solicitar e Atualizar; mostrar dados e valores já existentes; iniciar a seção histórica. | Navegação, contadores, estados vazios, permissões e responsividade; não alterar a fila do operador. |
| 3 | Filtros completos e acervo pesquisável. | Consultas, ordenação e paginação no servidor; OS Cliente opcional; tipos e índices necessários; regra dos sete dias; adaptar consumidores da API gradualmente. | Combinação de filtros, intervalos inválidos, paginação sem repetição, ordenação de OS e limite temporal; sem vazamento entre clientes. |
| 4 | Base correta de itens e formulário reorganizado. | Introduzir ItemPedido com serviço/descrição preservada, abrangência, alvo, quantidade e preço base; migrar legado de modo verificável; manter adaptação de contratos antigos. Derivar o odontograma dos itens por elemento, evitando duas fontes de verdade. Acrescentar idade; retirar cor da entrada; reformular resumo, erros e componentes. | Elemento, arcada superior/inferior, boca toda e combinações; quantidade/preço sem duplicação; preservação de legados e de anexos. Protótipo de componentes revisado pelo usuário. |
| 5 | Prévia e confirmação de urgência com preço dobrado. | Centralizar cálculo de orçamento e prazo no backend; revisar criação, edição e alternância; registrar escolha/preço; adaptar financeiro e ordenação operacional. | Normal ↔ urgente sem acumular fator; serviços mistos; alteração concorrente; feriados e expediente; preço preservado e nenhuma cobrança duplicada. |
| 6 | Criação e consulta de complementares. | Relação de família/origem, código público e sequência com unicidade transacional; endpoints de busca/criação; ações no caso e no formulário. | Duas criações simultâneas, busca autorizada, vínculo bidirecional, família de complementares e ausência de herança financeira indevida. |
| 7 | Detalhes do cliente simplificados e cancelamento reformulado. | Resumo compacto de datas; dados e vínculos relevantes; separar pendência visível e auditoria interna; introduzir solicitação/decisão de cancelamento segundo a política aprovada. | Motivo da correção continua acessível; cancelamento aceito/recusado, repetição, permissões e concorrência com início/entrega. |
| 8 | Notificações com preferências e leitura sincronizada. | Notificacao e preferências por usuário; geração transacional e deduplicação; indicadores no Início e Painel, controles em Meu perfil; atualização periódica moderada enquanto a tela estiver ativa e ao voltar à aplicação. | Lido/não lido em duas telas, eventos habilitados, somente urgentes, isolamento por usuário e ausência de duplicação ou perda em falhas. |
| 9 | Regressão integrada e documentação atualizada. | Consolidar os fluxos e registrar decisões, migrações e evidências. | Suíte atual mais novos cenários; lint/build; testes de API e navegador nos três tamanhos; revisar também relatório, CSV e impressão pendentes da rodada anterior. |

Dependências: passo 3 prepara a busca usada no 6; passo 4 prepara os preços usados no 5; passo 8 depende da definição dos eventos dos passos anteriores. Notificações não devem atrasar a primeira melhoria visual.

Arquivos hoje afetados: `frontend/src/views/{Dashboard,Welcome,NovoPedido,DetalhesPedido,Perfil,Financeiro}.tsx`, `components/ServiceCalendar.tsx`, `services/orders.ts`, `index.css`, `src/pedidos/{models,serializers,api_views,billing,tests}.py` e novas migrações. Novos componentes e serviços devem ser extraídos por responsabilidade, sem ampliar ainda mais o formulário monolítico existente.

## 6. Testes essenciais novos

1. Finalizado há menos de sete dias aparece no acompanhamento; ao completar sete dias sai da lista diária e continua no acervo e financeiro.
2. Pesquisa por OS raiz, complementar e OS Cliente não expõe outro cliente e funciona com paginação/ordenação.
3. Pedido de boca toda é aceito sem dentes artificiais; arcada superior e inferior são itens e cobranças coerentes; elementos continuam usando o odontograma.
4. Campos inválidos são recusados pela API e explicados na interface sem perda de dados.
5. Urgência dobra exatamente o valor base; ligar/desligar repetidamente não acumula taxa; a prioridade é respeitada ao escolher o próximo trabalho apto.
6. Complementares criadas simultaneamente recebem números diferentes e não alteram o pedido de origem.
7. Cliente não acessa a auditoria interna, mas consegue ler e responder o motivo da correção.
8. Solicitação de cancelamento não cancela ou cobra silenciosamente; uma decisão concorrente não sobrescreve produção/entrega sem validar a versão.
9. Notificações respeitam destinatário, preferências, urgência e leitura, sem duplicar após atualização ou gerar avisos de ações revertidas.
10. Preços históricos ausentes continuam explícitos; nenhuma migração inventa preços, idades, dentes, vínculos ou códigos externos.

## 7. Decisões a fechar

| Tema | Recomendação inicial | Situação |
| --- | --- | --- |
| OS Cliente | Código externo opcional informado pela clínica, separado da OS gerada pelo Cadify; não presumir unicidade global. | Implementado no passo 3 como referência opcional, sem preencher pedidos antigos. |
| Urgência ao concluir o formulário | Comparativo normal/urgente ao final da mesma tela, antes do envio definitivo; confirmação de sucesso mostra OS, prazo e valor efetivos. Evita distribuir um pedido antes de o cliente escolher preço/prioridade. Se a escolha precisar ocorrer somente após gerar a OS, definir o bloqueio transitório da distribuição e falhas de confirmação. | Proposta para revisão. |
| Cancelamento | Solicitação com motivo e decisão do gestor para serviço em produção; definir se pendentes também exigem decisão e como tratar trabalho parcial. | Regra operacional e financeira pendente. |
| Idade | Opcional inicialmente, em anos na solicitação, sem exigir atualização de pedidos antigos. | Confirmar se será obrigatória para novos pedidos. |
| Componentes | Prototipar preenchimento por grupo antes de remover; preservar dados já coletados em qualquer decisão. | Avaliar após demonstração. |
| Histórico e “campo dos laboratórios” | Interpretar inicialmente como ocultar auditoria operacional para o dentista e mantê-la internamente. Não foi identificado um campo único chamado “laboratório” no modelo Pedido. | Confirmar qual informação adicional deve sair e para qual perfil. |
| Prioridade | Urgentes à frente de trabalhos normais aptos, sem interromper produção iniciada; retrabalho urgente continua urgente. | Definir se retrabalho normal tem alguma exceção sobre urgente. |

A frase sobre campos obrigatórios foi entendida como um pedido para indicar claramente o que falta e impedir envio incompleto, sem apagar dados. Essa interpretação pode ser ajustada na revisão do formulário.

## 8. Forma de acompanhamento

Após revisar este plano, executar somente o passo acordado. Para cada passo: informar escopo, implementar, executar testes relacionados, demonstrar a interface com dados isolados, registrar o que passou e as limitações e aguardar a revisão do usuário antes de avançar.

Calendário e organização do painel podem começar enquanto os pontos de cobrança, cancelamento e complementar são esclarecidos. Não executar migrações, mudar preços ou alterar permissões apenas com base em uma hipótese ainda pendente.
