# Botão de notificações

O bloco de avisos foi substituído por sino de 42 px no cabeçalho do Início e do Painel. O contador aparece somente quando há avisos não lidos; acima de 99 mostra 99+. A lista é suspensa e não desloca a fila. Mantidos leitura, navegação, atualização, paginação e acesso às preferências.

Fechamento pelo botão, clique fora ou Esc; Esc devolve o foco ao sino. Verificação real em API/banco isolados: abertura, fechamento, leitura atualizando o contador e botão nas duas telas. Notebook e celular conferidos; em viewport 390, documento/clientWidth 382, sem excesso horizontal e lista dentro da tela.

Lint e build aprovados. Nenhuma alteração de backend ou migração. Capturas nesta pasta: botão fechado no desktop, lista aberta no desktop/celular e botão no Início móvel. Os registros anteriores mostram o layout histórico, substituído por esta alteração.
