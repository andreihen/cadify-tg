# R2 — passo 2 e ajuste do calendário

Concluído em 08/11/2026, conforme autorização do usuário para ajustar os fins de semana e seguir com o passo 2.

## Resultado

- Fins de semana habituais ficam discretos, desativados e sem texto **Folga**. Não exibem o bloco explicativo de descanso. Um sábado com expediente extra permanece ativo e destacado; fechamentos cadastrados mantêm identificação e descrição.
- O dentista recebe uma apresentação própria em `DentistPanel`, separada da fila operacional existente.
- Abas por situação foram substituídas por lista única, seleção de situação, busca e controles de ordenação.
- Busca, Solicitar serviço e Atualizar fila ficam juntos.
- Pedidos que precisam de resposta aparecem no destaque superior, incluindo a quantidade de urgentes. A ação correspondente limpa os filtros anteriores e mostra os pedidos para responder.
- Cada linha mostra OS, paciente, serviço solicitado, situação, solicitação, entrega prevista ou conclusão e valor registrado. Valor ausente aparece como **A conferir**, sem estimar preços antigos.
- Ordenação local por OS crescente/decrescente ou entrega prevista mais próxima. Mantidos filtro de urgência e mês de solicitação.
- **Todos os serviços** é uma seção expansível com busca, situação e ordenação próprias. O atalho **Consultar histórico** abre a seção e leva o foco à pesquisa. Ela inclui pedidos finalizados e cancelados.
- A lista usa tabela no computador e cartões no celular. Cada consulta tem paginação visual de 20 pedidos.

## Conferência no navegador

Foi usada uma página de validação isolada com o Dashboard, Layout e AuthProvider reais, respostas simuladas da API e 36 pedidos fictícios: 26 ativos, 7 finalizados e 3 cancelados. Dois aguardam resposta do cliente, sendo um urgente. Nenhuma conta ou pedido real foi alterado.

Verificações realizadas:

1. Dentista sem abas por status; operador com sua apresentação anterior preservada.
2. Destaque de respostas encontrou os dois pedidos; combinação com urgência reduziu para um.
3. Ordenação crescente colocou a OS 5034 antes da 5036 no conjunto de respostas.
4. Busca por 5036 encontrou um resultado; Responder abriu a rota `/pedidos/5036`.
5. Solicitar serviço abriu `/pedidos/novo`. As páginas de destino no suporte isolado são marcadores de navegação; o formulário e os detalhes reais não foram alterados nesta entrega.
6. Acompanhamento de 26 casos exibiu 20 na primeira página e 6 na segunda.
7. Consultar histórico abriu a seção e focou a busca; a OS 5001, finalizada, apareceu com data de conclusão.
8. Pesquisa inexistente mostrou estado vazio; limpar pesquisa restaurou os resultados; filtro Finalizados retornou sete pedidos.
9. O atalho `?situacao=FINALIZADO`, utilizado pelo Início, abriu o histórico filtrado.
10. Atualizar fila preservou a busca histórica por 5001.
11. Sem pedidos: mensagem apropriada, sem sugerir pendências inexistentes. Falha simulada: aviso e possibilidade de tentar novamente, sem exibir um falso resumo de respostas.
12. Fins de semana habituais desativados e sem marcação textual; sábado extra ativo; fechamento cadastrado identificado como **Fechado**.

## Verificação técnica e responsiva

- `npm run lint`: aprovado.
- `npm run build`: aprovado.
- `git diff --check`: aprovado.
- Painel e calendário conferidos em **1920×1080, 1366×768 e 390×844**; histórico também conferido no celular. Sete registros em [verificacoes.json](verificacoes.json), sem excesso horizontal; tabelas cabem nos respectivos contêineres.
- Conferência visual dos cartões no celular: datas, valores, status e ação disponíveis sem rolagem horizontal.

O suporte de validação está em `frontend/.tmp/`, ignorado pelo Git. Não foram criadas dependências, migrações ou novas regras de backend. A suíte do backend não foi executada novamente nesta entrega de interface.

## Evidências

- [Painel no monitor](capturas/painel-1920.jpg).
- [Painel no notebook](capturas/painel-1366.jpg).
- [Painel no celular](capturas/painel-390.jpg).
- [Cartões de resposta no celular](capturas/painel-cartoes-390.jpg).
- [Histórico no notebook](capturas/historico-1366.jpg).
- [Histórico no celular](capturas/historico-390.jpg).
- [Calendário com fins de semana discretos](capturas/calendario-ajustado-390.jpg).

## Limite deste incremento

A consulta utiliza a coleção já disponibilizada pela API e mantém seu isolamento de acesso existente. Filtros avançados, OS Cliente, pesquisa/paginação no servidor e a regra de retirar finalizados após sete dias pertencem ao **passo 3**, que não foi iniciado.

O acompanhamento diário preserva a regra anterior de mostrar casos ativos; finalizados e cancelados ficam acessíveis em Todos os serviços. A regra futura de permanência temporária dos finalizados ainda será implementada.
