---
name: handle-issue
description: Use when assigned an issue, bug report, error message, traceback, Asana issue ticket, or support ticket — classifies scope, routes to the owning nl-* skill, and makes sure every step runs to completion. Triggers on "分析 issue", "analyze ticket", "investigate bug". Not for feature requests (those start at nl-grill or nl-research-plan-execute).
---

# Handle Issue

Single entry point for issue resolution: **intake → classify → route → ensure completion**.

**Boundaries:** this skill is a router. It does not teach debugging, planning, execution, review, verification, or PR mechanics — each flow delegates to the owning skill and only checks that the step actually happened:

| Step | Owner |
|------|-------|
| root-cause investigation | `nl-debug` |
| second opinion on the root cause | `nl-agents:refuter`, only when **Challenge the report** below applies |
| plan → tickets → execute → verify (large) | `nl-research-plan-execute` |
| verification before any "done" claim | `nl-verify` |
| commit / PR | `nl-create-pr` (FoD scope gate) |

## Phase 1: Intake

| Input | Action |
|-------|--------|
| Asana task URL (support tickets included) | Fetch via Asana MCP: description, **all** comments (earlier investigation lives there), custom fields (Priority, Product, Feature, Org ID), timeline (created, symptoms started, last known good). Search the same project for tickets with the same Feature or symptom; say so when that search is not possible |
| GitHub issue URL | `gh issue view` |
| Sentry issue URL | Fetch via Sentry MCP — event, stack, frequency |
| Slack thread link | Read the thread; keep the link as the issue's key (ticket numbers in the thread may be reused) |
| Error message / traceback | Identify the service from the stack |
| Verbal description | Ask clarifying questions if ambiguous |

If intake shows nothing is broken — the request is for new behaviour — stop: that is a feature, hand it to `nl-grill` (unclear requirements) or `nl-research-plan-execute` (spec exists).

**Output:** one-paragraph problem statement — what's broken, which service(s), who's affected.

## Phase 2: Classify Scope

Classify on signals visible **at intake**, not on file counts you can't know yet:

| Size | Signals |
|------|---------|
| **SMALL** | Single service; the error or report already points at a location; no new API, page, or migration |
| **MEDIUM** | Single service; cause unknown, needs investigation; no new API, page, or migration |
| **LARGE** | Crosses services, needs a new API / page / DB migration, or decomposes into 3+ independent tasks |

Tell the user, in their language: *"This looks like a [SMALL/MEDIUM/LARGE] issue — using the [flow] workflow."* If uncertain, ask.

Classification is provisional until the Investigation Report — see **Re-scope** below.

## Flow A: Quick Fix (SMALL)

```
1. Debug     → nl-debug (root cause, not symptom)
2. Report    → Investigation Report; Evidence can be just Root cause, Tested, Not verified, Impact
3. Fix       → edit code directly
4. Verify    → nl-verify
5. Deliver   → nl-create-pr, only when asked
             Came from a ticket → Reply to the ticket, PR or not
```

No plan. Small fixes need a correct diagnosis, not a document.

## Flow B: Investigate & Fix (MEDIUM)

```
1. Investigate → nl-debug (errors, tracebacks, anything reproducible)
                 A ticket with nothing reproducible yet: Phase 1 intake + the
                 Investigation Report below are the method — read the code before
                 concluding; a cause without file:line is a guess
2. Report      → Investigation Report — get user confirmation
3. Plan        → 3-7 steps in the conversation: files to change, what each change does
                 Get user confirmation before touching code
4. Fix         → work through the plan
5. Verify      → nl-verify
6. Deliver     → nl-create-pr, only when asked
             Came from a ticket → Reply to the ticket, PR or not
```

Step 4 has no built-in test cadence — project rules and `nl-verify` decide when checks run.

## Flow C: Plan & Build (LARGE)

```
1. Investigate → as Flow B step 1
2. Report      → Investigation Report — get user confirmation
3. Hand off    → nl-research-plan-execute, with the report as input
                 It owns research → plan → tickets → execute → verify
                 (fresh implementer + reviewer per task; never self-review)
4. Ensure      → confirm the pipeline reached nl-verify; delivery happens only from its menu, only when asked
                 Came from a ticket → Reply to the ticket
```

Nothing else. If you find yourself writing execution or review steps here, you are duplicating the owning skill.

## Flow D: No code change

The cause is outside our code (the customer's side, a third party), is leftover data, or is the product working as designed.

```
1. Report  → Investigation Report — the fix line says what happens instead of a code change.
             Already gave a report? Only say what changed in it
2. Act     → only what the user picks. A production cleanup: list the exact items read-only,
             get a yes for that list, act, then check the end effect (not the return code)
3. Reply   → Reply to the ticket (below)
```

## Investigation Report (all flows)

Present this **before** any fix, and do not enter Plan / Fix until root cause is attributed. If attribution is still open after a focused ~30-minute effort, say so and ask — do not start designing a fix around a guess.

### Close your own gaps first

Before writing it, list what the conclusion still rests on without a check: every inference, "probably", "not checked", and whether the fix would really work. Whatever you can settle yourself read-only (a query, a log, the deployed version, the fix's condition run as a query on real data), settle now. The user should never have to ask "what else can you verify?".

- Left over is only what you cannot do: no access, only the customer has it, or it is expensive. Say which, and who can.
- Stop at the edge of what you can see. No log entry on our side shows the request did not reach us; it does not show whose side it broke on.

### Format

The first part is for reading, the second for checking. The user decides from the first part alone, so write it for someone who does not know this service: everyday words, each term explained the first time or left out. The only names in it are the ones the ticket itself uses; file names, other IDs, commit hashes, flow names and agent names belong in the second part. Together the entries fit on one screen (about 12 lines).

```
## Investigation Report

**What happened:** [2-4 sentences: how it normally works, where it went wrong, who is affected and how many]
**How sure:** [the cause: High / Medium / Low · the fix: High / Medium / Low — High only when measured, not inferred — and the one thing that could still prove it wrong]
**Fix:** [what you recommend, what it costs or changes for others. Other real options, one line each with their drawback — omit when there is none]
**Next:** [who does what, one line each]
**Your call:** [the questions only the user can answer — omit when there is none]

### Evidence
[one line per fact, nothing the first part already said]
- **Root cause:** [path:line, or the system outside our code]
- **Tested:** IF [cause] THEN [what must also be true, written down before you looked] — [what you saw]
- **Measured:** [facts, each with its command, query or path:line]
- **Inferred:** [conclusions drawn from them — omit when none]
- **Not verified:** [what is left, why, who can settle it]
- **Ruled out:** [what, and why]
- **Impact:** [scope · severity · urgency · what the fix could break]
- **Change points:** [path:line each — omit for Flow D]
```

Sending something again (a message, a coupon, a job) is a fix that can hurt: say whether the first attempt may have gone through after all, and whether the same rule would drop it again.

### Challenge the report

Before the user sees the report, dispatch `nl-agents:refuter` when any of these is true:

- the ticket, a teammate or a bot already named the cause — your own check of it does not count as the second opinion, because you read their answer first;
- How sure is below High for any cause;
- the fix is hard to undo: it changes production data, re-sends messages, or touches money.

None is true → skip this and present the report.

- **Hand over** the causes, the measured facts, the impact and the fix or customer action you are leaning towards, and where the evidence is (repo and version, data, logs). Leave out How sure, Not verified, how you investigated and what to look for: they steer it.
- **Dispatch it by name.** A general task-type → agent table does not decide this one. Leave `model` out: the role sets it. `nl-agents:refuter` not in your agent list → a general-purpose agent on sonnet, told to refute the report, stay read-only, back each objection with a command or `file:line`, and say so when the report holds.
- **Wait for it.** Until it returns, do not present the report, conclude a cause to the user, or start a fix. If your turn ends while it runs, say only that the second opinion is pending.
- **Check before you change.** Its objections are leads: re-run the ones that would change the cause, the fix or the impact, then correct the report. A cause it overturned goes back to investigation. One round; do not send the corrected report back, and mark a cause you replaced as not challenged.
- **Tell the user** in one line under How sure, calling it a second opinion: what it changed, what you rejected and why, or that it found nothing. It could not run, or came back INCOMPLETE → say which part nobody but you has checked.

## Re-scope

Re-check after the Investigation Report, in either direction:

| Current flow | Finding | Action |
|--------------|---------|--------|
| SMALL | 5+ files to change | → MEDIUM |
| SMALL or MEDIUM | Root cause is in another service | → LARGE |
| SMALL or MEDIUM | Needs a new API, page, or DB migration | → LARGE |
| MEDIUM | Investigation ends in a one-line fix with a known location | → SMALL |
| Any | Nothing in our code has to change | → Flow D |

Tell the user: *"Scope changed — moving to [flow]."*

## Reply to the ticket

When the issue came from a ticket or a thread, someone is waiting for an answer. Offer a draft when the report is accepted (SMALL: when the fix is verified), and again when the outcome changes.

- At most 6 lines: the conclusion, what was or will be done, what the reader has to do. No investigation story. Nothing stated more firmly than the report does.
- In the language of the thread; when that is not the user's language, show a translation next to it.
- Post only the text the user approved, only where they said.

## Deliver (all flows)

Never auto-commit. `nl-verify`'s finishing menu owns the deliver prompt; this skill only guarantees that nothing is committed or pushed until the user picks "deliver" or says "commit" / "PR".

## What NOT to Do

| Temptation | Why it's bad |
|------------|-------------|
| Skip debugging, jump to fixing | Fixes the symptom, not the cause |
| Skip the plan for a MEDIUM issue | Changes cascade without a map |
| Self-review or self-verify the changeset | Owner skills dispatch fresh reviewers |
| Re-describe execution / review steps in Flow C | Duplicates `nl-research-plan-execute` and drifts from it |
| Auto-commit after fixing | User may want to review first |
| Stay in Quick Fix when it's clearly bigger | Scope creep without structure |
| Write a 20-step plan for a 2-file fix | Over-engineering the process |
| "Looks like a backend issue" | A cause is a file:line — `tag added in line/models.py:423 only when is_followed=True` |
| "Need to investigate more" | A next step is a command — `query pbec_event for org 5338 to confirm the events exist` |
