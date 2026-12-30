# Claude Code Marketplace

Claude Code plugins by [noellch](https://github.com/noellch).

> All plugins in this marketplace use the `nl-` prefix (noellch).

## Installation

```bash
/plugin marketplace add noellch/noel-claude-code-marketplace
```

## Available Plugins

### nl-agents

Single-purpose role agents for the nl-* development workflow. Agents only, no skills.

```bash
/plugin install nl-agents@noel
```

- `nl-agents:researcher` — one research question → a findings file with file:line evidence (no Edit, no Bash)
- `nl-agents:implementer` — one task brief → commits + a report file, test-first (cannot dispatch other agents)
- `nl-agents:reviewer` — brief + report + diff → two verdicts, spec compliance and code quality (read-only)
- `nl-agents:verifier` — acceptance criteria → PASS / FAIL / CANNOT VERIFY per criterion from commands it runs itself, overall PASS / FAIL / INCOMPLETE (no Edit, no Write)
- `nl-agents:code-reviewer` — a whole PR or branch + the nl-code-review procedure → one review in that procedure's format (no Edit, no Write, cannot dispatch; posts nothing)
- `nl-agents:architect`, `nl-agents:operator` — design decisions → one proposal file each (and one response file after the critique), one option per decision, from the structural and the production lens (read-only on code)
- `nl-agents:critic` — the proposals → one critique file: failure scenario, hidden cost and unverified assumptions per option, any simpler option nobody proposed; names no winner
- `nl-agents:plan-reviewer` — plan + research (+ `decisions.md`) + code → READY / REVISE: what fails if the plan is followed as written, and which decisions belong to you (read-only)
- `nl-agents:cold-reader` — one document and its figures, no background → a retelling, where it had to guess, contradictions, figures that do not show their claim (Read only)
- `nl-agents:refuter` — one investigation report + where the evidence is → HOLDS / PARTLY / REFUTED / INCOMPLETE: what the stated cause cannot explain and what the fix leaves uncovered (no Edit, no Write; proposes no fix)
- `nl-agents:design-checker` — one running page + its design → DIFFERS / INCOMPLETE / MATCHES: broken layout, mismatches by severity and differences to confirm, each with measured values (no Edit, no Write; needs the page running)
- Dispatched automatically from each agent's description, or by name; the three discussion agents are named by `nl-research-plan-execute`'s DECIDE step, and `code-reviewer` by `nl-code-review` (it needs the procedure path, so dispatch it through that skill). `plan-reviewer` is named by `nl-research-plan-execute`'s Plan Review step. `cold-reader` is named by `nl-design-doc`'s check step. Design in `docs/specs/2026-12-24-role-agents-design.md`

### nl-asana-ticket

Asana ticket creation and issue investigation for Crescendo Lab.

```bash
/plugin install nl-asana-ticket@noel
```

**Skills:**

| Skill | Trigger | Description |
|-------|---------|-------------|
| `asana-ticket` | "create ticket", "open bug" | Standardized ticket creation with project routing and custom fields |

Issue investigation moved to `nl-handle-issue` (1.2.0); the former `analyze-issue` skill is gone.

### nl-audit

Whole-repository health audit — weaknesses, optimisation leads, and vulnerable/outdated/unused dependencies. A grep count is a lead, not a finding; coverage is declared before the scan; every finding is scored by a fresh agent before it reaches the report.

```bash
/plugin install nl-audit@noel
```

- User-invoked: `/nl-audit` on the repo to review end to end; self-contained (no other skill called, subagents via the Agent tool)
- Phase 0 reads CLAUDE.md / AGENTS.md / docs guides and CI config first, then writes the already-enforced list, the lens list, and the out-of-scope list before any scan
- Phase 1 runs the dependency commands for the stack (pnpm / pip / Go): vulnerable, outdated, unused — each row carries direct?, prod-path?, reachable?; "from memory" is not a row
- Phase 2 lenses in parallel subagents: security, hotspots, quality, tests-ci, build-ops; every finding has severity, evidence tier (實證／讀碼／推測), decisive `file:line`, recommendation, effort
- Phase 3 fresh-agent triage scores 0–100; ≥ 50 is a finding, 25–49 goes to 未驗證, never silently dropped; pre-existing is not a false positive
- Report in 繁體中文 to `~/.nl-audit/<repo>/<date>.md`, never inside the repo

### nl-code-review

General-purpose code review — convention discovery first, every read at the PR head, severity and tier from fixed tables, optional one-shot posting as inline PR comments.

```bash
/plugin install nl-code-review@noel
```

- `/code-review {PR | branch} {--post?}` — PR mode via `gh`, Local mode via `git diff`; reads, greps and tests run at `head` in a throwaway worktree, never on whatever branch is checked out
- In an orchestrating session the review itself is dispatched to `nl-agents:code-reviewer` when the nl-agents plugin is installed (without it, to the agent type you would pick anyway); resolving the target and posting stay in the main thread
- Mandatory convention discovery before any code: CLAUDE.md at head (with `@file` imports), tech stack, what CI actually enforces, PR intent, existing review threads
- Severity → Tier tables instead of gut feeling; BREAKING needs a cited broken call site, unknown external consumers go to Unverified Claims and Needs Discussion
- PR-description claims are verified, absence needs two independent searches, tests are run at head and reported as run or not run
- `--post`: one review with in-diff anchored inline comments, `suggestion` blocks applied and typechecked before posting, event `APPROVE` when no Blocking or Should fix survives verification, otherwise `COMMENT` (Request Changes stays human); each comment leads with its tier emoji — 🛑 Blocking, 🔧 Should fix, 🧹 Nit, 📝 Context; choices the author must make go under 需要決定, unmet merge prerequisites under 合併前置
- Re-review after the author answers: reads only the diff since your last review, closes each old thread as fixed / accepted / still open, approves when nothing is open

### nl-design-doc

Review-ready design docs in the team's house style, built for a one-hour review meeting with a room that has no context — diagrams first, each carrying one claim; 設計 describes mechanism not module; every decision gets a 取捨 section with a verdict; a walkthrough page presents it one diagram at a time.

```bash
/plugin install nl-design-doc@noel
```

- Model-invoked on 「幫我寫設計文件」／design doc requests: a new doc from research or a spec, a revision of a published one, or the meeting walkthrough
- Diagrams are storyboarded before any prose and drawn with the bundled kit (hand-laid-out SVG → PNG, no mermaid); every PNG is opened and checked
- "Decide what to decide": author-decidable choices become **選擇：** sections; a choice that overrides the spec is raised, not written in; 未決問題 ≤ 5 rows
- Skeleton adds 整體代價 and 上線與驗證; every 取捨 states what doing nothing costs and the in-product precedent
- `check.py` for the mechanical rules, then a cold read by `nl-agents:cold-reader` (a fresh-context subagent when nl-agents is not installed), who re-reads whatever was fixed afterwards — the author does not grade the doc
- Revision path: diff against the live Outline text, keep the owner's hand edits, update every place that states the changed decision
- Publishes only on the user's go: Outline (PNG attachments) and/or a self-contained walkthrough artifact built from the same markdown and SVGs

### nl-handle-issue

Single entry point for issue resolution — classifies scope (small/medium/large), orchestrates the right workflow, and ensures every step from investigation to delivery is completed.

```bash
/plugin install nl-handle-issue@noel
```

- Classifies scope from intake signals: Quick Fix / Investigate & Fix / Plan & Build, plus No code change once the cause turns out to be elsewhere
- Mandatory Investigation Report in two parts: a plain-words part you can decide from (what happened, how sure, the fix with its cost and alternatives, your call), then the evidence (absorbs the former `nl-asana-ticket:analyze-issue`)
- Closes its own gaps before reporting: whatever can be checked read-only is checked, and what is left says why and who can settle it
- Pure router: delegates to `nl-debug`, `nl-research-plan-execute`, `nl-verify`, `nl-create-pr`
- Second opinion before you see the report: `nl-agents:refuter` tries to refute it when someone else already named the cause, when confidence is not High, or when the fix is hard to undo (a general-purpose agent when nl-agents is not installed)
- Re-scopes in both directions once the investigation lands
- Drafts a short reply to the ticket or thread, posted only when you approve the text
- Never auto-commits — waits for user instruction

### nl-pr-comment-resolve

Resolve PR review comments with structured workflow: fetch, evaluate, implement, commit, and reply with commit SHA links.

```bash
/plugin install nl-pr-comment-resolve@noel
```

- Batch confirmation — present all comments, ask once which to handle/skip
- Per-comment evaluation — assess correctness before blindly implementing
- Atomic commits per fix with comment ID reference
- Reply to specific comment with clickable commit SHA link

### nl-research-plan-execute

Structured feature development workflow combining codebase research, annotated planning with human review cycles, and subagent-driven execution with dual review gates.

```bash
/plugin install nl-research-plan-execute@noel
```

- Research phase: deep codebase exploration before planning (three parallel `nl-agents:researcher` when the nl-agents plugin is installed)
- Design discussion before the plan: decisions that are costly to reverse go to `nl-agents:architect` / `operator` / `critic` (propose, attack, respond once); you pick from a comparison table
- Scope check before research: goal, for whom, out of scope — asks when "for whom" would be a guess, routes a rough idea to `nl-grill`
- Plan review before you see the plan: `nl-agents:plan-reviewer` checks it against the research and the code, Must fix items are confirmed and fixed (two reviews at most), and what only you can decide is handed over unanswered
- Annotated plan with human review/approval cycle
- Retro: fix rounds, BLOCKED, plan edits, final-review findings, verify failures and user corrections are logged to `retro.md` as they happen; after verification each is traced to the step that could have caught it, with counts
- Subagent-driven execution with code review between tasks

### nl-resume

Answers 「下一步？」「進度？」 like a standup instead of a report — where it stands, who it waits on, and the one thing to do now.

```bash
/plugin install nl-resume@noel
```

- Model-invoked on 下一步／進度／做到哪, and on 「讀 X 相關文件」 at the start of a session
- Warm (work happened in this session): answers from the session, re-checks only what can have changed
- Cold: memory note, newest handoff, the status it points at — then every state the next step rests on is looked up, and stale docs are named
- One next step with its precondition, then 「之後還有 N 件」; the whole answer fits in 300 characters, checked by `count.py`
- Reads the project's own channel, thread or deck when the docs are behind; never infers from the user's own folders or other sessions
- Pairs with `nl-handoff`, which writes the doc this skill reads back

### nl-resource-digest

Deep analysis of public resources (URLs, articles, GitHub repos, tweets, tech news) with structured summaries, critical opinions, and actionable insights.

```bash
/plugin install nl-resource-digest@noel
```

- Summarize → Opine → Advise (three-layer analysis)
- Supports articles, blog posts, GitHub repos, tweets, tech news
- Triggers on "幫我整理", "summarize this", "分析這篇"

### nl-kb

Personal knowledge base workflow inspired by Karpathy's AI note-taking system: collect raw resources and compile into structured wiki.

```bash
/plugin install nl-kb@noel
```

**Skills:**

| Skill | Trigger | Description |
|-------|---------|-------------|
| `kb-collect` | "save to kb", "存到知識庫", `/kb-collect <url>` | Save URLs or session insights to `~/knowledge/raw/` |
| `kb-compile` | "整理知識庫", `/kb-compile` | Compile raw materials into structured wiki in `~/knowledge/wiki/` |

### nl-verify

Verification gate plus clean branch finishing — evidence before any completion claim, then structured completion options.

```bash
/plugin install nl-verify@noel
```

- Iron Law: no completion claim without fresh verification evidence (gate function + claim/evidence table)
- Red-green regression discipline; spirit-over-letter on success wording
- Finish menu: deliver (via nl-create-pr) / merge locally / keep / discard (typed confirm), with worktree provenance cleanup
- Plan-aware: verifies against `plan.md` acceptance criteria as the verify stage of nl-research-plan-execute

### nl-execute

Execute an approved plan via subagents — the execute stage of nl-research-plan-execute.

```bash
/plugin install nl-execute@noel
```

- Fresh implementer subagent per task; per-task review with two verdicts (spec compliance + code quality); broad final review
- Dispatches `nl-agents:implementer` and `nl-agents:reviewer` when the nl-agents plugin is installed; without it, picks the agent type as before
- File handoffs (brief / report / diff as files, never pasted context) + durable progress ledger that survives compaction
- Explicit model selection per dispatch; implementer status protocol (DONE / DONE_WITH_CONCERNS / NEEDS_CONTEXT / BLOCKED); no pre-judging reviewer findings
- Superpowers-free (pure git, no bundled scripts); hands the final review to nl-code-review and finishing to nl-verify

### nl-explain

Re-explain an agent's output when the reader says 「簡單說」/「看不懂」.

```bash
/plugin install nl-explain@noel
```

- Model-invoked on comprehension complaints (簡單說, 看不懂, 白話, 說到我理解, ELI5)
- Term inventory (drop / translate / define with a frontend analogy), mental model before findings
- Two shapes: status/decision skeleton (≤ 200 chars) vs mechanism timeline (≤ 800 chars), enforced by a bundled character-count gate (`scripts/count.py`); certainty tagged inline
- Second-round 「還是看不懂」 changes representation instead of shortening again
- Ships a UserPromptSubmit hook that tells the model to invoke the skill when the prompt ends in a short complaint — in long sessions the description alone was skipped 2 times out of 5

### nl-design-figure

Figures that explain code structure or a design change (現況 vs 改完後) to someone outside the area.

```bash
/plugin install nl-design-figure@noel
```

- Model-invoked on 「畫圖給我看」／現況跟改完後的圖／架構圖 requests, and when the reader says a figure is unclear
- Trace before you draw: every shape has a `file:line`; where the plan disagrees with the code, the code is drawn and the mismatch reported
- One box = one unit of code, labelled with its real name; terms are shown by a worked example on the figure, never a glossary
- A comprehension complaint means redraw, not annotate; on the second complaint or in a long session the redraw goes to a fresh-context agent

## License

MIT
