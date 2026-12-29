# Revising an existing design doc

A revision changes one decision or fact and must leave every place that states it in agreement. It is not a rewrite: sections you do not touch keep their shape, including shapes this skeleton would not produce.

## Steps

1. **Establish the current text.** Copy the local file to the scratchpad before touching it — that copy is the baseline for `check.py`. Read the local file and `publish.json` beside it; a doc from before `publish.json` keeps its Outline URL in the metadata table at the top. A doc that exists only on Outline: fetch it and save it as the local file first. If the doc was published to Outline, fetch the live document, its comments and its change history. Write the fetched markdown to a temporary file (Write tool) and **diff it against the local file** — a diff, not a read-through; image links and markdown escaping will differ, the wording must not.
   - A difference that originated on Outline is the owner's hand edit. Bring it into the local file as it is. Never restore something they removed (a deleted 一句話 or metadata table stays deleted).
   - Each unresolved comment is either answered by this revision or listed in the report. Do not reply or resolve on Outline.
   - The user mentioned comments or hand edits and you find none: say so at the top of the report with what you searched, and carry on from the local text.
   *Done when:* local text equals live text apart from image links, and you hold the list of open comments.
2. **Find every statement of what is changing.** Grep the doc for the terms of the old decision. Expect it in: the 前提 table, a 條線 and its diagram, the lifecycle or failure diagram, its 取捨 section, 整體代價, 跨領域考量, 上線與驗證, the reviewer items — and in diagram claims.
   *Done when:* you have a list of locations, each marked change or unaffected.
3. **Diagrams first.** Change `gen.py`, redraw by prefix, open each redrawn PNG ([`diagrams.md`](diagrams.md) §3–4). A changed decision gets a contrast diagram — redrawn if it had one, added if it did not: it is what the meeting is about.
   - The doc's `gen.py` carries its own copy of the drawing helpers (written before the kit): keep the file and add your diagrams to it. Replace its helpers with `from diagram_kit import *` only when a walkthrough is wanted, then redraw everything and confirm the other SVGs differ only by the `step` groups.
   - Images are Outline links: when the PNGs exist beside the doc, or a walkthrough is wanted, point every image at its local path and record the attachment ids in `publish.json` so publishing reuses them. With no local files, draw only the diagrams you change and say in the report that the doc has mixed image sources.
   - `diagram_kit.py` is not yours to change, here either.
4. **Rewrite the decision's 取捨 section** in the skeleton's order. The old choice becomes an alternative, with its best case stated fairly; the alternative that was already there stays beside it. Directly under **選擇：** add one line: 「YYYY-MM-DD 改：原本選…，因為…改選…。」 State what the evidence is and whether you verified it or were told it.
5. **Update the rest of the list from step 2**, then the reviewer items: the changed decision is one of the three (replace the least costly one). Update 最後更新 if the metadata table exists.
6. **Leave what you did not come to change — but say what will embarrass the presenter.** Violations of the skeleton that predate this revision (six open questions, a path in 設計, a 取捨 without 先例) are listed in the report with a one-line fix each; fix them only if the user asks. A pre-existing **diagram that contradicts the doc** goes first in the report: it will be on screen.
7. **Name what else now disagrees.** plan.md, tickets or a handoff that still state the old decision: list them in the report. The design doc changes first; the others follow on the user's word.

Then return to SKILL.md step 6 with `check.py <doc> --baseline <the copy from step 1>`: what already failed before you started prints as `old` and goes in the report; `PASSED` means the revision added no failure. Tell the cold reader "this is a revision" and nothing about what changed: whether it can tell, and whether it finds the old behaviour anywhere, is the test.

## Report additions for a revision

- What differed between Outline and local, and how each difference was resolved.
- Open comments: answered by this revision ／ still open.
- Decisions you had to make to complete the change that the user did not specify.
- Pre-existing violations found and left.
- Other documents that still state the old decision.
