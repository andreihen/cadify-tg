# Checkup 2 — Início do dentista

Concluído em 02/11/2026. Esta etapa altera somente a experiência inicial do dentista. A API, os estados do pedido e o painel do operador/gestor continuam com os mesmos fluxos.

## Antes e depois

| Aspecto | Linha de base | Agora |
| --- | --- | --- |
| Ação de criar | Botão no cabeçalho, distante da fila em monitor amplo | Bloco principal com **Criar pedido** e descrição curta do que será informado |
| Casos que pedem resposta | Misturados à tabela e dependentes de filtros | Seção **Precisa da sua resposta** antes do resumo estatístico |
| Mês sem casos | Painel iniciava vazio no mês atual, apesar de haver pedidos | Início considera os pedidos do dentista em todos os meses, sem estado vazio enganoso |
| Celular | Tabela horizontal; status, prazo e ações fora da vista | Cartões com OS, paciente, status, serviço, prazo e uma ação clara |
| Pedidos recentes | Lista longa com colunas operacionais | Cinco pedidos ativos recentes, sem duplicar as pendências; **Ver todos** mantém acesso ao histórico completo e à busca |

**Capturas:** [antes no celular](../ux-checkup-0/capturas/dentista-celular-painel.png) → [agora no celular](capturas/dentista-celular-inicio.png). Também foram registradas as versões [monitor 1920 × 1080](capturas/dentista-monitor-inicio.png) e [notebook 1366 × 768](capturas/dentista-notebook-inicio.png).

Na linha de base, a primeira linha da tabela aparecia por volta de **768 px** no celular. Agora o botão de criar aparece por volta de **329 px** e o primeiro cartão que pede resposta por volta de **486 px**. O conteúdo do documento mede cerca de **382 px** numa viewport de **390 px**, sem rolagem horizontal no corpo.

## Comportamento validado

- O dentista vê **5 casos que exigem resposta** na conta local de teste: retrabalho do cliente e pedidos em aprovação. Esses casos aparecem antes dos indicadores.
- **Criar pedido** abre `/pedidos/novo` e mostra o formulário de solicitação.
- **Responder solicitação** abre um caso `RETRABALHO_CLIENTE` com a ação existente **Editar Dados Clínicos / Anexos**.
- **Revisar entrega** abre um caso `EM_APROVACAO` com a ação existente **Aprovar Caso (Concluir)**.
- **Ver todos** mostra o histórico completo; buscar pela OS `29` retorna um cartão; **Ver recentes** volta aos cinco cartões da lista curta.
- O operador continua vendo **Casos protéticos** e a tabela anterior; após limpar o mês, os **8 casos** atribuídos permanecem na fila. Nenhum controle de distribuição aparece no início do dentista.
- `npm run build`, `npm run lint` e `git diff --check` passaram.

## Limites desta etapa

O botão **Responder solicitação** leva ao detalhe do pedido, onde o dentista encontra a edição de dados e anexos. O detalhe ainda usa a estrutura antiga e será tratado em etapa própria. O novo pedido também conserva o formulário atual; sua reorganização em três etapas pertence ao **Checkup 3**. A fila do operador será tratada no **Checkup 4**.
