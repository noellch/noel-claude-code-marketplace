# 角色 agent 設計（nl-agents）

日期：2026-12-24　狀態：待核可

## 目的

讓開發流程中會被派出去的步驟，各由一個只交付一件事的 agent 負責。約束從「skill 裡的文字要求」移到「agent 定義裡的工具與 model 設定」，skill 只保留順序與關卡。

判準：約束能由 harness 強制時才做成 agent 定義（工具清單、model）。只是一段流程說明的東西留在 skill。

## 決策

| 決策 | 內容 | 理由 |
|---|---|---|
| 範圍 | 四個角色：researcher、implementer、reviewer、verifier | 這四個本來就是被派出去的工作，隔離有實質好處 |
| 不做成 agent | grill、plan 與 plan 的核可循環 | subagent 拿不到 AskUserQuestion，這些步驟要跟人來回 |
| 位置 | 新 plugin `plugins/nl-agents/agents/` | 與 `nl-*` skill 同來源，本機與雲端都會同步，不進團隊 repo |
| 觸發 | 依 `description` 自動調配，或直接點名 | 零散請求不必經過 skill |
| 順序與關卡 | 留在 `nl-research-plan-execute`、`nl-execute`、`nl-verify` | 不寫下來就是交給主 agent 臨場判斷，會漏關卡 |
| reviewer 形態 | 一個 agent，一份報告含兩個判定（spec、品質） | 沿用 `nl-execute` 現行的合併做法；拆成兩個 agent 會讓每個任務多派一次 |

## 角色規格

| 角色 | 輸入 | 唯一交付物 | 工具 | model |
|---|---|---|---|---|
| `nl-agents:researcher` | 一個研究問題、findings 檔路徑 | 一份 findings 檔（Findings／Not found／Open questions） | `tools: Read, Grep, Glob, WebFetch, WebSearch, Write` | sonnet |
| `nl-agents:implementer` | task brief 路徑、相依介面、報告檔路徑 | 目前 branch 上的 commit 加一份報告檔 | `disallowedTools: Agent`，其餘繼承 | sonnet |
| `nl-agents:reviewer` | brief、實作報告、diff 三個檔，加 global constraints | 一份 review：spec 判定、品質判定、無法由 diff 驗證的項目 | `tools: Read, Grep, Glob` | sonnet |
| `nl-agents:verifier` | 驗收條件清單、成品位置、已知的驗證指令 | 逐條 PASS／FAIL／CANNOT VERIFY 的表，附它自己跑出來的證據 | `tools: Read, Grep, Glob, Bash` | sonnet |

- implementer 用排除清單而不是允許清單，因為實作時要用到專案的 MCP 工具（例如查 library 文件）與專案 skill；排除 `Agent` 是為了不讓它再往下派工。
- frontmatter 的 `model` 是預設值，派工時的 `model` 參數仍可覆寫（`nl-execute` 的 Model selection 照舊適用）。寫死預設值的作用是：漏寫 `model` 時不會繼承到 session 的昂貴模型。
- 四個角色都不設 `memory`、`permissionMode`、`hooks`，原因見「已知限制」。
- 固定規則的來源：implementer 與 reviewer 的本體取自 `nl-execute/skills/execute/references/` 的兩份模板；verifier 取自 `nl-verify` Part 1 與 `model-dispatch.md` §7；researcher 與 verifier 的回報格式取自 `model-dispatch.md` §5。

## skill 接線（後續 PR，本次不做）

這個 repo 修改 skill 要走 `/nl-writing-skills` 的 TDD 流程，所以接線另開 PR。在那之前，四個角色只能靠自動調配或點名使用。

| 檔案 | 改動 |
|---|---|
| `nl-research-plan-execute` Phase 1 | 三個平行 research subagent 指定 `subagent_type: nl-agents:researcher`，各帶一個焦點與一個 findings 檔路徑；主對話照舊彙整成 `research.md` |
| `nl-execute` 步驟 1、5 | implementer 與 fix subagent 指定 `nl-agents:implementer` |
| `nl-execute` 步驟 4 | task reviewer 指定 `nl-agents:reviewer` |
| `nl-verify` Part 1 與 plan-aware 段落 | 主對話自己做過或調度過的工作，驗收派 `nl-agents:verifier`，只給驗收條件與成品位置 |
| `~/.claude/playbooks/model-dispatch.md` §2、§7 | 對照表加四列（本機檔案，不在這個 repo） |

接線時要定的兩件事：

1. **兩份派工模板先保留全文。** 模板與 agent 定義會有重複，但 `nl-agents` 沒安裝時 skill 仍可退回 `general-purpose` 加模板。試跑確認角色可用後，再另一個 PR 把模板縮成只有變動部分。
2. **verifier 的報告仍是 subagent 報告。** `nl-verify` 規定不能只憑 subagent 的成功回報下結論，所以主對話要檢查 verifier 的表裡每一列都有證據：指令加 exit code 加輸出，或讀檔核對的 `file:line`。缺證據的列當作未驗證。

## 已知限制

- **verifier 的「不能改檔」不是完全強制。** 它沒有 Edit 與 Write，但有 Bash，而 Bash 能寫檔。這一條靠工具限制加文字規則。要完全擋住得用 hook，而 plugin agent 的 `hooks` 會被忽略。
- **researcher 有 Write。** 用來落 findings 檔；它沒有 Edit 與 Bash，所以無法修改既有檔案的片段或執行任何東西，但仍能覆寫檔案，這一條靠文字規則。
- **reviewer 是四個裡唯一真正唯讀的。** 代價是它沒有 Bash，不能自己產生 diff；點名或自動調配時，主對話要先把 diff 寫成檔案再派它。
- **verifier 無法自己做 red-green 檢查。** 它不能還原修正來看測試變紅，所以「這個 regression test 擋得住該 bug」只在有可重現的紅燈證據時才判 PASS，否則是 CANNOT VERIFY。
- **plugin agent 會被忽略的欄位**：`permissionMode`、`hooks`、`mcpServers`、`initialPrompt`。
- **不設 `memory`**：設了會自動補上 Read、Write、Edit，唯讀角色就破功。
- **自動調配不保證每次都派。** 它依 description 與當下情境判斷；要確定性就點名或走 skill。

## 試跑與指標

同步 `nl-agents` 後開新 session，挑一個三個任務以上的功能走完整的 `nl-research-plan-execute`。接線 PR 還沒合併時，在每個派工點點名角色。

記三個數字：

1. auto-compact 次數。
2. verifier 的 FAIL 數加 reviewer 的 Critical／Important finding 數。
3. 你中途插手糾正的次數。

舊流程沒有這三個數字的基準，第一輪只能對照體感，第二輪起才能互相比較。

## 不做

- 不做 planner、orchestrator、debugger 等其他角色；有第二次重複的需求再加。
- 不動 `nl-code-review`（整個 branch 的最終 review）。
- 不加 hook 來強制 verifier 唯讀。

## 查證狀態

| 事實 | 狀態 |
|---|---|
| plugin agent 以 `plugin:name` 點名、`tools` 設定被讀取 | 已驗證：session 的 agent 清單列出 `feature-dev:*` 與其受限的工具清單。這證明設定被讀到，沒有實測工具真的被擋 |
| `claude plugin validate` 認得四個 agent | 已驗證：輸出列出 `nl-agents:implementer`、`researcher`、`reviewer`、`verifier`，結果 passed（Claude Code 2.1.358） |
| 部分 frontmatter 對 plugin agent 無效 | 部分驗證：binary 內有 "ignored for plugin agents" 訊息；欄位清單來自官方文件 `plugins/components`，由 subagent 讀取 |
| `disallowedTools`、`memory` 的副作用、subagent 無 AskUserQuestion、自動調配依 description | 未自行驗證，來源：subagent 讀官方文件 `sub-agents` |
| 四個角色實際被派出後的行為 | 未驗證：agent 定義在 session 啟動時載入，要等同步後的新 session |
