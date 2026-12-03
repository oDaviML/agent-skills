# Entrega: documentação, projeto e cards no Koda

Esta fase começa **só depois** que o usuário aprovou com um "sim" explícito o **resumo completo de todas as decisões** apresentado no fim da entrevista (ver o final de `SKILL.md`). Se esse resumo ainda não foi mostrado e aprovado nesta sessão, pare e faça isso primeiro — nem arquivos de documentação nem o Koda são tocados antes. Ela tem três etapas, cada uma com um ponto de confirmação: (A) documentação local, (B) backlog em rascunho, (C) publicação no Koda. Nada é escrito no Koda antes de o usuário aprovar o rascunho da etapa B.

Diretório de saída: o mesmo de `decisoes.md` (`<workspace>/docs/produto/<slug>/` se houver projeto aberto, `~/.gemini/antigravity/scratch/produtos/<slug>/` no Antigravity sem workspace, ou `~/.kiro/crew/workspace/produtos/<slug>/` no Kiro). Abaixo ele é chamado de `<dir>`.

> **Nota sobre ferramentas MCP do Koda:** nos exemplos abaixo os nomes são referenciados sem prefixo (`list_projects`, `save_project`, `save_project_doc`, `save_milestone`, `save_issue`, `save_issue_dependency`, `get_issue_context`, etc.). No Google Antigravity, acione-as via `call_mcp_tool` com `ServerName: "koda"` (lendo o schema em `<appDataDir>/mcp/koda/<toolName>.json` quando necessário) ou via ferramentas nativas `mcp_koda_<toolName>`; no Claude Code / Kiro / Cursor / Codex, use o nome registrado pelo servidor MCP do Koda ativo. A configuração do cliente e a lista completa das 18 tools estão em `docs/mcp-compatibility.md` no repositório do Koda.
>
> **Diferenças em relação ao Linear:** o Koda **não** tem times, ciclos, labels via MCP nem exclusão definitiva. Os cards são publicados sem labels por padrão (o usuário pode aplicá-las depois na UI); status, prioridade, estimativa, milestone, épico e dependências são definidos diretamente nas tools. Exclusão permanente só existe na UI humana (`/archive`); para desfazer algo use `archive_issue` (RN-10).

## Pré-requisito: conectar o MCP do Koda

1. No Koda, crie um token em **Configurações → API Tokens & MCP** (o segredo aparece uma única vez).
2. Configure o cliente MCP conforme `docs/mcp-compatibility.md` no repositório do Koda: Claude Code, Cursor, Antigravity ou Codex.
3. Confirme a conexão chamando `list_projects`. Se o MCP do Koda não estiver disponível (tools ausentes ou erro depois de duas tentativas), diga isso em uma linha, gere o backlog local e pare antes da etapa C.

## A. Documentação local

Gere, preenchendo só com o que foi decidido (o que ficou como "decidir depois" vai para riscos/questões em aberto, nunca é inventado):

1. `<dir>/especificacao.md`, a partir de [template/especificacao.md](./template/especificacao.md). É o documento mestre: todas as seções, com IDs estáveis (UC-, RF-, RNF-, RN-, T-).
2. `<dir>/adr/ADR-NN-<slug>.md`: um ADR para cada decisão de arquitetura/stack que teve alternativas discutidas na entrevista. Formato curto:
   ```
   # ADR-NN — <decisão>
   - Status: aceito · Data: <data> · Rodada: <N>
   ## Contexto
   <requisitos e restrições que motivaram a decisão, com IDs RNF/RF>
   ## Decisão
   <o que foi escolhido>
   ## Alternativas consideradas
   - <alternativa>: <por que foi descartada>
   ## Consequências
   <o que fica mais fácil, o que fica mais difícil, riscos>
   ```
3. `<dir>/README.md`: índice de uma tela com a visão em uma linha, links para os arquivos acima e para o projeto no Koda (preenchido na etapa C).

Mostre os caminhos absolutos e siga para B sem nova confirmação: o resumo já foi aprovado e os arquivos são locais e reversíveis.

## B. Backlog em rascunho

### B1. Perguntas de configuração (uma rodada no formato normal da skill: contexto no chat + cartão `ask_question`, até 4 perguntas por cartão; se houver mais, faça duas rodadas)

Antes da rodada, levante os fatos você mesmo pelo MCP do Koda (somente leitura): `list_projects` (para detectar um projeto que já exista com nome parecido), `list_milestones` do projeto candidato, `list_issues` (para ver o padrão de status/prioridade já usado) e `list_project_docs`. Use esses fatos como as **opções** do cartão (ex.: um projeto existente como opção de reaproveitamento). Depois pergunte só o que esses fatos não respondem, com recomendação:

- Projeto novo ou reaproveitar um existente com nome parecido.
- Prefixo do projeto novo: 2 a 5 letras maiúsculas (ex.: `KOD`), usado em `<PREFIXO>-N`.
- Granularidade: épicos por **módulo/área funcional** com sub-issues por **fatia vertical** (recomendação padrão), ou épicos por fase do plano de entrega.
- Estimativas: usar ou não; escala numérica (ex.: 1/2/3/5/8) se o usuário usa pontos.
- Milestones: um por fase da seção 17 da especificação (recomendado).
- Status inicial dos cards: `backlog` (recomendado) ou `todo` (entra na fila de trabalho pronta para agentes).
- Prioridade: mapeamento para `urgent`, `high`, `medium`, `low` ou `none` (ver C1).

Se o projeto existente já tiver docs/milestones, pergunte se eles devem ser atualizados ou preservados; nunca sobrescreva conteúdo existente sem confirmação.

### B2. Quebra em cards

Derive o backlog da especificação, nesta ordem:

1. **Fundação** (épico próprio): repositório, ambientes, CI/CD, infra, autenticação base, observabilidade, design system — tudo que a seção 11 e os RNFs exigem antes das funcionalidades.
2. **Funcionalidades**: um épico por módulo/área (ou por fase, conforme B1). Cada sub-issue é uma **fatia vertical** entregável e testável sozinha (UI + API + dados de um comportamento), dimensionada para no máximo ~2 dias de trabalho. Se um card não cabe nisso, quebre-o.
3. **Requisitos transversais**: RNFs que não cabem dentro de uma funcionalidade (ex.: teste de carga, auditoria LGPD) viram cards próprios.
4. **Lançamento**: analytics, onboarding, documentação de usuário, checklist de go-live.

Regras de cobertura (verifique antes de mostrar o rascunho):
- Todo RF de prioridade Must está em pelo menos um card; todo card cita ao menos um UC/RF/RNF/T.
- Toda tela T-NN está coberta por algum card.
- Todo RNF está em um card próprio ou nos critérios de aceite de outros cards.
- Nenhum card tem conteúdo que não esteja na especificação. Se faltar informação para um card, ela volta como pergunta, não como suposição.

Escreva cada card com [template/card-linear.md](./template/card-linear.md) (o formato de épico/tarefa serve para o Koda; troque apenas as referências de identificador). Use IDs locais (`EP-01`, `CD-001`) para pai e dependências; eles viram identificadores `PREFIXO-N` e UUIDs na etapa C.

Salve tudo em `<dir>/backlog.md`: primeiro uma tabela-resumo (ID local · título · tipo · épico · milestone · prioridade · estimativa · bloqueado por · requisitos cobertos), depois a matriz de cobertura RF → cards, depois os cards completos.

### B3. Confirmação

Mostre ao usuário a tabela-resumo, a contagem (épicos, cards, docs e milestones a criar) e o caminho de `backlog.md`, e peça a aprovação com `ask_question`: `header` `Publicar no Koda`, opções `Sim, pode publicar` · `Quero ajustar o backlog` · `Não publicar agora`, com a `question` lembrando que o campo de texto aceita ajustes direto. Aceite ajustes ("junta CD-004 e CD-005", "tira o épico de lançamento") e reapresente com um novo cartão. **Não publique sem um "sim" explícito.**

## C. Publicação no Koda

### C0. Registro de idempotência

Mantenha `<dir>/koda.md`: uma tabela `ID local → tipo → UUID/identificador Koda → URL`, atualizada **logo após cada criação** (não no fim). Antes de criar qualquer coisa, leia esse arquivo e pule o que já tem identificador. Isso permite retomar uma publicação interrompida sem duplicar nada. Se um ID local já existir no Koda, atualize com o `id` correspondente (`save_project` aceita `id`/slug; `save_project_doc`, `save_milestone` e `save_issue` aceitam `id`) em vez de criar outro.

### C1. Ordem de criação

1. **Projeto** (`save_project`): `name` = nome do produto; `prefix` = prefixo de 2 a 5 letras maiúsculas; `description` = resumo curto com visão e problema, no máximo 1500 caracteres (a tool aceita no máximo 2000; acima disso a criação falha com `invalid_request`). O detalhamento completo (personas, escopo do MVP, fora do escopo e links para os documentos) vai nos docs criados no passo seguinte, não em `description`. O retorno traz `{ project: { id, slug, ... } }`; registre em `koda.md`. Se o projeto já existir, atualize pelo slug em vez de criar outro.
2. **Documentos** (`save_project_doc` com `project` = slug): um por grupo, copiado da especificação, para que o time leia no Koda sem abrir arquivos locais:
   - "Visão, personas e escopo" (seções 1–4 e 6)
   - "Casos de uso e regras de negócio" (5 e 7)
   - "Requisitos funcionais e não funcionais" (8 e 9)
   - "Dados, arquitetura e stack" (10 e 11, mais um resumo dos ADRs)
   - "Design e telas" (12–14), se houver interface
   - "Operação, riscos e plano de entrega" (15–17)
3. **Milestones** (`save_milestone` com `project`): um por fase da seção 17, com o critério de aceite da fase em `description` e `targetDate` (timestamp ISO 8601 completo em UTC, ex.: `2026-12-01T00:00:00Z`) se houver. Registre o `milestone.id` (UUID), que será usado em `save_issue.milestoneId`.
4. **Épicos** (`save_issue`): `project` = slug/ID do projeto, `title`, `description` (template de épico), `isEpic: true`, `status: "backlog"`, `priority`, `milestoneId`. O retorno traz `{ issue: { id, identifier } }`; registre ambos. O `id` (UUID) é obrigatório em `parentId`.
5. **Cards** (`save_issue`), em ordem topológica de dependências, para que todo bloqueador já exista: `project`, `title`, `description` (template de tarefa), `parentId` = UUID do épico, `milestoneId`, `status` (padrão `backlog`), `priority`, `estimate` (número, só se o usuário usa estimativas), `gitRefs` se o card já tiver branch/PR. Registre o `identifier` (`PREFIXO-N`) de cada card em `koda.md`.
6. **Dependências** (`save_issue_dependency`), numa segunda passada, com `action: "add"`: para um card bloqueado por outro, use `issue` = identificador do card bloqueado, `targetIdentifier` = identificador do bloqueador e `type: "blocked_by"`. Para remover, repita com `action: "remove"`. O Koda impede ciclos; se houver ciclo, crie sem a relação e aplique as arestas possíveis depois, listando o conflito no relatório.
7. **Atualizar referências locais**: depois de criar os cards, substitua no `backlog.md` e no `README.md` os IDs locais pelos identificadores Koda (ex.: `CD-007 → KOD-42`).

Mapeamentos:
- **Status do Koda:** `backlog`, `todo`, `in_progress`, `in_review`, `done`, `canceled`. Use `backlog` para o rascunho publicado; `todo` apenas quando o usuário quiser que os agentes comecem a pegar os cards.
- **Prioridade do Koda:** `urgent`, `high`, `medium`, `low`, `none`. Equivalência com o Linear: 1 Urgente → `urgent`; 2 Alta → `high`; 3 Média → `medium`; 4 Baixa → `low`; sem prioridade → `none`.
- **Labels:** não há tool MCP de labels no Koda. Não invente `labelIds`; se o usuário quiser labels, informe que elas são aplicadas na UI após a publicação.
- **Descrição:** Markdown com quebras de linha literais, sem escapar caracteres.

Regras de erro: em falha de uma criação, registre em `koda.md` com status `erro`, continue com o que não depende dela e liste as falhas no fim. Não tente a mesma chamada mais de duas vezes. Se um card foi criado errado, use `save_issue` com `id` para corrigir ou `archive_issue` para retirá-lo de circulação; **nunca** espere uma tool de delete (RN-10).

### C2. Verificação

- `list_projects` e `list_project_docs` com `project` para confirmar que projeto e docs existem.
- `list_milestones` com `project` para conferir a contagem e os nomes.
- `list_issues` com `project` (e `isEpic: true` para épicos; `parentId` do épico para sub-issues), paginando com `limit`/`offset` até o fim, e compare a contagem e os títulos com `backlog.md`.
- Abra por amostragem 2 cards com `get_issue_context` e confira pai, milestone, dependências e artefatos.
- `list_issues` com `ready: true` para conferir que apenas cards realmente prontos aparecem.

### C3. Relatório final

Informe: URL do projeto em `https://koda.davimartinslage.com.br/projects/<slug>/issues`, contagem do que foi criado (documentos, milestones, épicos, cards, dependências), falhas se houver, e os caminhos absolutos de `especificacao.md`, `backlog.md`, `koda.md` e da pasta `adr/`. Para executar os cards depois da publicação, use a skill `koda` (`npx skills add oDaviML/agent-skills --skill koda -g --all -y`). Não comece a implementar o produto nem a criar o repositório de código a menos que o usuário peça.
