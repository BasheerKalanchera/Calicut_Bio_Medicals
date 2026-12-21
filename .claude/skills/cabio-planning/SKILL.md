---
name: cabio-planning
description: Cabio Sales OS planning rules — load before writing or changing an implementation plan (docs/<Feature>-Implementation-Plan.md), when a task's scope becomes feature-sized, when a chat question turns into an architecture or feature decision, when deciding what Phase 1 work comes next, and before asking Basheer to decide several things.
---

# Cabio — planning

Origins of each rule: `docs/Process-Rules-History.md` (grep the date tag).
Moved here word for word from CLAUDE.md "Feature planning" on 2026-11-29
(`docs/Trim-CLAUDE-md-Implementation-Plan.md`, M5). CLAUDE.md keeps "say
so when a question becomes a decision", "Approved plans, step by step" and
"a second time, build the structural fix" — they apply during builds too.

- **Phase 1 sequencing** comes from `docs/Signed-Requirements-to-PRD-Traceability.md`'s
  Partial/Not-started rows. *(2026-09-19)* Moved here from CLAUDE.md on
  2026-12-15 (rule cut-down step 4); the retired Sprint Plan is locked by a
  save check.

- The moment a task's scope becomes feature-sized, write
  `docs/<Feature>-Implementation-Plan.md` and present its actual content as chat
  text — not the CLI's plan-mode file/`ExitPlanMode`. *(2026-09-18)*
- Start new plans from `docs/templates/Implementation-Plan-Template.md`; every
  choice goes in its Decisions list as "proposed" until Basheer answers. A
  save-time hook refuses Approved while any is proposed. *(2026-09-29)* The
  template's opening comment holds the planning rules (environments, lighter
  option, no symmetry cases, mirroring an existing feature). *(2026-10-08)*
- Run `architect-reviewer` on every new plan before approval and record it in
  the plan's **Plan review:** line; a save-time check refuses Approved without it. *(2026-12-21)*
- When asking Basheer to decide several things, write each as its own question
  with a real example from the app and a recommendation — never a list of short
  labels. *(2026-09-30)*
- Before building on an already-approved plan, check its structural scope is still
  settled; surface interlocking structural questions (table shape, nesting,
  cascading, scoping) together in one round. *(2026-09-20)*
- When an adjacent design gap surfaces mid-task, lead with a proposed
  narrowly-scoped fix alongside the problem — don't just describe it. *(2026-09-22)*
