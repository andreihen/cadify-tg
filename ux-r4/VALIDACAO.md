# Cadify R4 — fila, resposta do cliente e solicitação

Data: 08/11/2026. Alterações implementadas conforme a nova solicitação e a imagem fornecida. Esta rodada substitui a regra anterior de urgência com prazo/preço diferentes: **urgência agora define apenas prioridade**.

## Alterações

1. **Fila:** produção padrão exclui RETRABALHO_CLIENTE. Esses casos aparecem na consulta Aguardando cliente, com contador e acesso próprios. A consulta de casos antigos permanece separada dessa seleção. Finalizado/Cancelado foram retirados dos filtros rápidos; as IDs continuam no acervo pesquisável.
2. **Linhas:** ID, cliente, doutor e paciente em colunas separadas e uma linha; serviço retirado da tabela. Reduzidos altura, espaçamentos e textos repetidos. Financeiro segue a mesma separação, preservando o conteúdo útil do CSV. Abertura da linha e seleção em lote mantidas.
3. **Processadores:** seletores exibem somente os nomes, sem Minha fila ou sufixos de perfil. Com processador/Sem processador são opções mutuamente exclusivas, com possibilidade de limpar. Retirado o campo avançado duplicado de Retrabalho pendente.
4. **Detalhes:** calendário removido do operador. Comentários, solicitações de retrabalho e respostas ficam visíveis abaixo de Arquivos/Histórico, com autoria e horário. As abas de auditoria completa e arquivos foram preservadas.
5. **Datas:** início da produção e finalização da produção têm campos próprios, distintos da aprovação/liberação. Iniciar grava o início; finalizar grava a finalização; remover início limpa as datas do ciclo corrente, mantendo a auditoria. Um novo ciclo de produção registra suas novas datas.
6. **Resposta obrigatória:** editar dados ou anexar arquivos mantém RETRABALHO_CLIENTE e não reinicia o prazo enquanto se espera a resposta. Apenas Atender solicitação, com informação ou confirmação de correção não vazia e versão atual, devolve a ID à fila.
7. **Urgência:** seleção visível no formulário, antes do odontograma. Sem multiplicador de preço ou previsão especial nos novos pedidos. A alternância de prioridade preserva valor e datas já registrados. O campo Prazo urgente saiu das configurações e do orçamento; seu dado antigo no modelo permanece apenas por compatibilidade de armazenamento. Não houve reprecificação automática de pedidos históricos. Reenvio com mudança de serviços usa o orçamento confirmado segundo a regra atual.
8. **Idade:** obrigatória no formulário e na criação pela API; zero é aceito, valores negativos e ausência são recusados. Dados históricos desconhecidos não foram inventados; registros antigos podem permanecer sem idade até o preenchimento na edição.
9. **Odontograma:** arcada em foco recebe destaque interno, sem outline projetado para fora. Arcada oposta fica atenuada. Boca toda destaca ambas. Mantidos clique, foco por teclado e dados corretos de abrangência. O ajuste foi orientado pela imagem do usuário, sem afirmar conferência visual da tela em execução.
10. **Implantes:** alternância entre mesmo componente para todos e grupos de elementos; contagem dos selecionados, marca/modelo por grupo e marcação explícita de Sem implante. Classificação é persistida. A API recusa sobreposição, componentes fora da abrangência e implantes sem definição. Arcada não exige inventar cisos nem dentes de cobrança. Os detalhes apresentam os componentes de forma legível em vez de JSON.

## Verificação

**90 testes aprovados**, incluindo oito novos cenários R4:

- edição e arquivo não liberam o retrabalho; resposta vazia é recusada; resposta explícita libera;
- idade obrigatória e idade zero válida;
- urgência e normal possuem o mesmo preço e previsão sob o mesmo instante de criação;
- alternância de prioridade preserva cobrança histórica e datas;
- início/finalização da produção separados da aprovação;
- grupos e elementos sem implante persistem e classificações conflitantes são recusadas;
- implantes por arcada aceitos sem cisos artificiais;
- filtro Com/Sem processador.

Os testes anteriores foram atualizados quando suas expectativas correspondiam a regras que o usuário substituiu: cobrança urgente em dobro e liberação automática pela edição.

Comando: `venv/Scripts/python.exe src/manage.py test pedidos --noinput --settings=r2_test_settings --pythonpath=frontend/.tmp`. Também aprovados lint sem avisos, build, Django check, verificação de migrações e diff check. Nenhuma dependência nova foi instalada.

## Banco local

Backup consistente em `frontend/.tmp/db-antes-r4.sqlite3`. Migrações 0023, 0024 e 0025 aplicadas.

Comparação dos 28 pedidos com o backup: todos os campos anteriores permaneceram idênticos, inclusive preços. As novas datas foram derivadas apenas de transições já registradas: 10 IDs com início conhecido e 8 com finalização conhecida. Ausências permanecem vazias. Integridade SQLite: `ok`. [Evidência de preservação](preservacao.json).

## Limites

A imagem enviada pelo usuário foi inspecionada. **Não houve nova conferência interativa no navegador**, cuja abertura da prévia havia sido recusada na rodada anterior; a restrição não foi contornada. Portanto, lint/build e testes de API não comprovam aparência final, hover, toque, altura renderizada das linhas ou comportamento responsivo. Essa conferência visual continua pendente de acesso autorizado ao navegador.

Não houve publicação, teste de carga ou criação de capturas de tela da versão R4. As capturas das rodadas anteriores não representam esta entrega.

## Correção posterior — tabelas no celular

Removidas regras mobile que misturavam linhas/células de tabela com `tbody` em bloco e cartões flexíveis. Painel, histórico, produção e financeiro mantêm estrutura tabular consistente; a rolagem horizontal fica limitada ao contêiner da lista. Cabeçalho fixo da produção e estilos de impressão preservados. Alteração apenas de CSS, sem novas regras de negócio ou migrações. Lint, build e diff check aprovados; a conferência visual no navegador continua pendente pela restrição já registrada.
