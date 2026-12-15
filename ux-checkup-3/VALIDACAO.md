# Checkup 3 — Criação do pedido em três etapas

Concluído em 02/11/2026. O formulário do dentista foi organizado em três etapas, mantendo os mesmos endpoints, regras de permissão e cálculo de prazo do backend.

## Mudanças visíveis

| Etapa | Conteúdo e ação |
| --- | --- |
| 1. Paciente e serviços | Nome, sexo, abrangência por dente/arcada/boca, serviço, odontograma e resumo editável. No celular, os dentes aparecem em grade de sete colunas, sem rolagem horizontal. |
| 2. Detalhes e arquivos | Cor opcional, prazo estimado, urgência, componentes de implante quando necessários, observações e anexos STL/PLY/OBJ/ZIP/PDF/JPG/PNG. |
| 3. Revisão e envio | Resumo de paciente, serviços, dentes, componentes, prazo, urgência e arquivos. Botões para voltar e corrigir cada grupo antes de enviar. |

O indicador de etapa fica visível durante a rolagem. Em telas pequenas, as ações **Voltar** e **Continuar/Enviar** ficam acessíveis no rodapé sem esconder os campos ao final da página. Dados digitados, dentes e anexos escolhidos permanecem ao voltar.

## Capturas

- [Novo pedido, etapa 1 no celular](capturas/novo-pedido-etapa-1-celular.png).
- Caso de teste em edição: [etapa 1 no monitor](capturas/etapa-1-monitor.png), [etapa 1 no notebook](capturas/etapa-1-notebook.png), [etapa 1 no celular](capturas/etapa-1-celular.png), [etapa 2 no celular](capturas/etapa-2-celular.png), [etapa 3 no celular](capturas/etapa-3-celular.png).
- [Confirmação de atualização com número da OS](capturas/confirmacao-celular.png).

## Validação funcional

- **Pedido simples:** paciente, Coroa Sobre Preparo no dente 14, cor A2 e arquivo de teste STL. A submissão criou a **OS #31**, exibiu o número na confirmação e persistiu 1 anexo. A consulta ao banco confirmou uma única OS com esse nome de teste.
- **Avanço protegido:** etapa 1 bloqueia sem paciente/serviço/dente; etapa 2 informa se faltam componentes, marca/modelo ou arquivo. O botão desabilitado mostra o motivo ao lado.
- **Implante e urgência:** rascunho com Coroa Sobre Implante no dente 14 só avançou após selecionar o componente, informar marca/modelo e anexar arquivo. A revisão exibiu o componente e o prazo atualizado ao marcar urgência. Esse segundo rascunho **não foi enviado**.
- **Voltar sem perda:** paciente, serviço, dente, cor e anexo permaneceram preenchidos ao voltar das etapas 2 e 3.
- **Envio apenas na revisão:** o primeiro teste detectou uma submissão automática ao entrar na etapa 3. O evento de **Continuar** foi corrigido e os botões passaram a ter chaves distintas. No reteste, a etapa 3 permaneceu aberta até um clique explícito em **Salvar alterações**. A OS #31 foi atualizada e a confirmação mostrou o mesmo número.
- **Arquivos:** a interface lista os formatos aceitos pelo backend e rejeita extensões incompatíveis antes de criar o pedido. Se a criação da OS ocorrer mas um upload falhar, a tela informa o número criado e orienta a completar os anexos nessa OS, evitando uma segunda criação por tentativa de reenvio.

## Regressão das etapas anteriores

- Checkup 1: sem rolagem horizontal no corpo em 1920×1080, 1366×768 e 390×844. O menu móvel continuou abrindo e fechando.
- Checkup 2: o início do dentista ainda mostra **Criar pedido**, cinco casos que pedem resposta e cartões no celular. A tabela antiga não reapareceu nessa experiência.
- Backend: **15 testes passaram** em `manage.py test pedidos --noinput`; frontend: `npm run build` e `npm run lint` passaram.

## Observação sobre os dados de teste

A **OS #31** foi criada no banco local do protótipo com o nome **Teste de fluxo UX**. Ela permanece como pedido pendente e anexo de teste para inspeção; nenhum pedido preexistente foi modificado.
