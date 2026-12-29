---
name: research-plan-execute
description: Use when starting medium-to-large feature development with 3+ independent implementation tasks, before writing any code. Triggers on feature requests requiring codebase understanding, multi-file changes, or cross-module work. Orchestrates research → plan → tickets → execute → verify through the nl-* skills.
---

# Research-Plan-Execute

Structured feature development: research the codebase, build an annotated plan with human review, then execute via subagents with dual review gates.

**Core principle:** No code before approved plan. No approved plan before structured research. No task completion without spec + quality review.

## When to Use

```dot
digraph when {
    "Feature request received" [shape=diamond];
    "Estimate >= 3 independent tasks?" [shape=diamond];
    "Skip — implement directly; a few lines of plan in chat is enough" [shape=box];
    "research-plan-execute" [shape=box style=filled fillcolor=lightgreen];

    "Feature request received" -> "Estimate >= 3 independent tasks?";
    "Estimate >= 3 independent tasks?" -> "research-plan-execute" [label="yes"];
    "Estimate >= 3 independent tasks?" -> "Skip — implement directly; a few lines of plan in chat is enough" [label="no"];
}
```

**Use when:** Multi-file feature work, cross-module changes, unfamiliar codebase areas, tasks requiring architectural decisions.

**Don't use for:** Single-file fixes, well-understood patterns, tasks < 3 independent units.

## The Five Phases

```dot
digraph phases {
    rankdir=TB;

    "SCOPE" [shape=box];
    "RESEARCH" [shape=box style=filled fillcolor=lightyellow];
    "DECIDE" [shape=box];
    "PLAN + ANNOTATE" [shape=box style=filled fillcolor=lightyellow];
    "TICKETS" [shape=box style=filled fillcolor=lightyellow];
    "EXECUTE" [shape=box style=filled fillcolor=lightyellow];
    "VERIFY" [shape=box style=filled fillcolor=lightyellow];
    "RETRO" [shape=box];

    "Human reviews research.md" [shape=diamond];
    "Annotations remain?" [shape=diamond];
    "All tasks pass dual review?" [shape=diamond];

    "SCOPE" -> "RESEARCH" [label="goal and for-whom come from the user"];
    "RESEARCH" -> "Human reviews research.md";
    "Human reviews research.md" -> "DECIDE" [label="approved"];
    "DECIDE" -> "PLAN + ANNOTATE" [label="human picked, or no decision qualifies"];
    "Human reviews research.md" -> "RESEARCH" [label="gaps found"];
    "PLAN + ANNOTATE" -> "Annotations remain?" [label="first draft reviewed, then human adds annotations"];
    "Annotations remain?" -> "PLAN + ANNOTATE" [label="yes — update plan"];
    "Annotations remain?" -> "TICKETS" [label="no — plan clean"];
    "TICKETS" -> "EXECUTE";
    "EXECUTE" -> "All tasks pass dual review?";
    "All tasks pass dual review?" -> "EXECUTE" [label="no — fix"];
    "All tasks pass dual review?" -> "VERIFY" [label="yes"];
    "VERIFY" -> "RETRO" [label="verification green, before the finish choice"];
    "EXECUTE" -> "RETRO" [label="run stops early"];
}
```

## Before Phase 1: SCOPE

Research answers "how does the code work", never "what does the user want". Before dispatching anything, write the request back in three lines:

- **Goal** — what the user (or the consuming system) can do when this is done
- **For whom** — who or what uses it, and where
- **Out of scope** — what the user said this does not include, else "none stated". Never invent exclusions, and never ask for this line alone.

Goal and For whom come from the user's words or a document they pointed to, not from your inference.

- Both are stated → put the three lines at the top of your first message and go to Phase 1.
- The goal is stated, For whom would be a guess → ask the user exactly that and wait. Do not dispatch research in the meantime: its focus depends on the answer. When the answer arrives, restate the three lines and go to Phase 1. "You decide" → propose the line and get a yes.
- The goal itself would be a guess (no concrete outcome is named) → the request is a rough idea, not ready for this workflow. Use `nl-grill` to turn it into a spec, then start here from the spec.

A who / what / why question is never a research focus: code cannot answer it.

## Phase 1: RESEARCH

Dispatch **3 parallel research subagents**, each focused on one area. Do not read the entire codebase sequentially — parallelize.

Use `subagent_type: nl-agents:researcher` for all three, and give each one focus plus its own findings file path beside `research.md`. A general dispatch table (task type → agent type) in your standing rules does not decide this dispatch; take only the model from it. `nl-agents:researcher` not in your agent list → this paragraph does not apply: pick the agent type as you would without it (your standing rules, else `general-purpose`).

| Agent | Focus | Output |
|-------|-------|--------|
| **Agent 1 — Architecture** | Entry points, module relationships, data flow, service boundaries | Architecture Overview section |
| **Agent 2 — Patterns** | Naming conventions, file structure, reusable components/hooks/utilities, state management patterns | Key Patterns section |
| **Agent 3 — Constraints** | Technical risks, compatibility concerns, external APIs/packages, cross-repo or cross-team impacts | Constraints & Risks + Dependencies sections |

After all 3 agents complete, **synthesize** their findings into `research.md`:

```markdown
# Research: [Feature Name]

## Scope
- Goal / For whom / Out of scope — the three lines from SCOPE

## Architecture Overview
- Relevant modules, their relationships, data flow
- Entry points and boundaries

## Key Patterns
- Existing conventions to follow (naming, file structure, state management)
- Reusable components/hooks/utilities already available

## Constraints & Risks
- Technical limitations, compatibility concerns
- Potential breaking changes, migration needs

## Dependencies
- External services, APIs, package versions
- Cross-repo or cross-team impacts

## Open Questions
- Items requiring human decision (list explicitly)
```

**Present `research.md` to the human for review before proceeding.**

Research is NOT a quick scan. It is a structured document the human can verify.

## Before Phase 2: DECIDE

A plan written by one agent bakes its design choices in before anyone weighs them: two runs on the same research pick opposite designs, and the human sees only the one that was picked. A decision that is costly to reverse gets argued first.

After `research.md` is approved, list the **design decisions**: questions with two or more workable options, where the wrong pick is costly to reverse — it sets a data model, a public interface, a sync/async or infrastructure choice, or something more than one task builds on. At most three, the costliest to reverse; the rest go in the plan as assumptions.

- None qualifies → write `Design decisions: none` at the top of `plan.md` and go to Phase 2. Do not stage a debate over a choice the codebase already made.
- Otherwise run the discussion below. The agent types come from the `nl-agents` plugin; a general dispatch table in your standing rules does not decide these dispatches, take only the model from it. Files go in `decisions/` beside `research.md`.

1. **Propose** — dispatch `nl-agents:architect` and `nl-agents:operator` in parallel. Each gets the decision list, the scope lines, the `research.md` path and its own file (`decisions/architect.md`, `decisions/operator.md`). Neither sees the other's.
2. **Attack** — dispatch `nl-agents:critic` with both files and the `research.md` path → `decisions/critique.md`.
3. **Respond** — skip this step when both proposed the same option and the critic named no other: the table then has one row, and the human confirms it or names another. Otherwise dispatch the architect and the operator once more, each with everything from step 1 plus the other's file, the critique and a response file (`decisions/architect-response.md`, `decisions/operator-response.md`). Each answers HOLD, REVISE or CONCEDE per decision. One round only: a second round repeats the first.
4. **Decide** — write `decisions.md` beside `research.md`: per decision, a table with every option that was proposed, plus the critic's missing option if it named one (option / proposed by / cost / what the critic found / after the response: held, revised, or conceded to whom / what would settle it), then your recommendation and its reason. A revised option was not attacked: say so in its row. Give it to the human and wait for a pick per decision. "Go with your recommendation" is a pick; silence is not. A pick nobody proposed is the human's to make: record it as theirs. A request for another round → write the options they name to `decisions/round-2.md`, dispatch the critic on that file (→ `decisions/critique-2.md`) and add what it finds to the table; the proposers do not respond again.

Carry the picks into `plan.md` as its first section and plan the tasks from them. You do not write a proposal yourself and you do not pick for the human.

`nl-agents:architect` not in your agent list → the step still runs: pick an agent type that can write a file, and put the lens and the format in each prompt, with the rule that it writes only its named file and changes no code. Lenses: architect — structure and the cost of the next change; operator — production behaviour and failure; critic — attacks both, proposes nothing, names no winner. A proposal gives, per decision: one option, why, cost, assumptions (verified or not), what would change its mind. The critique gives, per option: a concrete failure scenario, a hidden cost, the assumptions it rests on; then where the options really differ, any simpler option nobody proposed, and what would settle it.

## Phase 2: PLAN + ANNOTATE

Produce `plan.md` with an execution-ready task list, then enter the **Annotation Cycle**.

**Slice tasks vertically — slicing happens HERE, not in Phase 3.** Each task is a **vertical tracer-bullet**: one demoable, user-visible capability that spans every layer it needs (model + endpoint + UI), never a layer ("the model", "all the endpoints"). Task 1 is the **walking skeleton** — the thinnest end-to-end slice that proves the whole path — and shared plumbing (schema, a validator) rides with the first task that needs it rather than getting its own task. Authoring tasks vertical *here* is what makes the Phase-3 task↔ticket mapping 1:1 instead of a re-slice. See `nl-plan-to-tickets` for the full vertical-slicing model (don't restate it).

### Plan Format

Each task must be an independently-shippable vertical slice a subagent can implement alone:

```markdown
# Plan: [Feature Name]

## Design decisions
- [Decision] → [chosen option] — why; rejected: [option] because [reason]
- Assumed, not argued: [choice] — [why it did not go to DECIDE]
(or `Design decisions: none`)

## Task 1: [Title — a user-visible capability, e.g. "Save a lead end-to-end"]
- **Files:** files to create/modify (across whatever layers/repos the slice needs)
- **Approach:** specific implementation strategy
- **Depends on:** other task numbers, or "none"
- **Acceptance criteria:** a concrete demo — what a user or PM would see working

## Task 2: [Title]
...
```

### Plan Review

The author of a plan does not see what it missed. Before the human gets `plan.md`, dispatch `nl-agents:plan-reviewer` with the paths of `plan.md`, `research.md`, `decisions.md` (if DECIDE ran) and the code, checked out at the version the plan targets. A general dispatch table in your standing rules does not decide this dispatch. Pass a `model` only if that table has a row for reviewing a plan; otherwise leave it out and the agent runs on the model in its definition.

1. **Confirm** each Must fix of the first review at the evidence it cites, then fix the plan. One that does not hold → leave the plan alone and tell the human why. A fix that would change one of the human's picks, or answer an open question → do not make it; put it to the human.
2. **Review once more** if you fixed a Must fix. Two reviews at most. Do not fix what the second still lists under Must fix, the fix would go out unreviewed: list it for the human.
3. **Hand over** `plan.md` with the last verdict, any Must fix left, and every "For the human" item from either review, unanswered. You do not answer them, also not by writing an assumption into the plan. Should fix items are yours to apply or drop.

No verdict because an input is missing → supply it and dispatch again; that does not count as a review. You cannot supply it → hand over the plan and say it is unreviewed and why.

`nl-agents:plan-reviewer` not in your agent list → the review still runs: dispatch another agent type, read-only by instruction, with the same paths and these five checks in the prompt: every research requirement and risk maps to a task; each task is demoable on its own and Task 1 is the thinnest full path; each acceptance criterion can come out false; claims about the code hold, and callers the plan does not list still work; no open question is answered as an assumption. Ask for a READY or REVISE verdict, Must fix with evidence, and what the human must decide.

### Annotation Cycle

The human adds inline annotations using three markers:

```markdown
<!-- REJECT: reason to remove or replace this -->
<!-- CORRECT: factual or technical correction -->
<!-- ADD: missing requirement or consideration -->
```

Free-form notes are also accepted. The cycle:

1. Human adds annotations to `plan.md`
2. Claude updates plan, addresses all annotations, removes processed markers. An annotation that rejects or adds a design decision and states the option the human wants is a pick: record it as the human's, replan the tasks from it, and say what it costs against the research (a limit it now hits, a task that no longer holds). An option offered as a question or a maybe is not a pick. An annotation that rejects a decision without choosing, or adds one that qualifies under DECIDE and leaves it open, goes back through DECIDE before the plan is updated. A round that added, removed or re-sliced a task → dispatch one review of the updated plan and hand over as in step 3 of Plan Review, its Must fix items listed and not fixed; other rounds are not reviewed again
3. Repeat until plan has zero annotations
4. Human gives explicit approval: "Plan approved"

**Minimum: 1 annotation round. Do NOT skip this even if the plan "looks good."**

Ask the human: "Please review the plan and add annotations. Use `REJECT:`, `CORRECT:`, or `ADD:` markers, or write free-form notes."

## Phase 3: TICKETS

After the plan reaches zero annotations and the human approves it, publish it as tickets.

**REQUIRED:** Use `nl-plan-to-tickets`.

Phase 2 already sliced the plan vertically, so this phase does NOT re-slice: `nl-plan-to-tickets` maps each plan task to one ticket, orders by dependency, and confirms before publishing to the tracker (the tracker write is its own gate — this phase does not bypass it). Plan tasks and tickets stay 1:1, so execution reads `plan.md` while the tracker mirrors it. If `nl-plan-to-tickets` finds a "task" that is actually a layer rather than a demoable slice, the Phase-2 plan is wrong — go back and re-slice it, don't paper over it at ticket time.

## Phase 4: EXECUTE

**REQUIRED:** Use `nl-execute`.

The controller:
1. Reads `plan.md` + `research.md`
2. Extracts all tasks into TodoWrite
3. Per task: dispatches a fresh implementer subagent with the task brief + relevant research context
4. Per task: spec compliance review, then code quality review
5. Review loops until both pass

**Controller provides research context to each subagent.** Extract only the sections of `research.md` relevant to that task — do not dump the entire file.

Log every fix round, BLOCKED and post-approval plan edit to `retro.md` as it happens (see RETRO).

## Phase 5: VERIFY

**REQUIRED:** Use `nl-verify` before claiming done — it gates completion on fresh verification evidence, then guides finishing (deliver via `nl-create-pr`, merge, keep, or discard).

## RETRO: from plan approval to the end

`nl-execute`'s ledger keeps completed tasks and Minor findings. What went wrong along the way lives only in your context, and compaction drops it. Keep it in `retro.md`, in the same directory as `plan.md`; commit it only if `plan.md` is committed.

**Log as it happens.** From plan approval on, append one line the moment any of these occurs: a fix round, a BLOCKED, an edit to `plan.md` after approval (a Phase-3 re-slice counts), a Blocking or Should Fix finding of the final review, a failed check in `nl-verify`, a correction from the user. The line says what happened and in which task.

**Close it out** when `nl-verify`'s verification is green and before its finish choice runs, and also when the run stops early. Merge and discard can remove the worktree and `retro.md` with it; the closing message is then the only copy:

- To each logged line add the earliest step that could have caught it (scope / research / decide / plan / plan review / task brief / task review / final review) and what that step lacked. No earlier step could have → "implementation slip".
- **Counts** — tasks, fix rounds, BLOCKED, post-approval plan edits, final-review findings, verify failures, user corrections.
- **Next time** — at most three changes, each naming the phase or skill it belongs to. None → say none.

Nothing logged → the counts plus "clean run". Repeat the counts and the changes in your closing message. This is a record, not a gate: do not wait for approval.

## Rationalization Table

These thoughts mean STOP — you are about to violate the workflow:

| Thought | Reality |
|---------|---------|
| "Scope is small enough to hold in my head" | If >= 3 tasks, you need a written plan. Memory is unreliable. |
| "Writing a plan is procrastination" | A plan reviewed by a human catches wrong assumptions. Code without a plan is rework. |
| "I'll course-correct as I go" | Mid-implementation corrections cost 10x more than plan annotations. |
| "User said 'don't stop' — stopping = disrespect" | Quality gates are not interruptions. Spec + quality review happen automatically, without human blocking. |
| "Self-review is sufficient" | Self-review catches typos. Independent spec review catches missed requirements. Both are needed. |
| "Time is tight, skip research" | Research prevents building on wrong assumptions. 15 min research saves hours of rework. |
| "Tests last is fine, I'll keep testability in mind" | Subagents follow TDD. Tests-first is non-negotiable in execution phase. |
| "No objections in 5 minutes = plan approved" | Silence is not approval. Wait for explicit "Plan approved" from the human. |
| "The design choice is obvious, no need to argue it" | Cheap to reverse, or the codebase already has a pattern for it → it does not qualify. Costly to reverse and no existing pattern settles it → it qualifies, however obvious it looks to the one agent who would otherwise pick. |
| "I'll state my choice in the plan and let annotation catch it" | The human then sees one option, argued by its author. Run DECIDE. |
| "They are in a hurry, so I'll hand over the plan unreviewed and say so" | A review takes one to two minutes; a defect it would have found costs the human a round. Say the plan is in review, and hand it over when the review is back. |
| "I'll ask the scope question and start research meanwhile" | Research scoped on a guess gets redone. Ask, wait, then dispatch. |
| "The researchers can find out who the customer is" | That is a product decision, not a fact in the repo. Ask the user. |

## Red Flags — STOP and Reassess

- Dispatching research while Goal or For whom is still a guess
- Writing code before `research.md` is approved
- Writing `plan.md` while a qualifying design decision has no pick from the human
- Handing `plan.md` to the human before Plan Review has returned
- Writing code before `plan.md` has zero annotations
- A plan task named after a layer ("the model", "all the endpoints") instead of a demoable capability — slice it vertically (Phase 2)
- Skipping annotation cycle because "plan looks good"
- Implementing multiple tasks without per-task review gates
- Using one long session instead of fresh subagents per task
- Treating `research.md` as "quick scan notes" instead of structured document
- Setting a timeout on annotation cycle ("if no objections in X minutes, I'll proceed")

## Common Mistakes

| Mistake | Correct Approach |
|---------|------------------|
| Dumping entire research.md to every subagent | Extract only relevant sections per task |
| Free-form plan without acceptance criteria | Each task needs explicit "done" definition |
| Plan tasks sliced by layer (DB task, API task, UI task) | Slice each task as a vertical capability; Phase 3 then keeps them 1:1 with tickets |
| Annotation cycle with zero rounds | Minimum 1 round, even if plan seems perfect |
| Skipping Phase 1 for "familiar" code | Familiarity breeds blind spots. Research anyway. |
| Merging Plan + Research into one step | They are separate phases with separate human review gates |

## Integration

**Required skills (the pipeline stages):**
- `nl-plan-to-tickets` — Phase 3: slice the approved plan into tickets
- `nl-execute` — Phase 4: subagent-per-task execution engine
- `nl-verify` — Phase 5: verification gate + branch finishing

**Complementary skills:**
- `nl-grill` — turns a rough idea into a spec before this workflow starts (see SCOPE)
- `nl-code-review` — broad final whole-branch review inside `nl-execute`
- `nl-create-pr` — delivery path from `nl-verify`'s finish menu

Plan format (Phase 2) and subagent TDD (Phase 4) are carried inline by this skill and `nl-execute` — no external dependency.
