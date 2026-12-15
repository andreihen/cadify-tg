# Cadify R5 — integridade das alterações e política de senhas

Data: 14/12/2026. Rodada de reforço de segurança da API, identificada durante a redação do Capítulo 5 do TG. Não há mudança visual nas telas, exceto a mensagem de erro mais clara no cadastro de usuários.

## Alterações

1. **Versão obrigatória (controle de concorrência).** Antes, `check_concurrency` só comparava `updated_at` quando ele era enviado. Uma chamada feita diretamente à API, sem esse campo, alterava a ordem de serviço sem nenhuma verificação. Agora a versão é obrigatória em toda alteração: requisições sem versão, com versão vazia, inválida ou sem fuso horário recebem **HTTP 409**.
   - Vale para a edição do pedido (`PATCH /api/pedidos/{id}/`) e para todas as ações de transição: atribuir operador, iniciar, finalizar, aprovar, retrabalho, atender solicitação, urgência e cancelamento. A atribuição em lote, as interações e os arquivos já exigiam a versão.
   - Na edição do pedido, a verificação de estado passou a vir antes da verificação de versão, na mesma ordem das transições (permissão → estado → versão). Assim, editar um pedido cancelado continua retornando 403.
   - O frontend já enviava a versão em todas as ações; nada muda para o usuário.
2. **Política de senhas.** `AUTH_PASSWORD_VALIDATORS` estava vazio. Foram ativados os quatro validadores padrão do Django:
   - mínimo de 8 caracteres;
   - recusa de senhas comuns;
   - recusa de senhas só com números;
   - recusa de senhas semelhantes ao usuário, ao e-mail ou ao nome.

   O `UsuarioSerializer` aplica esses validadores ao criar um usuário e ao trocar a senha (pela gestão de usuários ou pelo perfil). Uma senha fraca retorna **HTTP 400** no campo `password`, com as mensagens do Django em português, e a senha anterior é mantida. Editar o perfil sem informar senha não exige validação.
3. **Mensagem na tela de usuários.** O cadastro e a edição de usuários passam a mostrar o motivo exato da recusa retornado pela API (por exemplo, a regra de senha não atendida), em vez de "Erro ao salvar usuário."

Usuários criados por scripts (`create_test_users.py`, `populate_data.py`) e pelo `createsuperuser` com `create_user` não passam pelo serializer e não são afetados.

## Arquivos alterados

| Arquivo | Alteração |
|---|---|
| `src/pedidos/api_views.py` | `check_concurrency` exige a versão; ordem das verificações em `perform_update` |
| `src/core/settings.py` | `AUTH_PASSWORD_VALIDATORS` ativado |
| `src/pedidos/serializers.py` | `UsuarioSerializer._validar_senha` com `validate_password` |
| `frontend/src/views/Usuarios.tsx` | Mensagem de erro com `apiError` |
| `src/pedidos/test_seguranca.py` | 8 testes novos |

## Verificação

**103 testes aprovados** (95 anteriores e 8 novos em `test_seguranca.py`):

- transição sem versão é recusada e não altera o pedido;
- versão vazia, inválida ou sem fuso é recusada;
- transição com a versão atual é aceita;
- edição do pedido sem versão é recusada e não altera os dados;
- senhas fracas (curta, só números, comum e semelhante ao usuário) são recusadas na criação;
- senha forte é aceita;
- troca para senha fraca é recusada e mantém a senha anterior;
- edição do perfil sem senha continua permitida.

Também aprovados: `manage.py check`, `npm run lint` (sem avisos), `tsc -b` e `npm run build`.

```powershell
.\venv\Scripts\python.exe src\manage.py test pedidos
```

## Reflexo no TG

O texto do TG foi atualizado: RNF001 cita a política de senhas, a seção 5.4 explica que a versão é obrigatória, a contagem de testes passou para 103 e a "ativação das regras de complexidade de senha" saiu dos requisitos para comercialização e dos trabalhos futuros.

## Integração com o `main` remoto (15/12/2026)

O `main` do GitHub e o histórico local não tinham commit em comum, por causa da recuperação de histórico feita em 30/09/2026. O `main` remoto (31/08 a 02/09/2026) é anterior a todo o trabalho deste branch. O merge registrou os 4 commits remotos no histórico mantendo o código atual (estratégia `ours`). Cada um foi avaliado:

| Commit remoto | Decisão |
|---|---|
| `2c9fbdf` dashboard com filtros compactos | Já reescrito nas rodadas R2–R4. |
| `9686779` fluxo do operador | Não adotado: tolerância de 5 segundos na concorrência, erros de versão ignorados, operadores vendo casos de outros operadores e autoatribuição ao iniciar contrariam as regras atuais (versão obrigatória e atribuição centralizada). |
| `2a0f371` remove rascunhos `.txt` | Não adotado: os rascunhos continuaram em uso depois. |
| `7e11492` download em ZIP, histórico e confirmação de CRO | ZIP e confirmação **portados e adaptados**; o histórico já existia como ação própria. |

### Funções portadas

1. **Download em ZIP** (`GET /api/pedidos/{id}/download_zip/`, em `production.py`): reúne os anexos visíveis nas pastas `cliente/`, `equipe/` e `entregas/`.
   - A versão original incluía todos os arquivos. A portada usa a mesma regra do download individual, extraída para a função `arquivo_visivel`: arquivos retirados ficam de fora, e o cliente só recebe arquivos da equipe que sejam entrega de um caso finalizado.
   - O nome do ZIP usa só o número da OS, em vez do nome do paciente.
   - O arquivo é montado em disco temporário, e não inteiro na memória.
   - Responde 404 quando não há arquivo visível.
   - Na tela, os arquivos do caso ganharam o botão **Baixar todos (ZIP)** quando há mais de um arquivo.
2. **Confirmação de cadastro** (`POST /api/usuarios/{id}/alternar_confirmacao/`): só o gestor pode usar, e um gestor comum não altera um administrador geral. Na gestão de usuários, as linhas de dentista mostram **CRO confirmado/pendente** e o botão **Confirmar CRO / Revogar CRO**.

### Verificação

**110 testes aprovados**: os 103 anteriores e 7 novos em `test_portados.py`.

- **ZIP:** pastas corretas para a equipe; o cliente só recebe a entrega depois de finalizado; outro cliente recebe 404; sem arquivo visível também retorna 404.
- **Confirmação:** o gestor alterna; o dentista não confirma o próprio cadastro; o gestor não altera um administrador geral.

Também aprovados: `check`, `makemigrations --check` (sem migrações novas), lint e build. Conferido na tela, com dados fictícios: o botão de ZIP baixa um arquivo válido com as pastas esperadas, e a confirmação de CRO alterna na lista de usuários, sem erros no console.
