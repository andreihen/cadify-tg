# R2 — passo 1: calendário com expediente evidente

Concluído em 08/11/2026. Escopo autorizado: somente o passo 1 do plano R2.

**Ajuste posterior solicitado pelo usuário:** os fins de semana habituais voltaram a ficar discretos e desativados, sem rótulo de folga. O destaque e a descrição permanecem para fechamentos cadastrados e expediente extra. A versão vigente está registrada no [passo 2](../ux-r2-passo-2/VALIDACAO.md); as capturas abaixo documentam a primeira versão.

## Mudanças

- Folgas e fechamentos têm fundo com padrão diagonal, borda e texto: **Folga** para descanso habitual e **Fechado** para exceção sem expediente.
- Exceções de trabalho têm marcação **Extra**, fundo e borda próprios, inclusive aos sábados e domingos.
- A seleção de um dia preserva a diferenciação entre fechamento e expediente extra.
- Legenda textual e resumo do dia selecionado mostram condição de expediente e descrição cadastrada. Exceção sem descrição recebe uma mensagem adequada, sem ser confundida com fim de semana.
- Cada dia tem descrição acessível e dica de contexto com data, expediente, motivo quando disponível e quantidade de entregas. Hoje possui indicação acessível de data atual.
- Contadores de entregas e navegação entre meses continuam disponíveis. Nenhum prazo foi recalculado por esta mudança.

Código alterado: `frontend/src/components/ServiceCalendar.tsx` e os estilos correspondentes em `frontend/src/index.css`. Por ser um componente compartilhado, os calendários existentes que o utilizam recebem a mesma melhoria visual. As regras do backend, as configurações de expediente e os dados dos pedidos não foram alterados.

## Validação executada

- `npm run lint`: aprovado.
- `npm run build`: aprovado.
- Navegador: feriado configurado, fechamento em dia útil, fechamento sem descrição, descanso habitual e sábado com expediente extra.
- Feriado selecionado: preservou padrão e classe de fechamento; descrição **Finados** apareceu no resumo.
- Expediente extra no sábado: substituiu a marcação de folga e exibiu sua descrição.
- Seleção por Enter: abriu o fechamento com uma entrega, mantendo contador e acesso ao caso.
- Próximo mês e mês anterior: navegação conferida.
- Responsividade: **1920×1080, 1366×768 e 390×844**, sem excesso horizontal no documento nem texto cortado nas marcações. Medidas em [responsividade.json](responsividade.json).

A conferência visual usou o componente real em uma página de validação isolada, com respostas simuladas para o calendário: feriado em 02/11, fechamento em 10/11 com uma entrega, fechamento sem descrição em 11/11 e trabalho extra em 14/11. Esses dados servem somente como exemplos de teste e não foram inseridos na base do sistema. O suporte temporário está em `frontend/.tmp/`, ignorado pelo Git.

Não foram acrescentados testes automatizados nem executada novamente a suíte do backend, pois esta entrega altera somente apresentação e descrição do calendário.

## Evidências

- [Monitor](capturas/calendario-1920.jpg).
- [Notebook](capturas/calendario-1366.jpg).
- [Celular com feriado selecionado](capturas/calendario-390.jpg).

## Próximo incremento

Passo 2 — reorganização do painel do dentista. **Não iniciado**, aguardando revisão do usuário.
