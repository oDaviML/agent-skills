---
name: koda
description: Opera projetos, documentos, milestones, épicos, cards, artefatos Spec/Plan versionados e sessões cooperativas de agentes no Koda via MCP Streamable HTTP. Use quando o usuário pedir para trabalhar em cards do Koda, pegar a próxima tarefa pronta (get_next_ready_issue), consultar contexto de uma issue (KOD-N), assumir/atualizar/liberar uma tarefa via MCP, publicar planos/specs/walkthroughs, ou configurar o MCP do Koda.
triggers: koda, mcp koda, pegar tarefa no koda, proxima issue pronta, get_next_ready_issue, get_issue_context, claim_issue, salvar artefato no koda, criar card no koda
---

# Koda — Workflow & Operação Obrigatória via MCP

O **Koda** é um issue tracker pessoal AI-first com servidor MCP **Streamable HTTP** (`https://koda.davimartinslage.com.br/mcp`). Esta skill define o protocolo **obrigatório** para agentes de IA (orquestradores, executores e revisores) trabalharem com visibilidade ao vivo, rastreabilidade completa e histórico auditável no Koda.

> **Nota de chamada MCP:** Nos exemplos abaixo os nomes aparecem sem prefixo (`get_next_ready_issue`, `get_issue_context`, etc.). No Google Antigravity acione via `call_mcp_tool` com `ServerName: "koda"` (ou `mcp_koda_<toolName>`); no Claude Code, Cursor ou Codex use o nome da tool registrada no servidor `koda`. Para catálogo completo de parâmetros e schemas das 18 tools, leia [referencia-tools.md](./referencia-tools.md).

---

## 1. Modelo Mental e Regras de Negócio (`RN-01` a `RN-10`)

| Conceito | Regra |
| --- | --- |
| **Hierarquia (`RN-01`)** | `Project` → `Milestone` → `Issue` / `Epic` (`isEpic: true`) → `Sub-issues` (`parentId`), além de dependências `blocks` / `blocked_by` sem ciclos. |
| **Status fixos (`RN-02`)** | `backlog`, `todo`, `in_progress`, `in_review`, `done`, `canceled`. |
| **Identificador (`RN-03`)** | `<PREFIXO>-<N>` monotônico por projeto (ex.: `KOD-42`), nunca reutilizado. |
| **Progresso (`RN-04`)** | Automático nos milestones: `Done / (Total - Canceled)`. |
| **Claim cooperativo (`RN-05`)** | Cada papel (`executor` e `reviewer`) admite 1 sessão ativa por issue. Assumir um papel já ocupado por agente ativo falha com `agent_claim_conflict`. **NUNCA passe `force: true` sem autorização explícita do usuário.** Um `reviewer` DEVE usar `role: "reviewer"` para atuar sem conflitar com o `executor`. |
| **Heartbeat e stale (`RN-06`)** | Sessões ficam `stale` após 30 min (configurável) sem `update_agent_progress`. |
| **Artefatos versionados (`RN-07`)** | `Spec`, `Plan`, `Research`, `Walkthrough` e `Other` são entidades separadas dos comentários. Ao aprovar nova revisão (`approved`), a revisão anterior aprovada vira `superseded`. |
| **Fila pronta (`RN-08`)** | Uma issue só é `ready` quando está em `todo`, sem bloqueador diferente de `done`, não arquivada/deletada, em projeto ativo e sem sessão ativa não-stale. |
| **Sem hard delete (`RN-10`)** | O servidor MCP **NUNCA** faz exclusão definitiva. Use `archive_issue` quando necessário retirar um card de circulação. |

---

## 2. Estados de Execução e Papéis de Sessão

| `executionStatus` | Quando usar |
| --- | --- |
| `planning` | Lendo contexto, analisando codebase e escrevendo `Spec`/`Plan`. |
| `awaiting_plan_approval` | Plano publicado com `approvalState: "awaiting_approval"`, aguardando aprovação humana. *(Alias legado `awaiting_review` ainda é aceito pelo servidor, mas novos agentes DEVEM usar `awaiting_plan_approval` ou `awaiting_code_review`.)* |
| `implementing` | Escrevendo código, testes e validando implementação inicial. |
| `awaiting_code_review` | Diff pronto aguardando um revisor (humano ou agente) iniciar a revisão. |
| `in_code_review` | Diff sendo ativamente analisado pelo revisor na rodada `reviewRound` (`>= 1`). |
| `addressing_feedback` | Executor aplicando correções apontadas na revisão da rodada atual. |
| `blocked` | Bloqueio real que impede progresso sem decisão externa ou credencial. |
| `done` | Trabalho concluído ao liberar a sessão via `release_issue`. |

Papéis (`role`) em `claim_issue`, `update_agent_progress` e `release_issue`:
- `executor` (default): implementa o card, move status da issue e mantém a sessão principal.
- `reviewer`: analisa diff/testes em paralelo ao executor sem roubar o claim (`role: "reviewer"`, `reviewRound: N`).

---

## 3. Tabela de Transições Obrigatórias

Todo agente **DEVE** executar exatamente as chamadas abaixo ao ocorrer cada evento. **NUNCA** pule uma transição nem deixe para atualizar tudo apenas no final.

| Evento | Chamada obrigatória |
| --- | --- |
| Começou a trabalhar | `claim_issue` (`role: "executor"`, `executionStatus: "planning"`, `currentStep` descritivo) |
| Plano publicado | `save_issue_artifact` (`type: "plan"`, `approvalState: "awaiting_approval"`) + `update_agent_progress` (`executionStatus: "awaiting_plan_approval"`, `currentStep`) |
| Começou a codar | `save_issue` (`status: "in_progress"`) + `update_agent_progress` (`executionStatus: "implementing"`, `currentStep`) |
| Entregou para revisão | `update_agent_progress` (`executionStatus: "in_code_review"`, `reviewRound: N`, `currentStep`) + `save_comment` (`kind: "review_handoff"`, cabeçalho **Entrega para revisão**) |
| Revisor iniciou/terminou a rodada | *(Opcional ao iniciar: `claim_issue` com `role: "reviewer"`, `executionStatus: "in_code_review"`, `reviewRound: N`, `agentName: "<Modelo> (revisor)"`)* + `save_comment` (`kind: "review"`, cabeçalho **Revisão N — Veredito: ...**) |
| Recebeu feedback (`MUDANÇAS NECESSÁRIAS`) | `update_agent_progress` (`role: "executor"`, `executionStatus: "addressing_feedback"`, `reviewRound: N`, `currentStep`) |
| Terminou as correções | `save_comment` (`kind: "fix"`, cabeçalho **Correções da revisão N**) + `update_agent_progress` (`executionStatus: "in_code_review"`, `reviewRound: N + 1`, `currentStep`) |
| Revisão aprovada | `save_comment` (`kind: "approval"`, cabeçalho **Aprovado (revisão N)**) + `release_issue` (`role: "reviewer"`, `executionStatus: "done"`) se houver sessão de revisor |
| Travou | `update_agent_progress` (`executionStatus: "blocked"`, `currentStep`) + `save_comment` com o motivo e o que falta para destravar |
| Desviou do plano aprovado | `save_comment` (`kind: "deviation"`, cabeçalho **Desvio do plano**) **antes** de seguir com a mudança |
| Terminou | `save_issue_artifact` (`type: "walkthrough"`) + `save_issue` (`gitRefs`, `status: "in_review"` ou `"done"`) + `save_comment` (`kind: "delivery"`, cabeçalho **Entrega**) + `release_issue` (`executionStatus: "done"`, `summary`) |

---

## 4. Regras de Disciplina Contínua

### 4.1 Heartbeat numérico (`<= 10 min`)
- Você **DEVE** chamar `update_agent_progress` a cada mudança relevante de passo ou fase.
- Em tarefas longas (testes extensos, refactors grandes, depuração), você **DEVE** enviar `update_agent_progress` no máximo a cada **10 minutos**. O timeout de `stale` do servidor é **30 minutos**.
- Se receber `warnings` na resposta de `update_agent_progress` ou `get_issue_context`, **DEVE** corrigir a inconsistência apontada imediatamente (ex.: status da issue ainda em `todo`, `reviewRound` zerado ou comentário faltante).

### 4.2 `currentStep` sempre descritivo
- `currentStep` **DEVE** ser uma frase curta informando **ação + alvo atual** (ex.: `"Criando migration 0003 para agent_session_role"`, `"Corrigindo tratamento de conflito em agent-session-claim-tx.ts"`).
- **NUNCA** use textos genéricos ou vazios de contexto como `"trabalhando..."`, `"em andamento"`, `"implementando"` ou `"processando"`.

### 4.3 Verificação de aprovação do plano (`KOD-41`)
- Enquanto o plano estiver em `awaiting_plan_approval`, você **NUNCA** deve iniciar código sem aprovação (salvo autorização prévia explícita do usuário).
- Para detectar aprovação/rejeição pela UI sem depender apenas de aviso manual no chat, consulte `list_issue_artifacts` (`includeRevisions: false`) periodicamente (ou antes de continuar em retomadas).

### 4.4 Orquestração multi-agente (orquestrador, executor e revisor)
- **Orquestrador / Executor principal:** é o dono da sessão `role: "executor"`. Ele **DEVE** atualizar o `executionStatus`, `reviewRound` e `currentStep` do executor em todas as fases (inclusive durante as rodadas de revisão e correção) e postar `Entrega para revisão`, `Correções da revisão N`, `Desvio do plano` e `Entrega`.
- **Revisor (subagente ou segundo modelo):** **DEVE** registrar sessão concorrente com `claim_issue` (`role: "reviewer"`, `executionStatus: "in_code_review"`, `reviewRound: N`, `agentName: "<Modelo> (revisor)"`), postar `save_comment` com o próprio `agentName` (`kind: "review"` / `kind: "approval"`) e liberar com `release_issue` (`role: "reviewer"`) ao concluir a rodada. **NUNCA** use `force: true` para substituir o executor.

### 4.5 Checklist obrigatório antes de responder ou encerrar o turno
Antes de enviar qualquer resposta ao usuário ou finalizar um turno, confira todos os itens abaixo:
- [ ] O `status` do card no Koda reflete a realidade (`in_progress`, `in_review`, `done`)?
- [ ] A sessão ativa tem `executionStatus`, `reviewRound` e `currentStep` fiéis ao momento atual?
- [ ] Todos os eventos ocorridos no turno geraram seus respectivos comentários de histórico (`Entrega para revisão`, `Revisão N`, `Correções da revisão N`, `Aprovado`, `Desvio do plano`, `Entrega`)?
- [ ] Se o trabalho foi concluído ou pausado, o `walkthrough`, `gitRefs` e `release_issue` foram executados?
- [ ] Se algum item falhar, **atualize o Koda primeiro** antes de responder ao usuário.

---

## 5. Modelos Fixos de Comentários de Histórico

Regras gerais de comentário:
1. **Um comentário por evento:** **NUNCA** junte duas rodadas de revisão ou entrega + revisão no mesmo comentário.
2. **Evidência verificável obrigatória:** inclua hash de commit, `arquivo:linha` e contagem real de testes/comandos rodados. **NUNCA** escreva apenas `"feito"` ou `"corrigido"`.
3. **Sem ruído nem segredos:** **NUNCA** cole logs inteiros (use comando + resumo + contagens) e **NUNCA** inclua Bearer tokens, senhas ou chaves privadas.
4. **Achados entre cards:** se uma revisão revelar problema em outro card, publique também um comentário nesse outro card com link/referência de volta ao card original.

### Modelo 1 — Entrega para revisão (`kind: "review_handoff"`)
```markdown
## Entrega para revisão (rodada N)

- **Commits:** `abc1234`, `def5678`
- **Diff stat:** `6 files changed, 142 insertions(+), 18 deletions(-)`
- **Gate executado:**
  - `pnpm typecheck` → passou
  - `pnpm test` → 265/265 passaram
  - `pnpm lint` → passou
- **Pontos de atenção para o revisor:**
  - Verificar regra de conflito por `role` em `agent-session-claim-tx.ts:103`
```

### Modelo 2 — Revisão N (`kind: "review"`)
```markdown
## Revisão N — Veredito: APROVADO | MUDANÇAS NECESSÁRIAS

- **Verificado rodando:** `pnpm --filter @koda/server test` (265/265), `pnpm lint`
- **Verificado por leitura:** migration `0003_*.sql`, UI `agent-banner.tsx`

### Achados
- **[Bloqueante]** `arquivo.ts:42` — Cenário que quebra: ... | Correção sugerida: ...
- **[Importante]** `arquivo.tsx:88` — Cenário que quebra: ... | Correção sugerida: ...
- **[Menor]** `arquivo.test.ts:15` — Melhoria sugerida: ...
```

### Modelo 3 — Correções da revisão N (`kind: "fix"`)
```markdown
## Correções da revisão N

- **[Bloqueante] `arquivo.ts:42`:** corrigido em `ghi9012` adicionando guarda para sessão de revisor.
- **[Importante] `arquivo.tsx:88`:** corrigido em `jkl3456` mantendo badge de rodada visível.
- **[Menor] `arquivo.test.ts:15`:** mantido como estava porque ...
- **Diff stat desde a revisão:** `2 files changed, 29 insertions(+), 4 deletions(-)`
- **Gate re-executado:** `pnpm typecheck && pnpm test && pnpm lint` → todos passaram (268/268).
```

### Modelo 4 — Aprovado (`kind: "approval"`)
```markdown
## Aprovado (revisão N)

- **Revisor:** Claude Opus (revisor)
- **Hashes finais aprovados:** `ghi9012`, `jkl3456`
- **Ressalvas menores aceitas:** nenhuma (ou listar ressalvas registradas e em qual card).
```

### Modelo 5 — Desvio do plano (`kind: "deviation"`)
```markdown
## Desvio do plano

- **O que mudou:** em vez de X, adotado Y em `arquivo.ts`.
- **Por quê:** restrição descoberta durante implementação (detalhar).
- **Impacto:** sem quebra de contrato; testes ajustados em `arquivo.test.ts`.
```

### Modelo 6 — Entrega (`kind: "delivery"`)
```markdown
## Entrega

- **Resumo final:** implementados estados `awaiting_plan_approval`, `awaiting_code_review`, `in_code_review`, `addressing_feedback`, papel `reviewer` e contador `reviewRound`.
- **Branch / PR / Commits:** `feature/kod-42-...` (`abc1234..jkl3456`)
- **Pendências registradas:** nenhuma (ou listar `KOD-XX`).
```

---

## 6. Exemplo Completo de Ciclo End-to-End

1. **Início e Plano:**
   - `claim_issue({ issue: "KOD-42", agentName: "Claude Code", role: "executor", executionStatus: "planning", currentStep: "Lendo contexto e mapeando impacto em @koda/shared" })`
   - `save_issue_artifact({ issue: "KOD-42", type: "plan", title: "Plano KOD-42", approvalState: "awaiting_approval", content: "..." })`
   - `update_agent_progress({ issue: "KOD-42", agentName: "Claude Code", executionStatus: "awaiting_plan_approval", currentStep: "Aguardando aprovação do plano v1" })`
   - Consultar `list_issue_artifacts({ issue: "KOD-42", includeRevisions: false })` até `approvalState === "approved"`.
2. **Implementação:**
   - `save_issue({ id: "KOD-42", status: "in_progress" })`
   - `update_agent_progress({ issue: "KOD-42", agentName: "Claude Code", executionStatus: "implementing", currentStep: "Adicionando novos estados e role em @koda/shared" })`
3. **Entrega para Revisão 1 + Revisor concorrente:**
   - `update_agent_progress({ issue: "KOD-42", agentName: "Claude Code", executionStatus: "in_code_review", reviewRound: 1, currentStep: "Aguardando análise da revisão 1" })`
   - `save_comment({ issue: "KOD-42", agentName: "Claude Code", kind: "review_handoff", body: "## Entrega para revisão (rodada 1)\n..." })`
   - Revisor: `claim_issue({ issue: "KOD-42", agentName: "Claude Opus (revisor)", role: "reviewer", executionStatus: "in_code_review", reviewRound: 1, currentStep: "Analisando diff e testes da rodada 1" })`
   - Revisor encontra ajuste: `save_comment({ issue: "KOD-42", agentName: "Claude Opus (revisor)", kind: "review", body: "## Revisão 1 — Veredito: MUDANÇAS NECESSÁRIAS\n..." })`
4. **Correções e Revisão 2:**
   - Executor: `update_agent_progress({ issue: "KOD-42", agentName: "Claude Code", executionStatus: "addressing_feedback", reviewRound: 1, currentStep: "Corrigindo bloqueante em agent-session-claim-tx.ts:103" })`
   - Executor conclui correções: `save_comment({ issue: "KOD-42", agentName: "Claude Code", kind: "fix", body: "## Correções da revisão 1\n..." })`
   - Executor reenvia: `update_agent_progress({ issue: "KOD-42", agentName: "Claude Code", executionStatus: "in_code_review", reviewRound: 2, currentStep: "Aguardando verificação da revisão 2" })`
   - Revisor atualiza e aprova: `update_agent_progress({ issue: "KOD-42", agentName: "Claude Opus (revisor)", role: "reviewer", executionStatus: "in_code_review", reviewRound: 2, currentStep: "Re-validando correções e gate da rodada 2" })` → `save_comment({ issue: "KOD-42", agentName: "Claude Opus (revisor)", kind: "approval", body: "## Aprovado (revisão 2)\n..." })` → `release_issue({ issue: "KOD-42", agentName: "Claude Opus (revisor)", role: "reviewer", executionStatus: "done", summary: "Revisão 2 aprovada" })`
5. **Entrega final:**
   - `save_issue_artifact({ issue: "KOD-42", type: "walkthrough", title: "Walkthrough KOD-42", content: "..." })`
   - `save_issue({ id: "KOD-42", status: "in_review", gitRefs: [{ type: "branch", ref: "feature/kod-42-agent-review-states" }] })`
   - `save_comment({ issue: "KOD-42", agentName: "Claude Code", kind: "delivery", body: "## Entrega\n..." })`
   - `release_issue({ issue: "KOD-42", agentName: "Claude Code", role: "executor", executionStatus: "done", summary: "Implementado e aprovado na revisão 2" })`

---

## 7. Instalação Rápida (Skill + MCP)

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
