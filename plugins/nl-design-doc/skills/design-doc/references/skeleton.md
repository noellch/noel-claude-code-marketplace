# House-style skeleton

Section order of the team's design docs. Headings are the exact strings to use; fixed opening phrases are quoted as they appear. Sections marked (optional) are included only when the topic has that concern. Where a section names a diagram, the diagram comes first under its heading and the prose follows; how to draw it is in [`diagrams.md`](diagrams.md).

## 0. Metadata table (optional)

| | |
|---|---|
| **狀態** | Draft — 徵求 review |
| **作者** | … |
| **最後更新** | YYYY-MM-DD |
| **背景資料** | what reviewers can open: the Slack thread, the research file's repo path, the POC — never a ticket id |

## 1. `## 一句話`

One paragraph: what the user or caller gets, and one **bold** property that defines the design (the channel is free; the backend only stores and never judges; operations fill three fields and never touch a file).
*Criterion:* no table, class, API path or service-internal name.

## 2. `## 使用者會看到什麼` ／ `## 前端會怎麼用` ／ `## 營運會怎麼用`

Opens with 「先看結果，因為它決定了後面所有的設計。」 (or 操作／呼叫方). Then the **user-flow diagram**, or an ASCII mock of the screen or message, or the API calls in order. Then `### 這些限制推導出設計的形狀` (or 前提／分工): a table 前提 | 導致的設計, one row per hard constraint, at least three rows.
*Criterion:* every row's right-hand cell names a choice that appears later in 設計 or 取捨.

## 3. `## 為什麼要做`

Today's process and its pain, two or three short paragraphs; what prior work this builds on (a POC, a shipped phase one). Lead with the user, not with code facts.

## 4. `## 現有系統長什麼樣`

The **current-system diagram** at service granularity — front end, back end, stores and what each holds, external systems — then 「N 個關鍵事實：」 numbered, each starting with a **bold** clause. These are the facts the design leans on: what exists, what is missing, what cannot change. Mark each as measured or inferred when it is not obvious which.

## 5. `## Goals` ／ `## Non-Goals`

Two separate headings. Goals: bullets stating observable outcomes. Non-Goals: each bullet starts with a **bold 不…** sentence, then one line on why or where it goes instead.

## 6. `## 設計`

- `### 第一條線：…`, `### 第二條線：…` — one per flow (the setup, the scheduled job, how the other service receives it), each with exactly one diagram and prose on why this mechanism (「為什麼是輪詢：…」).
- `### 一個X的生命週期` — the **lifecycle diagram**.
- `### 資料上只加…` — what is stored, in words: 「新增一張表，一列一個…」「既有表加兩個欄位」; what is deliberately not stored and why.
- `### 失敗就…` — the **failure diagram**: 情境 A／B／C, each chain ending in a ✓ line stating the guarantee.
- (optional) `### 為什麼一定要改X` for a constraint readers will question.

*Criterion:* zero file paths, module or class names, SQL, config keys, test names, or 「實作時…」 lists. Service, product and table names are fine (Rubato, Journey, 落地表); what a module is called is not. If a reader needs a path, it belongs in plan.md.

## 7. `## 整體代價`

What this design costs as a whole, before the individual trade-offs: three to five bullets, each a **bold** cost and one line on who pays it and when (a new table to keep in sync; one more scheduled job to watch; a day of delay the user will notice). Costs only — the benefits are the rest of the doc.

## 8. `## 替代方案與取捨`

Opens with 「這一節是本文件的重點。以下每個決定都有合理的另一種做法。」 One `###` per decision, heading = the question in plain words (「查 view 還是查實體表」「排程要跑在哪裡」). Body order:

1. The **contrast diagram** (未採用 on top, 採用 below) for every decision a reviewer could push back on.
2. **選擇：…。**
3. The alternative with its best case, stated fairly (why someone would pick it).
4. 「不做：…」 — what happens if this decision is not taken at all and things stay as they are. One sentence.
5. Why not the alternative — facts; numbers only when they decide it.
6. 「先例：…」 — where the product already does it this way, or 「先例：無，這是新做法」 plus why that is acceptable here. One line. Take it from the research or the repo; if you were told not to look and the inputs name none, write 「先例：未查」 and list it in the report — do not invent one.
7. 「代價：…」.
8. One bold closing sentence, alone on its line: the verdict (「**以一點點鎖的成本，換可讀、可測的合併邏輯。**」), or 「**這個決定可以反悔。**」 when the choice is cheap to undo — then say before it what reversing costs.

## 9. `## 跨領域考量`

`###` subsections, only those that apply: 安全與隱私 ／ 可靠性 ／ 可觀測性 ／ 資料保留 ／ 容量 ／ 已接受的誤差 ／ 外部依賴. 外部依賴 is always a table 項目 | 狀態 with ✅ done ／ ⬜ pending and the owner or date in the cell. This is the section most likely to turn into a wall of text: a subsection that describes a flow or a boundary (who can read what; what is retried and what is dropped) gets a diagram. No test-file names; no PR-split sentences.

## 10. `## 上線與驗證`

- The **rollout-order diagram**: which service or layer goes first and what gates the next step (「A 服務改動需先於 B 部署」), who gets it first.
- 「回滾：…」 — how to turn it off, and what is left behind when you do.
- 「怎麼測：…」 — what is exercised before it reaches users, in words (a staging run against one brand; a dry run that writes nothing).
- 「怎麼知道做對了：…」 — the metric or observation that shows each Goal was met, and the one that shows it broke something.

Technical dependency order only, pointing at plan.md for tasks. No PR codes, ticket ids or sizing.

## 11. `## 未決問題`

Table 問題 | 影響 | 負責 | 何時要答案. At most five rows. Only facts an external party holds: vendor behaviour, a production limit, a product owner's acceptance of a trade-off the doc already states. Rows starting 「要不要」「用哪一種」 are decisions — move them to 取捨.

## 12. `## 想請 reviewer 特別看的地方`

Exactly three numbered items. Each: **bold claim** (the decision) + one question (「這個取捨可以接受嗎？」「夠嗎？」). On a revision, the changed decision is one of the three.

## Separators and voice

- `---` on its own line between top-level sections; Goals and Non-Goals stay together without one. No H1 (Outline stores the title separately).
- Numbers in prose only when they decide something (18 倍；30 秒只夠 100 則).
- Write people's names and partner systems, not role abbreviations.
- Plain engineering tone: facts, trade-offs, costs. No slogans, no marketing adjectives.
- Brief and to the point. A paragraph that repeats what its diagram shows goes; a sentence that says why, what it costs, or which number decided it stays.

## What `check.py` cannot see

The script covers the mechanical rules (sections and order, separators, image files, alt text against the `DIAGRAMS` claim, 取捨 parts, 前提／整體代價／未決問題／reviewer counts, banned ids). Left to you and the cold reader:

| Check | Target |
|---|---|
| 一句話 names a table／class／service internal | 0 |
| Every 前提 row's design choice appears later | yes |
| Same actor has the same name and colour in every diagram | yes |
| Each diagram shows what its claim says | yes |
| 未決問題 rows the author could have decided | 0 |
| Decisions that differ from the spec are in the report, not only in the doc | yes |
