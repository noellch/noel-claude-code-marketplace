---
name: design-figure
description: Use when the user asks for a figure, diagram or visual page that explains how code is structured or what a design change does — 畫圖給我看, 現況跟改完後的圖, 架構圖, 路徑圖, before/after — or says a figure you drew is unclear — 看不懂這張圖, 這格是什麼, 寫清楚. Not for charts of numbers (dataviz) or the mermaid inside a design doc (nl-design-doc).
---

# Design Figure

## Overview

The reader will take the figure as their mental model of the code and repeat it to others in a meeting. So it has to be **true to the code** and **readable without you in the room**.

- **Trace before you draw** — the code decides what is on the figure. A plan, a doc, and what you said earlier in this session are leads.
- **One box = one unit of code** — a class, function or service is one shape; the steps it performs go inside that shape.
- **Show, don't gloss** — a term is explained by one worked example drawn where the term first appears, never by a glossary.
- **Fresh eyes** — when the reader cannot read a figure you drew, it gets redrawn, not annotated.

Reader, unless you know better: a frontend engineer. Backend, infra and data words are not shared vocabulary.

## Steps

1. **Trace.** Read the code for every path the figure will show. Note, per path and per step, which unit of code does it (`file:line`). Where the plan or your own earlier statement disagrees with the code, the code wins: draw the code and list the mismatch.
   *Done when:* every shape you are about to draw has a `file:line`, and every mismatch is written down to report.
2. **Map shapes to code.**
   - One unit of code is one shape. If one class builds, wraps and sends, that is one box with three steps inside — three sibling cells read as three things.
   - Code shared by several paths is one shape spanning those paths.
   - The label on a shape is its name: the plain name the reader would say plus the real identifier (`LINE 模組 SendLineMessageService`). A bare category (模組, Service, 自己做) is not a label.
   - 現況 and 改完後 use the same rows in the same order, so the change is the only thing that moves.
   *Done when:* pointing at any shape, you can name the one class or function it stands for, and it carries that name.
3. **Show the terms.** List every word on the figure the reader did not give you. Each gets one worked example drawn at its first use: a made-up person, the input, the output (`嗨 <$var:name>` → `嗨 小美`). Two things the reader could confuse get two examples side by side. No glossary, no definition list; prose is at most one sentence plus a caption per figure.
   *Done when:* no term on the figure lacks a drawn example, and deleting every paragraph would lose nothing the figures don't already show.
4. **Look at it.** Render the page and look at every figure in full (scroll a figure that scrolls): wide and narrow, light and dark when the page has both. Any edit, however small, makes every earlier look stale.
   *Done when:* for each width and theme, your last look is newer than your last edit — or the report names that width or theme as "not looked at after the last edit".
5. **Report.** Where the page is; the plan-vs-code mismatches; which examples you invented; what was not verified. If the figure overturns something you told the user earlier, say which statement was wrong.

## When the reader says a figure is unclear

「看不懂」「這格是什麼」「寫清楚」「這是三個東西嗎」 about a figure you drew means the shapes are wrong, not that words are missing. Go back to step 1 and redraw. Do not rename a few labels and add text beside the figure.

If it is the second such complaint, or the session is long, hand the redraw to a **fresh-context** agent: give it the code location, the plan, the current page, and the reader's words verbatim — not your reasons for the current layout. Then check its claims against the code and do step 4 yourself before showing it.

## Red flags — STOP

- Drawing a path from the plan, a summary, or memory without having opened its code this turn
- A shape labelled only 模組 / Service / 自己做 / handler
- One class or function drawn as several sibling cells
- A 名詞 / glossary / definition list, or a paragraph that explains what a box means
- "Fixed" a comprehension complaint by editing labels and adding text
- Calling the page done after one screenshot, or with an edit newer than your look at some width or theme

## Rationalization table

| Excuse | Reality |
|---|---|
| "寫清楚 means add definitions" | The reader asked what the boxes are. The glossary version got 「不要用寫的，直接畫在圖裡」. Answer on the boxes. |
| "The columns are steps, so one cell per step is accurate" | Three cells read as three things: 「你這樣好像是三個不同的？」 The owner is the shape; steps go inside. |
| "The heading and legend already say which module" | 「模組是什麼模組？」 The name goes on the shape. |
| "I traced this path earlier in the session" | Earlier statements were wrong more than once. Re-open the code; say what you overturn. |
| "The layout was just redone, a small patch is enough" | Three rounds of patching lost to one fresh redraw that took five minutes. |
| "No time — one wide screenshot will do" | Every baseline run skipped narrow, dark, or the last edit. Look, or say what you did not look at. |
| "I only moved a label after the screenshots" | A moved label or three changed words is what wraps or overflows at the other width. Both runs that said this re-looked at one viewport only. |

## Pairs with

- **nl-explain** — the same reader, for text; this skill is for figures.
- **nl-design-doc** — figures inside a house-style design doc follow that skill's layout; steps 1–3 here still apply.
- When the page ships as an artifact, read the artifact `guide` design and diagrams topics before styling.

Evidence behind these rules (for editing this skill, not for running it): [REFERENCE.md](REFERENCE.md).
