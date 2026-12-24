---
name: debug
description: Use for a hard bug — intermittent or flaky, a performance regression, or one where you already tried a fix and it didn't hold — and whenever you're tempted to patch a symptom under time pressure.
---

# Debug

Self-contained: no other skill is called. It sharpens the one thing hard bugs live or die on, **the feedback loop**, and the ground rules below hold in every phase.

## Ground rules

- **Root cause before fix.** No fix, no patch sketch, no "try this" until the loop has confirmed the cause. A fix at the place the error shows is a symptom fix, and a symptom fix is a failure.
- **One change at a time.** One variable per probe, one fix per attempt, no "while I'm here" cleanup. A fix of yours that did not work comes out before the next one goes in. A fix that already shipped before you started (the user's, a teammate's) stays as it is: report what it hides and let the user decide.
- **Count the fixes** — the ones the user says they already tried count too. Fewer than 3 failed: back to the loop with what the failure taught you. **3 failed, or each fix surfaces a new problem somewhere else: STOP.** That is a wrong architecture, not a failed hypothesis. Say so, name the shared state or coupling the fixes keep running into, and discuss it with the user before any fix #4.
- **Say what you don't understand.** "I don't understand X" beats a confident guess; research or ask.

## The one law

```
NO HYPOTHESIS UNTIL A RED-CAPABLE LOOP EXISTS
```

The feedback loop **is** the skill. With a tight signal that goes red on *this* bug, you'll find the cause — bisection, hypotheses, instrumentation all just consume it. Theorising about causes before that loop exists is the exact failure this prevents. (Naming a suspect "while we set up a repro" counts as theorising.)

## Phase 1 — Build the loop (spend disproportionate effort here)

Construct a signal that catches THIS bug. Roughly in order: failing test → curl/HTTP script → CLI + fixture diff → headless-browser script → replay a captured trace → throwaway harness → property/fuzz loop → bisection → differential run → HITL script (last resort).

- **Intermittent?** Don't chase a clean repro — *raise the reproduction rate*: loop 100×, parallelise, add stress, inject sleeps, throttle the network. 50% is debuggable; 1% isn't.
- **Multi-component?** Log data in + out at each boundary once, and check that config and environment actually crossed each boundary, to find WHICH layer breaks before you suspect one.

*Done when* you can name ONE command you have **already run** that is: **red-capable** (asserts the user's exact symptom, not "didn't crash"), **deterministic**, **fast** (seconds), **agent-runnable**. Paste the command and its red output.

## Phase 2 — Reproduce + minimise

Run it red. Confirm it's the *user's* symptom, not a nearby one. Then shrink to the smallest scenario still red — cut inputs, config, steps one at a time. The minimal repro shrinks the suspect space **and** becomes the regression test.

## Phase 3 — Hypothesise (3–5, ranked, falsifiable)

Feed the list with evidence, not intuition:

- **Read the whole error** — message, every stack frame, the warnings above it. It often names the answer.
- **What changed?** `git log` / `git diff` since the last known good, dependencies, config, environment.
- **Find a working sibling** — similar code that works, or the reference implementation, read completely. List every difference, however small; "that can't matter" is not a reason to drop one.
- **Bad value deep in the stack?** Trace it backward to where it was created and fix there, never only where it blew up: [references/tracing.md](references/tracing.md).

Generate 3–5 ranked hypotheses **before testing any** — a single hypothesis anchors on the first plausible idea. Each states a prediction: "if X is the cause, changing Y makes it disappear." Show the list to the user (they often re-rank instantly). Then test **one at a time, one variable per probe**. Tag debug logs `[DEBUG-xxxx]` so cleanup is one grep.

### Depth check — 5 Whys (before declaring a cause final)

A confirmed hypothesis can still be a symptom. Ask "why did [X] happen?" up to 5 times. Stop early at a system/service boundary (external API, OS, network), a deliberate policy or business decision, or an external constraint outside your codebase.

**If the last Why lands in a different file or module than your first diagnosis → re-scope the fix.** The original candidate was a symptom.

```
Bug: "Checkout returns 500"
Why 1: payment service threw an exception
Why 2: exchange rate was None
Why 3: FX API returned empty response
Why 4: API key had expired
→ Root cause: key rotation was never automated (policy gap)
Fix scope: add key expiry monitoring, not just catch the exception
```

Put the Why chain in whatever report or close-out note you already give.

## Phase 4 — Fix + regression test

Write the failing test **before** the fix — *if* a correct seam exists (one that exercises the real bug pattern at the call site). If no correct seam exists, **that is the finding**: the architecture is preventing lock-down — note it. Otherwise: fail → fix → pass → re-run the original (un-minimised) loop, and the rest of the suite.

The fix did not hold? Take it out and apply **Count the fixes**. Cause was bad data, or a wait on the clock? Close the door behind the fix: [references/hardening.md](references/hardening.md).

## Phase 5 — Close out

- Original repro no longer reproduces (re-run the loop)
- Regression test passes (or the absent seam is documented)
- All `[DEBUG-...]` logs removed (grep), throwaway harnesses deleted
- The hypothesis that was correct goes in the commit/PR message
- No cause in your code after a finished investigation (truly environmental, timing, or a third party)? Say what you checked, add handling (retry, timeout, a clear error) and logging that will catch it next time. Most "no root cause" verdicts are an unfinished investigation.
- Ask "what would have prevented this?" — if the answer is architectural, hand off to a refactor pass (make the call *after* the fix, not before)

## Under pressure — the trap

A demo band-aid (optimistic UI insert, a retry, a sleep) is **not** the fix. If a deadline forces you to ship one, label it a stopgap — the loop still owes you a root cause. "30 minutes" is exactly when guessing feels right and costs the most.

## Red flags — STOP

- Naming a suspect cause before a red-capable loop exists
- "I reproduced it by hand" — manual ≠ an automated red-capable loop
- Shipping a stopgap and calling the bug fixed
- One hypothesis, tested by changing several things at once
- Fixing without leaving a regression test (when a seam exists)
- "Quick fix now, investigate later" / "just try changing X and see"
- Writing the patch, or listing fixes, for a cause nobody has confirmed
- "One more attempt" after 2 failed fixes; each fix surfacing a new problem somewhere else
- "I don't fully understand it, but this might work"
- The user asks "is that not happening?", "will it show us…?", "are we stuck?" or says "stop guessing" — you assumed without evidence; back to the loop

## Rationalization table

| Excuse | Reality |
|---|---|
| "It's intermittent, I can't get a clean repro" | You don't need clean — raise the rate (loop, stress, throttle) until it's debuggable. |
| "I'll reproduce by hand with throttling for now" | Manual repro doesn't gate hypotheses or become a regression test. Automate the loop. |
| "30 min to demo — just make the symptom go away" | A stopgap is not a fix. Ship it labelled, but the root cause is still owed. |
| "I can see it's probably the cache/race" | Seeing a symptom pattern ≠ evidence. No red loop, no hypothesis. |
| "It's a simple bug, the process is overkill" | Simple bugs have root causes too, and the loop is fast for them. |
| "Several fixes at once saves time" | You cannot tell which one worked, and you added new bugs. |
| "One more fix attempt" (after 2 failed) | 3 failures is an architecture problem. Stop and discuss, don't fix again. |
| "The reference is long, I'll adapt the pattern" | Partial understanding guarantees bugs. Read it completely. |
| "I'll write the test once the fix works" | An untested fix doesn't stick. The red test is what proves it. |

---

*Synthesizes superpowers `systematic-debugging` (root cause before fix, the 3-fix rule, backward tracing, layered validation, condition-based waiting) and Matt Pocock's `diagnosing-bugs` (the feedback loop).*
