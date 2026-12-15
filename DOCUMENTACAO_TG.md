# Especificação funcional e técnica do Cadify

## 1. Problema e objetivo

Laboratórios de prótese dentária recebem arquivos, instruções clínicas e solicitações de alteração por canais dispersos. Essa fragmentação dificulta a identificação do responsável, o acompanhamento do prazo, a recuperação do histórico e a aprovação do resultado pelo dentista.

O Cadify tem como objetivo centralizar esse processo em uma aplicação web. Cada caso é tratado como uma ordem de serviço (OS), com responsável, status, prazo, anexos e trilha de auditoria.

## 2. Delimitação do protótipo

O protótipo cobre o fluxo entre o envio do caso pelo dentista e sua aprovação ou cancelamento. Ele não executa o desenho odontológico, não substitui software CAD/CAM, não valida automaticamente o CRO e não realiza cobrança, emissão fiscal, notificação por WhatsApp ou visualização 3D no navegador.

## 3. Atores

| Ator | Responsabilidades no sistema |
|---|---|
| Dentista | Criar a OS, preencher dados clínicos, selecionar dentes e serviços, anexar arquivos, responder a uma solicitação de correção, revisar o entregável, pedir retrabalho, aprovar ou cancelar os próprios casos. |
| Operador | Visualizar somente casos atribuídos a ele, iniciar a produção, solicitar correção ao dentista e enviar o arquivo final. |
| Gestor | Visualizar todos os casos, atribuir ou reatribuir operadores, acompanhar prazos e executar ações operacionais quando necessário. Também gerencia usuários, serviços e calendário. |
| Administrador Geral | Possui as capacidades do gestor e pode criar ou administrar outros perfis administrativos. |

Na interface e no código, o termo oficial é **Operador**. “Cadista” pode ser usado na contextualização profissional, mas não deve aparecer como um perfil diferente.

## 4. Fluxo principal validado

1. O dentista autentica-se e cadastra uma OS.
2. O sistema valida o odontograma, registra a OS como `PENDENTE`, calcula o prazo e cria o primeiro evento do histórico.
3. O dentista envia um ou mais anexos clínicos.
4. O gestor atribui um operador ativo à OS.
5. O operador atribuído inicia a produção, alterando o status para `INICIADO`.
6. O operador envia um entregável e encaminha a OS para `EM_APROVACAO`.
7. O dentista responsável aprova o caso.
8. O sistema registra `FINALIZADO` e mantém todo o histórico.

Fluxo resumido:

```text
PENDENTE → INICIADO → EM_APROVACAO → FINALIZADO
```

## 5. Fluxos alternativos

### 5.1 Retrabalho solicitado pelo dentista

Em `EM_APROVACAO`, o dentista ou gestor informa um motivo e envia o caso para `RETRABALHO_OPERADOR`. O operador pode reiniciar formalmente a produção ou enviar uma nova versão. A nova entrega retorna a `EM_APROVACAO`.

### 5.2 Correção solicitada ao cliente

Em `PENDENTE`, `INICIADO` ou `RETRABALHO_OPERADOR`, o operador atribuído ou gestor pode solicitar novo escaneamento ou correção. O status passa para `RETRABALHO_CLIENTE`. O dentista edita os dados ou anexos e, ao salvar, o caso retorna a `PENDENTE`, preservando o operador atribuído.

### 5.3 Cancelamento

O dentista responsável ou gestor pode cancelar uma OS que ainda não esteja finalizada ou cancelada. O registro passa para `CANCELADO`; não há exclusão física, para preservar auditoria.

### 5.4 Concorrência

As operações enviam a versão `updated_at`. Se outro usuário tiver alterado a OS depois da leitura, a API responde com conflito HTTP 409 e exige recarregamento dos dados.

A versão é obrigatória: uma alteração sem `updated_at`, ou com valor vazio, inválido ou sem fuso horário, também recebe HTTP 409. Isso impede que chamadas feitas diretamente à API, fora da interface, ignorem o controle. As verificações seguem sempre a ordem permissão → estado → versão, e as ações críticas rodam em transação com bloqueio da linha (`select_for_update`).

### 5.5 Download dos arquivos em ZIP

A ação `download_zip` entrega num único arquivo todos os anexos da OS que o usuário pode ver, separados nas pastas `cliente/`, `equipe/` e `entregas/`. Segue a mesma regra do download individual: arquivos retirados ficam de fora, e o cliente só recebe arquivos da equipe que sejam entrega de um caso finalizado. O nome do arquivo usa apenas o número da OS, sem dados do paciente.

### 5.6 Política de senhas

Senhas definidas pela API (criação de usuário, gestão de usuários e perfil) passam pelos validadores do Django: mínimo de 8 caracteres, não constar em listas de senhas comuns, não ser só numérica e não ser semelhante ao usuário, e-mail ou nome. Uma senha recusada retorna HTTP 400 no campo `password`, e a senha anterior é mantida.

## 6. Estados e transições permitidas

| Estado atual | Ação | Responsável | Próximo estado |
|---|---|---|---|
| — | Criar OS | Dentista | `PENDENTE` |
| `PENDENTE` | Atribuir operador | Gestor/Admin | `PENDENTE` |
| `PENDENTE` | Iniciar produção | Operador atribuído/Gestor | `INICIADO` |
| `INICIADO` | Solicitar correção ao cliente | Operador atribuído/Gestor | `RETRABALHO_CLIENTE` |
| `RETRABALHO_CLIENTE` | Corrigir e reenviar | Dentista responsável/Gestor | `PENDENTE` |
| `INICIADO` | Entregar arquivo final | Operador atribuído/Gestor | `EM_APROVACAO` |
| `EM_APROVACAO` | Solicitar ajuste | Dentista responsável/Gestor | `RETRABALHO_OPERADOR` |
| `RETRABALHO_OPERADOR` | Reiniciar produção | Operador atribuído/Gestor | `INICIADO` |
| `RETRABALHO_OPERADOR` | Entregar nova versão | Operador atribuído/Gestor | `EM_APROVACAO` |
| `EM_APROVACAO` | Aprovar | Dentista responsável/Gestor | `FINALIZADO` |
| Qualquer estado não terminal | Cancelar | Dentista responsável/Gestor | `CANCELADO` |

`FINALIZADO` e `CANCELADO` são estados terminais no protótipo.

## 7. Regras de negócio essenciais

- RN01 — somente o perfil Dentista cria pedidos.
- RN02 — cada pedido pertence a um dentista.
- RN03 — o operador só visualiza pedidos atribuídos a ele.
- RN04 — o gestor deve atribuir um operador antes do início da produção.
- RN05 — uma ação só é aceita se o papel do usuário e o status atual forem compatíveis.
- RN06 — o odontograma aceita apenas dentes permanentes na numeração FDI: 11–18, 21–28, 31–38 e 41–48.
- RN07 — cada dente selecionado deve possuir ao menos um serviço.
- RN08 — o CRO é obrigatório para o perfil Dentista.
- RN09 — anexos clínicos são alteráveis somente em `PENDENTE` e `RETRABALHO_CLIENTE`.
- RN10 — anexos clínicos aceitam STL, PLY, OBJ, ZIP, PDF, JPG, JPEG e PNG; entregáveis aceitam STL, PLY, OBJ, ZIP e PDF.
- RN11 — o limite padrão de cada arquivo é 25 MB e pode ser alterado por configuração.
- RN12 — pedidos urgentes usam o prazo de urgência; pedidos normais usam uma jornada útil completa.
- RN13 — sábados e domingos não são úteis, salvo exceção cadastrada; um dia útil pode ser convertido em folga por exceção.
- RN14 — horários e datas operacionais usam `America/Sao_Paulo`.
- RN15 — toda transição relevante e inclusão/remoção de anexo gera histórico.
- RN16 — pedidos não são fisicamente excluídos; devem ser cancelados.
- RN17 — a remoção de usuário pela API é lógica: `is_active=False` e `esta_arquivado=True`.
- RN18 — serviços desativados permanecem preservados para não invalidar casos antigos.

## 8. Requisitos funcionais e rastreabilidade

| ID | Requisito | Evidência no protótipo | Estado |
|---|---|---|---|
| RF01 | Autenticar usuários | JWT em `/api/token/` e renovação automática no cliente | Implementado |
| RF02 | Manter perfil autenticado | `/api/usuarios/me/` | Implementado |
| RF03 | Cadastrar OS | `POST /api/pedidos/` e tela Novo Pedido | Implementado |
| RF04 | Registrar odontograma e serviços | Campo `elementos` validado e componente visual | Implementado |
| RF05 | Anexar arquivos clínicos | `upload_anexo` | Implementado |
| RF06 | Distribuir OS | `atribuir_operador` | Implementado |
| RF07 | Controlar produção | `iniciar_producao` e `finalizar_caso` | Implementado |
| RF08 | Aprovar ou solicitar retrabalho | `aprovar_caso` e `solicitar_retrabalho` | Implementado |
| RF09 | Solicitar correção ao dentista | `solicitar_retrabalho_cliente` | Implementado |
| RF10 | Consultar histórico | `historico` e linha do tempo em detalhes | Implementado |
| RF11 | Calcular prazo útil | `calcular_prazo_horas_uteis` | Implementado |
| RF12 | Manter calendário de exceções | `DiaExcecaoViewSet` e tela Configurações | Implementado |
| RF13 | Manter usuários | `UsuarioViewSet` e tela Usuários | Implementado |
| RF14 | Manter serviços e valores | `ServicoViewSet` e tela Serviços | Implementado |
| RF15 | Cancelar OS preservando auditoria | `cancelar_caso`; DELETE bloqueado | Implementado |
| RF16 | Visualizar STL/PLY no navegador | Sem componente Three.js | Planejado |
| RF17 | Enviar notificações externas | Sem integração de e-mail/WhatsApp | Planejado |
| RF18 | Baixar todos os anexos em ZIP | `download_zip` e botão "Baixar todos (ZIP)" nos arquivos do caso | Implementado |

## 9. Requisitos não funcionais

- RNF01 — a API exige autenticação JWT, exceto na emissão/renovação do token.
- RNF02 — autorização é validada no backend e não depende apenas da ocultação de botões.
- RNF03 — conflitos de edição são detectados por controle otimista.
- RNF04 — o frontend é responsivo e separado da API.
- RNF05 — as principais ações mantêm trilha de auditoria.
- RNF06 — URL da API, hosts, origens CORS e limite de upload são configuráveis por ambiente.
- RNF07 — dados reais exigem HTTPS, backup, armazenamento protegido e política de retenção antes de uso produtivo.

## 10. Arquitetura

O frontend React consome uma API REST Django. O Axios acrescenta o token de acesso e tenta renová-lo após HTTP 401. O backend aplica autenticação, visibilidade por perfil, regras de transição, persistência e histórico. No protótipo, o banco é SQLite e os arquivos usam armazenamento local.

Principais entidades:

- `Usuario`: identidade, papel e dados profissionais;
- `Pedido`: dados clínicos mínimos, status, prazo e responsáveis;
- `Anexo`: arquivos recebidos do dentista;
- `Historico_Pedidos`: eventos e mudanças do caso;
- `Servico`: catálogo, preço, abrangência e indicação de implante;
- `Configuracao`: expediente e prazo de urgência;
- `DiaExcecao`: feriados, folgas e dias extraordinários.

## 11. Limitações assumidas

- SQLite e armazenamento local são adequados ao protótipo, não ao ambiente produtivo multiusuário.
- Não há antivírus nem inspeção do conteúdo binário; existe validação de extensão e tamanho.
- O preço do serviço é exibido no catálogo, mas o pedido não mantém um orçamento ou total financeiro consolidado.
- Os dados clínicos são textos e JSON; uma evolução pode normalizar itens de pedido em entidades relacionais.
- Não há redefinição de senha por e-mail, MFA, visualizador 3D ou assinatura de aprovação. A política de complexidade de senha está ativa desde a R5.
- O cadastro é interno, feito pelo gestor; não há auto-cadastro público nem validação automática de CRO. O gestor confirma ou revoga manualmente o cadastro do dentista (`alternar_confirmacao`) depois de conferir o CRO.

Essas limitações devem ser apresentadas como trabalhos futuros, e não como funções já entregues.

## 12. Critérios de aceitação do protótipo

O protótipo é considerado funcional quando:

1. os servidores iniciam sem erro de configuração;
2. os três perfis operacionais autenticam-se;
3. o dentista cria um pedido válido;
4. o gestor atribui um operador;
5. somente o operador atribuído enxerga e movimenta o caso;
6. o entregável chega à aprovação;
7. o dentista aprova ou solicita retrabalho;
8. transições indevidas são rejeitadas pela API;
9. o histórico representa as ações executadas;
10. a suíte automatizada e o build do frontend passam.
