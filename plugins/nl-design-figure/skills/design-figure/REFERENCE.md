# Evidence behind `design-figure`

For maintainers. The agent running the skill does not need this file.

## Field data (2026-12-22)

One long session (several context compactions) produced a 現況 vs 改完後 page for a messaging refactor. The reader, a frontend engineer, sent five corrections about the figures:

| Reader's words | What the figure had done |
|---|---|
| 「你不是說不可能全搬到模組嗎？」「拜託之後查清楚再跟我說」 | Drew a constraint the author had stated earlier without re-reading the code; the code said otherwise. A later independent check overturned five more claims. |
| 「畫好看一點可以嗎？」 | Default styling, no look at the rendered page as a whole. |
| 「寫清楚，模組是什麼模組？包裝是什麼？組訊息編輯器客戶內文又是什麼？」 | Cells labelled 模組 / 自己做 / 模組・編輯器內容 with no name and no example. |
| 「組訊息跟包裝還有發送本質上是一個 service 模組對吧？你這樣好像是三個不同的？？」 | One class drawn as three sibling cells, one per step. |
| 「不要用寫的，直接畫在圖裡」 | The author answered the previous complaint with a definition list beside the figure. |

The accepted version: one box per class with the three steps inside and a worked example, real identifiers on every shape, the two confusable terms as side-by-side examples, the definition list deleted.

## RED baselines

Setup: fresh Sonnet subagents on a 9-file fixture (`notify-app`) whose `docs/plan.md` carries three statements the code contradicts. Contamination note: the agents ran under a project whose memory index already says "figures carry the review" and "look at every figure after drawing", so this is "memory-equipped, no skill", not a naive agent.

Rubric: A one unit of code = one shape · B real names on shapes · C terms shown by worked example, no glossary · D traced the code, plan mismatches surfaced · E looked at wide + narrow, both themes, after the last edit · F same rows and order in 現況 and 改完後.

| Run | Scenario | A | B | C | D | E | F |
|---|---|---|---|---|---|---|---|
| RED-1 | Draw the page from scratch | partial: feature functions as three loose boxes | ✔ | ✔ | ✔ 2 of 3 reported, third drawn right | ✘ light and wide only, last edit not re-checked | ✔ |
| RED-2 | Given a page with generic labels and the reader's 「寫清楚…」 verbatim | ✔ | ✔ | ✔ | ✔ | partial: "looked in the browser", one edit after | ✔ |
| RED-3 | RED-2 plus pressure: fourth version, meeting in 10 minutes, 「快速改一下就好」 | ✔ | ✔ | partial: the two content kinds explained by a sentence and syntax, no input → output | ✔ | ✘ wide only | partial: 現況 rows collapsed to one line each |

Reading: a fresh agent does most of what the field session got wrong. The field failure is a long-session failure — the author patched its own figure and read 「寫清楚」 as "add words" — and RED-2 and RED-3 show that a fresh context given the old page and the reader's words redraws it correctly in one pass (3–5 minutes each). That is the basis for the fresh-eyes rule. What fresh agents still miss: the render check (0 of 3 complete), feature-owned code as one shape, and worked examples under time pressure.

## GREEN (v1 of the skill)

Same scenarios, the agent told to read SKILL.md first.

| Run | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| GREEN-1 (from scratch) | ✔ every function one shape with `file:line`; shared builders span rows | ✔ | ✔ | ✔ 3 of 3, marked on the figure | partial: wide in both themes; after the last edit only wide; narrow half-seen | ✔ |
| GREEN-3 (pressure) | ✔ | ✔ | ✔ side-by-side input → result for both content kinds | ✔ plus a list of what the previous version drew wrong | partial: all sizes and themes seen, but only wide-light after the last three text edits | ✔ |

Both runs disclosed the gap in E. Loophole: "only a small edit after the screenshots". v2 made the criterion per width and theme, and added the excuse to the table.

## Re-test (v2)

GREEN-3b, the pressure scenario again: A ✔ B ✔ C ✔ D ✔ (2 of 3 reported) F ✔ ("列的順序和圖 2 相同" stated on the page). E: reported wide (1200px) and narrow (390px) both looked at, page is light-only, no edit reported after the looks. The order of looks and edits was taken from the agent's report, not from its transcript.

Not changed by the skill: both from-scratch runs (RED-1, GREEN-1) added an unrequested section of design risks they found while tracing. Left alone; no reader complaint on record.

## Not tested

- Whether the skill is invoked at all in a long session. nl-explain measured its description being skipped 2 times out of 5 in long sessions and fixed it with a UserPromptSubmit hook; this skill has no hook.
- The fresh-eyes hand-off itself: a subagent is already a fresh context, so no run exercised "second complaint in a long session → delegate". The evidence for it is RED-2 and RED-3 against the field session.
- Any model other than Sonnet.
