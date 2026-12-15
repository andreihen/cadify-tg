# Cadify R3 — implementação e validação

Data: 08/11/2026. Escopo: nove incrementos autorizados pelo usuário. **Implementação dos passos 1 a 8 concluída; passo 9 validado por código/API, com validação visual ainda pendente.** Não houve publicação em produção.

## Entregas

| Requisito | Implementação | Verificação realizada |
| --- | --- | --- |
| RF-R3-01 — listas compactas | Tabela compartilhada, ID navegável e duplo clique na área livre da linha; ações, links e seleção não acionam a linha. Financeiro também compacto/navegável. | Revisão de código e lint/build. Interação no navegador pendente. |
| RF-R3-02 — acompanhamento e acervo | Painel recente; Histórico na rota `/historico`, menu e atalho. Respostas pendentes indicadas por linha e resumo discreto. | Consulta autorizada e regra de sete dias cobertas pela suíte; navegação revisada no código. |
| RF-R3-03 — filtros | Ordenação crescente/decrescente nos cabeçalhos; filtros rápidos, avançados menores, Cliente, Doutor, Retrabalho pendente Sim/Não e sem período de previsão na interface. Filtros no URL. | API: ordenação global, páginas, filtros combinados, prioridade, responsável e isolamento. |
| RF-R3-04 — solicitação | Nome do doutor separado da conta, odontograma visível, destaque e seleção por arcada/boca toda; complementares novas retiradas da interface e recusadas na API. | Tipos, lint/build e regressão de abrangência/preço. Vínculos legados testados; efeitos de hover/toque não conferidos visualmente. |
| RF-R3-05 — produção | Fila única com rolagem interna, cabeçalho fixo, pesquisa de antigos, filtro por processador, gestores selecionáveis, atribuição em lote. | API e controle de versão/lote; acumulação e rolagem revisadas no código. |
| RF-R3-06 — gestor produtor | Dados clínicos antes das ações, botões consistentes, início/finalização, remover início com motivo, gestor em sua fila e cancelamento direto auditado. Calendário retirado do gestor. | Testes de permissão, estado, versão, preservação de dados, preço e auditoria. |
| RF-R3-07 — recursos | Abas Arquivos/Histórico; arquivos Cliente/Equipe separados; diversos formatos para equipe; retirada lógica; comentários internos; entrega de vários arquivos. | Envio/download, autorização, tamanho, retirada preservando armazenamento, entrega/liberação e comentários testados. |
| RF-R3-08 — avisos | Sino mantido; eventos por perfil; Nenhuma/Todas as IDs/Apenas urgentes por evento; marcar todas as páginas como lidas. | Preferências, destinatários, leitura, deduplicação, rollback e isolamento testados. |
| RF-R3-09 — regressão | Migrações, backup, preservação, testes automatizados e compilação. | 82 testes, lint/build/check/diff aprovados. Conferência visual bloqueada. |

## Regras preservadas e decisões

- Cliente corresponde à conta solicitante/laboratório; `nome_doutor` é um dado opcional de cada pedido. Não há novos acessos compartilhados entre clínicas, nem troca dos códigos internos de perfil.
- Fluxo: produção → EM_APROVACAO → aprovação do gestor → FINALIZADO/liberado. A conclusão da produção sai da fila produtiva padrão e permanece pesquisável em Aprovação. O cliente não recebe aviso de entrega liberada antes da aprovação.
- Urgência mantém base × 2, sem acumulação. Não há reprecificação ou renumeração de pedidos antigos.
- Início removido pelo gestor retorna a PENDENTE, preservando responsável, arquivos e preço. Motivo obrigatório e evento auditado.
- Cancelamento direto pelo gestor registra motivo e decisão, inclusive se já havia solicitação do cliente. O cliente continua solicitando avaliação; não há multa/estorno automático.
- Histórico interno e comentários não são publicados ao cliente. Motivo do ajuste atual continua disponível para Atender solicitação.
- Fila carregada em blocos de 20, em uma página de trabalho com rolagem progressiva. Lotes preservam o limite existente de 100 pedidos. Filtros limpam a seleção; seleção em lote exige versões atuais. Consulta da primeira página atualiza em até 30 segundos enquanto visível, sem seleção/operação em andamento. Nas páginas já expandidas, Atualizar fila reinicia a consulta.
- Fila padrão exclui produção entregue, finalizados e cancelados; pesquisa ampliada e filtros de situação recuperam esses casos. Cliente mantém finalizados recentes por menos de sete dias; antigos permanecem no Histórico e no financeiro.
- Arquivos da equipe aceitam extensões diversas, inclusive RAR, áudio e vídeo, mantendo o limite configurado pelo servidor. O formulário apresenta o limite retornado pela API. Arquivos clínicos enviados pelo cliente preservam os formatos anteriores.
- Retirada preserva arquivo físico e registro, com autoria/motivo/data. Download de retirado é recusado. Equipe pode trabalhar nos arquivos antes da finalização; cliente só vê arquivos da equipe selecionados para entrega e aprovados. Retirar a última entrega impede uma aprovação sem arquivos.
- Tipos sem visualizador são baixados com autenticação. O servidor Django de desenvolvimento bloqueia acesso direto às duas pastas de mídia. Servidor externo de arquivos em produção precisa aplicar a mesma privacidade; não foi configurado/deployado nesta rodada.
- Novas complementares são recusadas, inclusive em solicitações simultâneas. Famílias/códigos existentes continuam consultáveis e pesquisáveis.
- Preferências antigas foram traduzidas para opções por evento sem apagar notificações antigas. Novos eventos não criam avisos retroativos. Marcar todas atinge avisos autorizados anteriores ao instante da operação; eventos posteriores continuam não lidos.

## Testes executados

`venv/Scripts/python.exe src/manage.py test pedidos --noinput --settings=r2_test_settings --pythonpath=frontend/.tmp`: **82 testes aprovados**. São os 66 cenários anteriores, adaptados quando uma regra foi substituída pelo usuário, e 16 novos cenários R3 em `src/pedidos/test_r3.py`.

Os novos testes cobrem:

1. Atribuição em lote ao gestor, início e remoção preservando arquivos, preço e responsável.
2. Remover início: permissão, estado indevido e versão desatualizada.
3. Comentário interno com autoria e bloqueio ao cliente/operador alheio.
4. Formatos RAR, MP3, MP4, PNG, PDF e extensão genérica; retirada lógica e armazenamento preservado.
5. Limite de tamanho, versão ausente, operador alheio e estado finalizado no envio.
6. Entrega múltipla, aviso ao gestor, arquivos ocultos ao cliente e liberação após aprovação.
7. Recusa de arquivos retirados/IDs inválidos na entrega.
8. Separação de origem e retirada autorizada pelo gestor.
9. Filtros de doutor/processador, ordenação global e paginação de 45 registros, sem exposição de outro cliente.
10. Nome do doutor alterado sem modificar a conta solicitante.
11. Eventos diferentes por perfil e rejeição de preferências fora do perfil.
12. Três modos por evento, independentes entre si.
13. Marcar todas em 121 avisos, preservando os de outro usuário e deixando um aviso posterior não lido.
14. Reatribuição com avisos ao novo e ao antigo responsável; antigo sem acesso ao pedido.
15. Cancelamento direto pelo gestor, com registro e preço preservado.
16. Última entrega retirada impede aprovação vazia.

Também aprovados: `npm --prefix frontend run lint` (sem avisos), `npm --prefix frontend run build`, `manage.py check`, `manage.py makemigrations --check --dry-run` e `git diff --check`.

As configurações temporárias de teste usam hasher rápido somente na suíte. Não houve troca de autenticação nem instalação de dependências novas.

## Migração local

Backup consistente: `frontend/.tmp/db-antes-r3.sqlite3`. Migrações 0021 e 0022 aplicadas ao banco local.

Comparação com o backup:

- 28 pedidos: todos os campos anteriores idênticos.
- 25 anexos originais: todos os campos anteriores idênticos.
- 3 preferências originais: campos anteriores idênticos; nova configuração por evento adicionada.
- 2 itens de cobrança existentes preservados.
- 8 referências de entregáveis legados registradas como arquivos da equipe, reutilizando os caminhos existentes, sem copiar ou apagar os arquivos físicos.
- SQLite integrity_check: `ok`. Evidência em [preservacao.json](preservacao.json).

Metadados desconhecidos dos arquivos antigos, como autoria e tamanho, não foram inventados. O registro de entregáveis legados ocorre na migração e é identificado como registro anterior, sem afirmar uma data original de upload desconhecida.

## Limite da validação visual

Foi preparado banco de QA separado, com 64 pedidos fictícios e três contas para conferir os perfis. A tentativa de abrir `http://127.0.0.1:5189/dashboard` foi recusada pela permissão do navegador antes de a página ser acessada. Nenhuma tentativa alternativa de acesso ou captura foi feita.

Portanto, **não foram executados testes visuais/interativos desta versão**, nem capturas novas, conferência real em monitor/notebook/celular, hover, duplo clique, rolagem e upload pelo navegador. As verificações de interface descritas acima são revisão do código e lint/build, não substituem essa etapa. Não foi feito teste de carga de produção ou medição de renderização de milhares de linhas. CSV/impressão nesta rodada receberam revisão de código e preservação dos contratos; não houve nova exportação pelo navegador.

Esses itens da etapa 9 aguardam liberação do navegador. Capturas de rodadas anteriores não comprovam a interface R3. Os servidores de QA temporários foram encerrados ao término do trabalho.
