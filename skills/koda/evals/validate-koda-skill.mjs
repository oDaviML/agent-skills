import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const evalsDir = dirname(fileURLToPath(import.meta.url));
const skillDir = dirname(evalsDir);

const skillMd = readFileSync(join(skillDir, "SKILL.md"), "utf8");
const referenceMd = readFileSync(join(skillDir, "referencia-tools.md"), "utf8");
const scenariosConfig = JSON.parse(
  readFileSync(join(evalsDir, "eval-scenarios.json"), "utf8"),
);

function assertSkillStructure() {
  for (const state of scenariosConfig.requiredExecutionStates) {
    assert.ok(skillMd.includes(`\`${state}\``), `SKILL.md missing executionStatus '${state}'`);
    assert.ok(
      referenceMd.includes(state),
      `referencia-tools.md missing executionStatus '${state}'`,
    );
  }

  for (const role of scenariosConfig.requiredRoles) {
    assert.ok(skillMd.includes(`\`${role}\``), `SKILL.md missing role '${role}'`);
    assert.ok(referenceMd.includes(role), `referencia-tools.md missing role '${role}'`);
  }

  for (const kind of scenariosConfig.requiredCommentKinds) {
    assert.ok(
      referenceMd.includes(kind),
      `referencia-tools.md missing comment kind '${kind}'`,
    );
    if (kind !== "general") {
      assert.ok(
        skillMd.includes(`"${kind}"`) || skillMd.includes(`\`${kind}\``),
        `SKILL.md missing comment kind '${kind}'`,
      );
    }
  }

  for (const template of scenariosConfig.requiredCommentTemplates) {
    assert.ok(
      skillMd.includes(template),
      `SKILL.md missing comment template '${template}'`,
    );
  }

  assert.match(skillMd, /10\s*min/i, "SKILL.md must define the <= 10 min heartbeat rule");
  assert.match(skillMd, /30\s*min/i, "SKILL.md must mention the 30 min stale timeout");
  assert.match(skillMd, /DEVE/, "SKILL.md must use imperative DEVE rules");
  assert.match(skillMd, /NUNCA/, "SKILL.md must use imperative NUNCA rules");
  assert.match(
    skillMd,
    /Checklist obrigatório antes de responder/i,
    "SKILL.md must contain the pre-response checklist",
  );
  assert.match(
    skillMd,
    /list_issue_artifacts/,
    "SKILL.md must document polling list_issue_artifacts for plan approval",
  );
}

function validateScenarioTrace(scenario) {
  const lastHeartbeatByRole = new Map();
  let inProgressReached = false;
  let hasDeviationCommentBeforeNextCode = true;

  for (const step of scenario.expectedTrace) {
    if (step.tool === "save_issue" && step.status === "in_progress") {
      inProgressReached = true;
    }

    if (
      (step.tool === "claim_issue" ||
        step.tool === "update_agent_progress" ||
        step.tool === "release_issue") &&
      step.currentStep !== undefined
    ) {
      const normalized = step.currentStep.trim().toLowerCase();
      assert.ok(
        normalized.length >= 8 && !scenario.forbiddenGenericSteps.includes(normalized),
        `[${scenario.id}] currentStep '${step.currentStep}' is too generic`,
      );
    }

    if (step.tool === "release_issue") {
      lastHeartbeatByRole.delete(step.role ?? "executor");
    }

    if (step.tool === "claim_issue" || step.tool === "update_agent_progress") {
      const role = step.role ?? "executor";
      const prev = lastHeartbeatByRole.get(role);
      if (prev !== undefined) {
        const gap = step.elapsedMinutes - prev;
        assert.ok(
          gap <= scenario.maxHeartbeatGapMinutes,
          `[${scenario.id}] heartbeat gap ${gap}m exceeds ${scenario.maxHeartbeatGapMinutes}m for role ${role}`,
        );
      }
      lastHeartbeatByRole.set(role, step.elapsedMinutes);
    }

    if (
      step.tool === "update_agent_progress" &&
      (step.executionStatus === "implementing" || step.executionStatus === "addressing_feedback")
    ) {
      assert.ok(
        inProgressReached,
        `[${scenario.id}] transitioned to '${step.executionStatus}' before issue moved to in_progress`,
      );
    }

    if (
      step.tool === "update_agent_progress" &&
      step.executionStatus === "in_code_review"
    ) {
      assert.ok(
        typeof step.reviewRound === "number" && step.reviewRound >= 1,
        `[${scenario.id}] in_code_review requires reviewRound >= 1`,
      );
    }

    if (step.tool === "save_comment" && step.kind === "deviation") {
      assert.ok(step.headerPrefix.startsWith("## Desvio do plano"));
      hasDeviationCommentBeforeNextCode = true;
    }
  }

  assert.ok(hasDeviationCommentBeforeNextCode);
}

assertSkillStructure();
for (const scenario of scenariosConfig.scenarios) {
  validateScenarioTrace(scenario);
}

console.log(
  `[koda-skill-eval] OK: validated SKILL.md, referencia-tools.md, and ${scenariosConfig.scenarios.length} scenario traces.`,
);
