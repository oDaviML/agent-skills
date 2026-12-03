---
name: koda
description: Opera projetos, documentos, milestones, épicos, cards, artefatos Spec/Plan versionados e sessões cooperativas de agentes no Koda via MCP Streamable HTTP. Use quando o usuário pedir para trabalhar em cards do Koda, pegar a próxima tarefa pronta (get_next_ready_issue), consultar contexto de uma issue (KOD-N), assumir/atualizar/liberar uma tarefa via MCP, publicar planos/specs/walkthroughs, ou configurar o MCP do Koda.
triggers: koda, mcp koda, pegar tarefa no koda, proxima issue pronta, get_next_ready_issue, get_issue_context, claim_issue, salvar artefato no koda, criar card no koda
---

# Koda — Workflow & Operação via MCP

O **Koda** é um issue tracker pessoal AI-first com servidor MCP **Streamable HTTP** (`https://koda.davimartinslage.com.br/mcp`). Esta skill define o fluxo operacional obrigatório para agentes de IA trabalharem de forma cooperativa, segura e rastreável em projetos do Koda.

> **Nota de chamada MCP:** Nos exemplos abaixo os nomes aparecem sem prefixo (`get_next_ready_issue`, `get_issue_context`, etc.). No Google Antigravity acione via `call_mcp_tool` com `ServerName: "koda"` (ou `mcp_koda_<toolName>`); no Claude Code, Cursor ou Codex use o nome da tool registrada no servidor `koda`. Para catálogo completo de parâmetros e schemas de todas as 18 tools, leia [referencia-tools.md](./referencia-tools.md).

---

## 1. Modelo Mental e Regras de Negócio (RN-01 a RN-10)

| Conceito | Regra |
| --- | --- |
| **Hierarquia (`RN-01`)** | `Project` → `Milestone` → `Issue` / `Epic` (`isEpic: true`) → `Sub-issues` (`parentId`), além de dependências `blocks` / `blocked_by` sem ciclos. |
| **Status fixos (`RN-02`)** | `backlog`, `todo`, `in_progress`, `in_review`, `done`, `canceled`. |
| **Identificador (`RN-03`)** | `<PREFIXO>-<N>` monotônico por projeto (ex.: `KOD-12`), nunca reutilizado. |
| **Progresso (`RN-04`)** | Automático nos milestones: `Done / (Total - Canceled)`. |
| **Claim cooperativo (`RN-05`)** | Assumir uma issue já ocupada por agente ativo não-stale falha com `agent_claim_conflict`. **Nunca passe `force: true` sem autorização explícita do usuário.** |
| **Heartbeat e stale (`RN-06`)** | Sessões ficam `stale` após o timeout configurado (padrão 30 min) sem `update_agent_progress`. |
| **Artefatos versionados (`RN-07`)** | `Spec`, `Plan`, `Research`, `Walkthrough` e `Other` são entidades separadas dos comentários. Ao aprovar uma nova revisão (`approved`), a revisão anterior aprovada vira `superseded`. |
| **Fila pronta (`RN-08`)** | Uma issue só é `ready` quando está em `todo`, não tem bloqueador diferente de `done`, não está arquivada/deletada, pertence a projeto ativo e não possui agente ativo não-stale. |
| **Sem hard delete (`RN-10`)** | O servidor MCP **não** expõe exclusão definitiva. Para retirar um card de circulação use `archive_issue`. |

---

## 2. Workflow Padrão do Agente (Passo a Passo)

### Passo 1 — Descobrir trabalho
- Se o usuário indicou um card (`KOD-12`), pule para o Passo 2.
- Se não indicou projeto, liste projetos com `list_projects`.
- Para pegar a próxima tarefa priorizada pronta (`RN-08`), chame `get_next_ready_issue` (opcionalmente filtrando por `projectSlug`, `milestoneId`, `priority`, `label`).

### Passo 2 — Carregar contexto completo
- Chame `get_issue_context` com `identifier` (ex.: `KOD-12`).
- Leia **descrição, sub-issues, dependências, docs do projeto, artefatos aprovados/ativos, comentários e instruções** antes de planejar ou editar código.
- Se precisar do histórico completo de revisões de um artefato, use `list_issue_artifacts` com `includeRevisions: true`.

### Passo 3 — Assumir a issue cooperativamente (`claim_issue`)
- Chame `claim_issue` informando `issue`, `agentName` (ex.: `"Claude Code"`, `"Antigravity"`, `"Cursor"`, `"Codex"` — cria perfil automaticamente se não existir), `executionStatus: "planning"` e `currentStep`.
- Se receber `agent_claim_conflict`, **pare e informe ao usuário** quem está com a issue; só repita com `force: true` se o usuário pedir explicitamente.

### Passo 4 — Planejar e publicar `Plan` / `Spec` (quando aplicável)
- Para tarefas não triviais ou que exijam aprovação antes de codar:
  1. Publique um artefato `plan` (ou `spec`) via `save_issue_artifact` com `approvalState: "awaiting_approval"`.
  2. Atualize a sessão com `update_agent_progress` (`executionStatus: "awaiting_review"`, `currentStep: "Aguardando aprovação do plano"`). *(Isso gera evento no Inbox e pode disparar webhook Telegram/Discord).*
  3. Aguarde a aprovação humana antes de implementar, salvo instrução prévia do usuário.
- Ao iniciar a implementação:
  - Mova a issue para `in_progress` com `save_issue` (`id`, `status: "in_progress"`).
  - Atualize a sessão com `update_agent_progress` (`executionStatus: "implementing"`, `currentStep: "..."`).

### Passo 5 — Heartbeats, bloqueios e revisão
- Em tarefas longas, envie `update_agent_progress` periodicamente para manter o heartbeat ativo (`RN-06`).
- Se encontrar bloqueio real que exija decisão externa, chame `update_agent_progress` com `executionStatus: "blocked"` e descreva o motivo em `currentStep` + `save_comment`.
- Ao finalizar a implementação:
  - Registre evidências e testes num artefato `walkthrough` (`save_issue_artifact`) ou comentário (`save_comment`).
  - Atualize `gitRefs` (branch/commit/PR) e o status (`in_review` ou `done`, conforme o fluxo do projeto) via `save_issue`.
  - Libere a sessão com `release_issue` (`executionStatus: "done"`, `summary: "..."`).

---

## 3. Instalação Rápida (Skill + MCP)

### Instalar esta skill globalmente via `skills.sh`

```bash
npx skills add oDaviML/agent-skills --skill koda -g --all -y
```

### Conectar o MCP Streamable HTTP

Gere seu Bearer token em **Configurações → API Tokens & MCP** no Koda (`https://koda.davimartinslage.com.br/settings?tab=tokens`):

- **Claude Code:**
  ```bash
  claude mcp add --scope user --transport http koda \
    https://koda.davimartinslage.com.br/mcp \
    --header "Authorization: Bearer $KODA_API_TOKEN"
  ```
- **Google Antigravity** (`~/.gemini/config/mcp_config.json`):
  ```json
  {
    "mcpServers": {
      "koda": {
        "serverUrl": "https://koda.davimartinslage.com.br/mcp",
        "headers": {
          "Authorization": "Bearer kd_SEU_TOKEN"
        }
      }
    }
  }
  ```
- **Cursor** (`~/.cursor/mcp.json`):
  ```json
  {
    "mcpServers": {
      "koda": {
        "url": "https://koda.davimartinslage.com.br/mcp",
        "headers": {
          "Authorization": "Bearer kd_SEU_TOKEN"
        }
      }
    }
  }
  ```
- **OpenAI Codex** (`~/.codex/config.toml`):
  ```toml
  [mcp_servers.koda]
  url = "https://koda.davimartinslage.com.br/mcp"
  http_headers = { "Authorization" = "Bearer kd_SEU_TOKEN" }
  ```

Para validar a instalação, chame `list_projects`.
