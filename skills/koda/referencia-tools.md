# Referência Completa das 18 Tools MCP do Koda

Todas as tools aceitam `agentName` opcional (string 1–120 chars) para rastreabilidade em logs de auditoria. Erros estruturados retornam `isError: true` com `{ "error": { "code": "...", "message": "..." } }`.

## 1. Descoberta e Leitura (`readOnlyHint: true`)

| Tool | Parâmetros Principais | O que faz |
| --- | --- | --- |
| `list_projects` | `includeArchived?` | Lista projetos em ordem de criação. |
| `list_project_docs` | `project` (UUID ou slug) | Lista docs Markdown de um projeto. |
| `list_milestones` | `project`, `includeArchived?` | Lista milestones com progresso automático (`RN-04`). |
| `list_issues` | `project`, `status?`, `priority?`, `labelId?`, `label?`, `milestoneId?`, `agent?`, `isEpic?`, `parentId?` (`UUID \| "null"`), `includeArchived?`, `ready?`, `limit?` (1–200), `offset?` | Lista issues com filtros combináveis e filtro `ready: true` (`RN-08`). |
| `get_next_ready_issue` | `projectId?`, `projectSlug?`, `milestoneId?`, `priority?`, `label?`, `limit?` (1–100, default 10) | Retorna a issue pronta de maior prioridade + lista ordenada por milestone e prioridade (`RN-08`). |
| `get_issue_context` | `identifier` (UUID ou `PRJ-N`) | Agrega issue, sub-issues, dependências, docs do projeto, artefatos, sessões (`activeAgentSession`, `activeReviewerSession`, `activeAgentSessions`), `warnings?` de consistência e Markdown pronto para prompt. |
| `list_issue_artifacts` | `issue`, `artifactId?`, `includeRevisions?` (default `true`) | Lista artefatos versionados (`spec`, `plan`, `research`, `walkthrough`, `other`) e suas revisões. |

## 2. Escrita em Projetos, Docs e Milestones

| Tool | Parâmetros Principais | O que faz |
| --- | --- | --- |
| `save_project` | `id?` (UUID ou slug para atualizar), `name?`, `prefix?` (2–5 letras maiúsculas, obrigatório na criação), `slug?`, `description?` (até 2000 chars), `color?` (`#RRGGBB`) | Cria projeto quando `id` é omitido, ou atualiza por `id`/slug. |
| `save_project_doc` | `project`, `id?`, `title?` (até 200 chars), `slug?`, `content?`, `sortOrder?` | Cria doc Markdown quando `id` é omitido, ou atualiza doc existente. |
| `save_milestone` | `project`, `id?`, `name?` (até 120 chars), `description?` (até 2000 chars), `targetDate?` (ISO 8601 UTC completo, ex. `2026-12-01T00:00:00Z`), `sortOrder?` | Cria ou atualiza milestone de um projeto. |

## 3. Issues, Dependências e Arquivamento (`RN-10`)

| Tool | Parâmetros Principais | O que faz |
| --- | --- | --- |
| `save_issue` | `id?` (UUID ou `PRJ-N` para atualizar), `project?` (obrigatório ao criar), `title?` (1–300 chars), `description?` (Markdown até 100k chars), `status?`, `priority?` (`urgent\|high\|medium\|low\|none`), `estimate?` (int 0–10000 \| null), `isEpic?`, `parentId?`, `milestoneId?`, `labelIds?`, `gitRefs?`, `externalId?`, `sortOrder?` | Cria issue (`PRJ-N` monotônico `RN-03`) quando `id` é omitido, ou atualiza campos existentes. |
| `save_issue_dependency` | `issue`, `targetIdentifier`, `type?` (`blocks` \| `blocked_by`), `action` (`add` \| `remove`, default `add`) | Adiciona ou remove dependência entre issues impedindo ciclos. |
| `archive_issue` | `issue` (UUID ou `PRJ-N`) | Arquiva a issue removendo-a das listas ativas sem excluir definitivamente (`RN-10`). |

## 4. Artefatos Versionados e Comentários

| Tool | Parâmetros Principais | O que faz |
| --- | --- | --- |
| `save_issue_artifact` | `issue?` (obrigatório ao criar), `artifactId?`, `type?` (`spec\|plan\|research\|walkthrough\|other`), `title?`, `content?`, `summary?`, `approvalState?` (`draft\|awaiting_approval\|approved\|superseded`), `createdByAgentId?` | Sem `artifactId`: cria artefato. Com `artifactId` + `content`: publica nova revisão. Com `artifactId` sem `content`: altera `approvalState` (`RN-07`). |
| `save_comment` | `issue`, `commentId?`, `body`, `kind?` (`general\|review_handoff\|review\|fix\|approval\|deviation\|delivery`), `authorType?` (`agent\|human`, default `agent`), `agentProfileId?`, `agentName?`, `externalId?` | Cria comentário atribuído a agente (auto-criando perfil por `agentName` se necessário) ou humano, ou edita comentário existente. |

## 5. Sessão Cooperativa de Agentes (`RN-05`, `RN-06`)

| Tool | Parâmetros Principais | O que faz |
| --- | --- | --- |
| `claim_issue` | `issue`, `agentProfileId?`, `agentSlug?`, `agentName?`, `role?` (`executor\|reviewer`, default `executor`), `executionStatus?` (`planning\|awaiting_plan_approval\|implementing\|awaiting_code_review\|in_code_review\|addressing_feedback\|awaiting_review\|blocked\|done`), `reviewRound?` (int `0..999`), `currentStep?`, `force?` | Assume a issue cooperativamente para o papel indicado. Permite 1 `executor` + 1 `reviewer` ativos simultâneos; conflito no mesmo papel retorna `agent_claim_conflict` sem `force: true`. |
| `update_agent_progress` | `issue`, `agentProfileId?`, `agentSlug?`, `agentName?`, `role?` (`executor\|reviewer`), `executionStatus?`, `reviewRound?`, `currentStep?`, `summary?` | Envia heartbeat (`RN-06`), atualiza etapa/rodada/status de execução (auto-incrementa `reviewRound` ao voltar de `addressing_feedback` para `in_code_review`) e retorna `warnings?` se houver inconsistência. |
| `release_issue` | `issue`, `agentProfileId?`, `agentSlug?`, `agentName?`, `role?` (`executor\|reviewer`), `executionStatus?` (default `done`), `reviewRound?`, `currentStep?`, `summary?` | Encerra a sessão ativa do agente/papel ao concluir ou pausar o trabalho. |
