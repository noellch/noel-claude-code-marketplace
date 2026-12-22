---
name: design-doc
description: Use when the user asks for a 設計文件 / design doc for a feature or system change — a new one from existing research, a spec or a plan; a revision of one already written or published; or the walkthrough page (artifact) for presenting it in a design review meeting. Not for implementation plans, tickets, or handoffs.
---

# Design Doc

## Overview

A design doc records **decisions, not instructions**, and it is read in a one-hour review meeting by people who arrive with no context. Three leading ideas:

- **Assertion–evidence** — the room follows the diagrams. Every diagram carries one claim, written as a sentence (its alt text); the diagram is the evidence; the prose beside it is short and says what a picture cannot — why, the cost, the number that decided it. Neither replaces the other.
- **Mechanism, not module** — 設計 says how it works; file paths, class names, SQL and checklists belong in plan.md.
- **House style** — the team's section order and voice ([`references/skeleton.md`](references/skeleton.md)), never a generic template.

`references/` and `scripts/` paths below are relative to this skill's base directory.

**Revising a doc that already exists?** Follow [`references/revise.md`](references/revise.md) instead of steps 1–5, then rejoin at step 6.

## Steps

1. **Gather inputs.** Read the research / spec / plan the user points at; check that the names you will lean on still exist in the repo, unless the user says the research already did. Separate measured numbers from inferred ones and keep them separate in the doc.
   *Done when:* you can state in one paragraph each: the outcome the user gets, today's process and its pain, the hard constraints.
2. **Load the house style.** Read `references/skeleton.md` in full. Then fetch one live exemplar from Outline for voice (`mcp__plugin_cl-outline_outline__fetch`, `resource: document`, any of `pin-e8pymlXIsk`, `api-OYKIQrIvi8`, `mini-app-aYaaDakBiG`). Take its voice and rhythm, not its diagrams — the exemplars predate the kit and still carry mermaid. If Outline cannot be reached, continue on the skeleton and say so in the report.
   *Done when:* the skeleton is in context and you have either one exemplar or a line for the report.
3. **Decide what to decide.** List every open item. Each goes to exactly one place: a decision you make now (→ a 取捨 section), or a fact only an external party holds (→ 未決問題 with 負責 and 何時要答案). Product-process choices — the entry shape, a name, a key namespace — are yours to make. A decision is a choice between approaches someone could argue for; a parameter value (three retries, every 15 minutes) is not — state it with its reason in 設計. A decision that **changes something the spec already settled** is not yours: keep the spec's version in the doc and raise the conflict in the report. What the spec settled gets its own 取捨 section only if a reviewer could still contest it; otherwise it is a row in the 前提 table.
   *Done when:* 未決問題 has at most five rows, none author-decidable, and you hold a list of every decision you made that the spec did not.
4. **Storyboard the diagrams, then draw them** — before any prose. Follow [`references/diagrams.md`](references/diagrams.md): list the diagrams in meeting order with one claim each, copy `scripts/diagram_kit.py` and `scripts/gen_template.py` into `<doc dir>/diagrams/`, draw, render to SVG and PNG, and look at every PNG.
   *Done when:* `python3 gen.py` prints no `TALL` line and you have opened each PNG and seen no clipped or overlapping text.
5. **Write the doc around the diagrams**, in skeleton order, in 繁體中文 unless asked otherwise, to `docs/plans/<topic>/YYYY-MM-DD-design.md` (or the repo's plan tree). Images are local paths (`![claim](diagrams/NN-name.png)`), the claim identical to the one in `gen.py`. Prose is brief and to the point: keep what the reader needs to judge the decision, cut restatement of what the diagram already shows.
   *Done when:* every section in the skeleton is written and the file is saved.
6. **Check — you do not grade your own doc.**
   - `python3 scripts/check.py <doc>` until it prints `PASSED`. A revision passes `--baseline <copy made before editing>` instead, so only what the revision broke fails ([`references/revise.md`](references/revise.md)).
   - Then a **cold read**: dispatch a fresh-context subagent with only the doc path and the diagrams directory — no spec, no summary of the design. Ask it to (a) explain from zero what is being built, how it works and which decisions were made, (b) list where it had to guess, (c) name any diagram whose claim the picture does not show. Each guess is a missing diagram or a missing sentence: fix it.
   - After fixes that touch a diagram or a 取捨 section, re-run `check.py` and have the same reader re-read those parts. Two re-reads at most: stop when what is left is wording rather than something the reader could not work out, and put the rest in the report. If you cannot dispatch a subagent, say in the report that the cold read did not happen.
   *Done when:* `check.py` prints `PASSED` and the last cold read found nothing it had to guess in the parts you changed — or the report says exactly what was changed after the last read.
7. **Report, then publish only on the user's go.** Report: file paths, `check.py` result, cold-read result, the decisions you made that the spec did not, any conflict with the spec, anything unverified. Ask which targets to publish — Outline, the meeting walkthrough, or both — and follow [`references/publish.md`](references/publish.md). The walkthrough HTML may be built locally before the go; uploading or publishing anything may not.
   *Done when:* the user has the URLs they asked for, or has said not to publish yet.

## Red flags — STOP

- Wrote prose before the diagram storyboard existed
- A diagram whose alt text is a label (「系統架構圖」) instead of a claim
- A ```mermaid fence in the finished doc, or a PNG you rendered but never opened
- Edited `diagram_kit.py` to fit one diagram
- 設計 contains a path, a `.py`／`.tsx`／`.go` name, a SQL block, or an 「實作時要注意」 list
- A 取捨 section without **選擇：**, 不做, 先例, or its bold closing sentence
- 未決問題 has more than five rows, or a row that starts with 「要不要」／「用哪一種」
- `REQ-`, `#1234`, `PR1`, `Task 3`, 估點／工時, or a PR-splitting sentence anywhere in the body
- Called the doc done on your own read, or re-checked nothing after fixing review findings
- Edited the walkthrough HTML by hand, or uploaded／published anything without the user's explicit go

## Rationalization table

| Excuse | Reality |
|---|---|
| "Mermaid is faster and the renderer handles it" | Mermaid's layout is what the team rejected: black boxes, broken wrapping, a page that needs a network to draw. The kit exists so the picture is designed, not auto-laid-out. |
| "The diagram is obvious, a label is enough" | The alt text is the headline on the meeting page. A label makes the room work out the point; a claim tells them what to check the picture against. |
| "Time is short, I'll write the text first and add diagrams after" | Then the diagrams illustrate the prose instead of carrying the argument, and half get dropped. Storyboard first; the prose gets shorter because of it. |
| "The prose can be cut to captions — the diagrams carry it" | No. Why, cost and the deciding number are not drawable. Short and to the point, not absent. |
| "This template almost fits, I'll tweak the kit" | Every doc copies the kit; an edited copy forks the house look. Write the shape in gen.py. |
| "I ran check.py and re-read it myself, that's the check" | You know what you meant. The cold reader does not, and that is the point. |
| "I fixed what the reviewer found, no need to look again" | The fix is new, unreviewed text. Re-run check.py and have the changed parts re-read, or say it is unverified. |
| "The spec's choice is worse, I'll quietly write the better one" | A doc that contradicts the agreed spec ambushes its owner in the meeting. Keep theirs, raise yours in the report. |
| "I'm not sure, so I'll list it under 未決問題" | If you could decide it with what you have, decide it and write 選擇. 未決問題 is for facts only an external party holds. |
| "These three choices are small, one 取捨 section for all of them" | One decision per section, however small. A merged section hides which one a reviewer is pushing back on. |
| "Four reviewer points is fine, they're all important" | Three. Keep the ones where a wrong call is costly; the rest already live in 取捨. |
| "The walkthrough is just HTML, I'll fix this typo in it" | It is generated. A hand edit is gone at the next build and the two copies now disagree. Fix the markdown or gen.py and rebuild. |

## Pairs with

- **nl-grill** before it: agree the problem and the approach; this skill turns the agreed spec into the review doc.
- **nl-domain-modeling**: glossary and ADRs; a 取捨 section may cite an ADR, not replace it.
- **plan.md / nl-plan-to-tickets** after it: tasks, PR order, tickets. The doc states technical dependency order only (上線與驗證), never PR codes.
- `write-design-docs` (generic Malte Ubl guidance) and `doc-coauthoring` answer the same request with a generic template; for house-style docs this skill supersedes them.
