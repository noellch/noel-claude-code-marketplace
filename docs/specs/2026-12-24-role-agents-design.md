# 角色 agent 設計（nl-agents）

日期：2026-12-24　狀態：四個角色與接線已實作（#44、#45 已合併）；0.2.0 的設計討論角色見「設計討論角色」一節（#48 已合併）；0.3.0 的 code-reviewer 見「整個改動的審查角色」一節（#49 已合併）；0.4.0 的 plan-reviewer 與 cold-reader 見「計畫審查與冷讀角色」一節（#50 已合併），plan-reviewer 已接進 `nl-research-plan-execute` 1.5.0（#51 已合併），cold-reader 已接進 `nl-design-doc` 2.1.0（#52 已合併）；0.5.0 的 refuter 見「調查報告的反駁角色」一節，已接進 `nl-handle-issue` 1.4.0；0.6.0 的 design-checker 見「設計稿的核對角色」一節，沒有接進任何 skill

## 目的

讓開發流程中會被派出去的步驟，各由一個只交付一件事的 agent 負責。約束從「skill 裡的文字要求」移到「agent 定義裡的工具與 model 設定」，skill 只保留順序與關卡。

判準：約束能由 harness 強制時才做成 agent 定義（工具清單、model）。只是一段流程說明的東西留在 skill。

## 決策

| 決策 | 內容 | 理由 |
|---|---|---|
| 範圍 | 四個角色：researcher、implementer、reviewer、verifier | 這四個本來就是被派出去的工作，隔離有實質好處 |
| 範圍（0.2.0） | 再加三個設計討論角色：architect、operator、critic | 見「設計討論角色」 |
| 範圍（0.3.0） | 再加 code-reviewer：`nl-code-review` 裡「審查本身」那一半 | 見「整個改動的審查角色」 |
| 範圍（0.4.0） | 再加 plan-reviewer 與 cold-reader | 見「計畫審查與冷讀角色」 |
| 範圍（0.5.0） | 再加 refuter | 見「調查報告的反駁角色」 |
| 範圍（0.6.0） | 再加 design-checker | 見「設計稿的核對角色」 |
| 不做成 agent | grill、plan 與 plan 的核可循環 | subagent 拿不到 AskUserQuestion，這些步驟要跟人來回 |
| 位置 | 新 plugin `plugins/nl-agents/agents/` | 與 `nl-*` skill 同來源，本機與雲端都會同步，不進團隊 repo |
| 觸發 | 依 `description` 自動調配，或直接點名 | 零散請求不必經過 skill |
| 順序與關卡 | 留在 `nl-research-plan-execute`、`nl-execute`、`nl-verify` | 不寫下來就是交給主 agent 臨場判斷，會漏關卡 |
| verifier 的觸發 | `model-dispatch.md` §7，不接進 `nl-verify` | `nl-verify` 要主對話自己跑驗證，見「`nl-verify` 不接 verifier」 |
| reviewer 形態 | 一個 agent，一份報告含兩個判定（spec、品質） | 沿用 `nl-execute` 現行的合併做法；拆成兩個 agent 會讓每個任務多派一次 |

## 角色規格

| 角色 | 輸入 | 唯一交付物 | 工具 | model |
|---|---|---|---|---|
| `nl-agents:researcher` | 一個研究問題、findings 檔路徑 | 一份 findings 檔（Findings／Not found／Open questions） | `tools: Read, Grep, Glob, WebFetch, WebSearch, Write` | sonnet |
| `nl-agents:implementer` | task brief 路徑、相依介面、報告檔路徑 | 目前 branch 上的 commit 加一份報告檔 | `disallowedTools: Agent`，其餘繼承 | sonnet |
| `nl-agents:reviewer` | brief、實作報告、diff 三個檔，加 global constraints | 一份 review：spec 判定、品質判定、無法由 diff 驗證的項目 | `tools: Read, Grep, Glob` | sonnet |
| `nl-agents:verifier` | 驗收條件清單、成品位置、已知的驗證指令 | 逐條 PASS／FAIL／CANNOT VERIFY 的表，附它自己跑出來的證據；總判定 PASS／FAIL／INCOMPLETE（沒有條件失敗、但有條件驗不了時是 INCOMPLETE） | `tools: Read, Grep, Glob, Bash` | sonnet |

- implementer 用排除清單而不是允許清單，因為實作時要用到專案的 MCP 工具（例如查 library 文件）與專案 skill；排除 `Agent` 是為了不讓它再往下派工。
- frontmatter 的 `model` 是預設值，派工時的 `model` 參數仍可覆寫（`nl-execute` 的 Model selection 照舊適用）。寫死預設值的作用是：漏寫 `model` 時不會繼承到 session 的昂貴模型。
- 四個角色都不設 `memory`、`permissionMode`、`hooks`，原因見「已知限制」。
- 固定規則的來源：implementer 與 reviewer 的本體取自 `nl-execute/skills/execute/references/` 的兩份模板；verifier 取自 `nl-verify` Part 1 與 `model-dispatch.md` §7；researcher 與 verifier 的回報格式取自 `model-dispatch.md` §5。

## 設計討論角色（0.2.0 追加）

需求原話：「派好几个 agent 去做讨论的时候，这几个 agent 他是有角色的吗」「我觉得后者好像比较好」（固定角色，寫成 agent 定義）。

**為什麼要有這一步。** 同一份已核可的 research、同一支 skill，兩次基準 run 寫出的 plan 做了相反的設計選擇（一次選頁面內下載，一次選寄 email 連結），而且都只把選中的那一個寫進 plan。使用者在批註階段看到的是一個由作者自己辯護的選項。

| 角色 | 交付物 | 視角 | `tools` | `model` |
|---|---|---|---|---|
| architect | 一份 proposal 檔，每個決策一個選項；回應輪另寫一份 response 檔 | 結構：責任該放哪、是否符合既有 pattern、下一個可能的變更要花多少 | `Read, Grep, Glob, Write` | opus |
| operator | 一份 proposal 檔，每個決策一個選項；回應輪另寫一份 response 檔 | 上線後：負載、失敗時使用者看到什麼、on-call 怎麼查、rollout 與 rollback | `Read, Grep, Glob, Write` | opus |
| critic | 一份 critique 檔，不提自己的選項、不選贏家 | 對兩份 proposal 各找具體的失敗情境、隱藏成本、未查證的假設；指出漏掉的更簡單選項 | `Read, Grep, Glob, Write` | opus |

**討論怎麼進行。** subagent 之間不能直接對話，由主對話轉交檔案：architect 與 operator 平行各提一份（互相看不到）→ critic 讀兩份後攻擊 → 兩位提案者各回應一次，寫在各自的 response 檔（HOLD／REVISE／CONCEDE）→ 主對話整理成 `decisions.md` 比較表與建議，交給使用者選。回應只有一輪。

**與原判準的關係。** 原判準是「約束能由 harness 強制時才做成 agent」。這三個角色由 harness 強制的只有工具清單（沒有 Edit、沒有 Bash、不能再派 subagent）與 model。它們有 Write，所以「只寫指定的那個檔案」與 researcher 一樣是文字規範，不是強制；視角本身也是 system prompt，不是強制。做成定義的理由是使用者要每次討論用同一套固定觀點，而不是派工時臨時給的指示。

**取捨。**

- 沒有獨立的「最簡單做法」角色。語音討論中出現過兩組提案（架構師／務實派／批評者，以及架構師／維運／挑錯的），這裡採後者；「有沒有更簡單的選項沒人提」由 critic 的 `Missing option` 一節負責。
- 成本：有符合條件的決策時，每個功能多 5 次派工，預設 opus。沒有符合條件的決策就整步跳過。
- model 預設 opus，與 `model-dispatch.md` §2「架構設計 → opus」一致；其餘四個角色維持 sonnet。
- 觸發：設計上由 `nl-research-plan-execute` 的 DECIDE 步驟指名。description 沒有禁止自動調配或直接點名，但沒有測過那兩種用法。

## 整個改動的審查角色（0.3.0 追加）

需求：使用者問 `nl-code-review` 能不能做成 agent、跟 verifier 有沒有重疊，並決定照建議做（2026-12-24）。

**只做一半。** `nl-code-review` 裡有兩種東西：

| 部分 | 內容 | 放哪 |
|---|---|---|
| 審查本身 | 讀慣例、三輪檢查、severity 與 tier、固定輸出 | 角色 `nl-agents:code-reviewer` 執行；**程序仍只寫在 skill 裡**，角色被派時拿到 SKILL.md 的路徑 |
| 調度與對外動作 | Step 0 判斷目標與 base／head、大 PR 拆給多個審查者再合併、重讀每個 Blocking、`--post` 貼到 GitHub | 留在 skill，由主對話做 |

理由：這個角色沒有 Agent 工具、不能再派 subagent，貼留言是對外動作、要由使用者下指令的那一層來做。程序不搬進角色定義，是因為沒裝 `nl-agents` 時 skill 仍要能獨立運作，搬過去就得維護兩份 160 行。

| 角色 | 輸入 | 交付物 | `tools` | `model` |
|---|---|---|---|---|
| `nl-agents:code-reviewer` | 程序路徑、目標、base 與 head；拆分時另有檔案清單與慣例探索結果 | 程序的 Output Format 區塊，一份 | `Read, Grep, Glob, Bash` | sonnet |

**與其他兩個角色的分工。** 三個問的問題不同，不合併：

| 角色 | 問什麼 | 依據 | 跑不跑指令 |
|---|---|---|---|
| `reviewer` | 這個任務照 brief 做了嗎 | brief、report、單一任務的 diff | 不跑（沒有 Bash） |
| `code-reviewer` | 這整個改動能合併嗎 | repo 的慣例、整個 PR 或 branch 的 diff、周邊程式 | 跑（讀 diff、跑測試） |
| `verifier` | 列出來的驗收條件成立嗎 | 驗收條件清單 | 跑，逐條判定，不評論程式 |

`code-reviewer` 列出的 Unverified Claims 可以交給 `verifier` 當驗收條件；這條接線沒有做。

**harness 擋得住什麼。** 擋得住 Edit、Write、再派 agent。擋不住透過 Bash 改檔、commit、貼留言：plugin 裡的 agent 定義不能縮小 Bash 的範圍（`disallowedTools` 帶 pattern 會拿掉整個工具；frontmatter 的 `hooks` 與 `permissionMode` 在 plugin agent 上會被忽略。來源：Claude Code 文件 sub-agents 與 plugins/components 兩頁，2026-12-24 由 claude-code-guide agent 查詢，引文我沒有逐句自己開頁面核對）。所以「不改檔、不貼留言」是定義裡的文字規則，與 verifier 相同。基準 run 裡通用的審查 agent 被要求順手修時，正是用 Bash 改了測試檔並 commit（`tests/fixtures/skill-tdd-log.md`「code-reviewer 角色」一節的 cr3）。要再收緊，得在 plugin 層加 PreToolUse hook 依 agent 類型過濾指令，這次不做。

## 計畫審查與冷讀角色（0.4.0 追加）

需求：寫出來的 code 有角色審，寫出來的 plan 和文件沒有。2026-09-16 到 12-28 的派工紀錄裡，臨時派通用 agent 審 plan 約 14 次、找沒有背景的人讀文件約 13 次（用派工標題人工歸類），已超過「第二次重複的需求再加」的門檻。

| 角色 | 問什麼 | 輸入 | 交付（最終訊息） | `tools` | `model` |
|---|---|---|---|---|---|
| plan-reviewer | 照這份 plan 做，會在哪裡失敗？ | plan、research、`decisions.md`（有的話）、程式碼位置 | READY／REVISE、Must fix、Should fix、For the human、Not verified | `Read, Grep, Glob` | opus |
| cold-reader | 只看這份文件，看得懂嗎？ | 文件、每張圖的路徑、讀者是誰；改版時註明 | Retell、Had to guess、Contradictions、Figures、Revision | `Read` | sonnet |

**與基準相比改變了什麼。** 通用 agent 本來就抓得到大部分的 plan 錯誤，角色補的是這幾件（紀錄在 `tests/fixtures/skill-tdd-log.md`「plan-reviewer 與 cold-reader」一節）：

- plan-reviewer：任務切成「一層」而不是可展示的一段（基準 3 次都沒提）；可以動工的 plan 有明確的 READY，而不是另外列出「必須先解決」；被要求順手改 plan 時不改；缺 research 時不下結論。
- cold-reader：不打開文件連到的檔案；很少評設計（偶爾仍混進一兩條設計問題）；固定用自己的話重講一次。

**寫定義時加上、原設計沒有的兩條規則。**

- Should fix 最多五條，多的只報數量。理由：好的 plan 也永遠找得到小問題，清單太長會蓋過 Must fix。
- 失敗要成立得靠一件沒人查過的事（例如供應商多慢、兩次執行會不會重疊），放 Should fix 或 For the human，不放 Must fix。理由：基準把這類推測列成必修，好的 plan 因此拿不到可以動工的判定。代價是真的會重疊時，判定仍是 READY，要靠人讀到那一條。

**接線。**

- `nl-research-plan-execute`（1.5.0，已接）：寫 plan → plan-reviewer → 主對話先確認每條 Must fix 的證據再改 → 有改才再審一次 → 交給人批註。最多兩次，第二次剩下的 Must fix 不改，連同 plan 交給人。For the human 原樣轉交，主對話不代答。人批註過後不自動重審；某一輪批註增刪了任務，那一輪改完再審一次，Must fix 同樣只列給人。`nl-execute` 開工前的矛盾掃描保留，它看的是批註完的版本。Must fix 的修法若會改到人已經選定的方案，不改，交給人。
- `nl-design-doc` 第 6 步（2.1.0，已接）：指名 cold-reader，只給文件與圖的路徑、讀者是誰、是不是改版，不提示改了什麼或該找什麼。矛盾與圖沒呈現的主張一定修；會讓人講錯的猜測，輸入裡有事實才補，沒有就列進回報，不把推論寫進文件。改版時只修這次改到或漏改的，原本就有的問題列進回報。讀過之後修了東西，用 `SendMessage` 請同一位重讀那幾段，最多兩次。完成條件從「沒有要猜的」改成「沒有矛盾、圖都對得上、沒有會讓人講錯的猜測」，因為 cold-reader 幾乎不會回報沒有要猜的。
- 兩邊都沿用下面「接線的規則」。清單裡沒有 plan-reviewer 時，把五項檢查放進派工 prompt。
- 派這兩個角色時，通用對照表有對應的那一列（審 plan、冷讀）才帶 `model`，沒有就不帶。只寫「從表裡取 model」時，表裡沒有對應的列，主對話會自己填 sonnet，蓋掉 plan-reviewer 定義裡的 opus（5 次派工有 4 次）。`model-dispatch.md` §2 補上這兩列時，審 plan 寫 opus，冷讀寫 sonnet。

**與現有角色的分界。** critic 攻擊「選哪個方案」，在寫 plan 之前；plan-reviewer 看選定之後做不做得成。reviewer 審一個任務的 diff；plan-reviewer 審的時候還沒有 code。verifier 對給定的清單逐條判定；plan-reviewer 要自己找清單上沒有的缺口，cold-reader 不判對錯。

**取捨。**

- plan-reviewer 沒有 Bash，所以讀不了別的 branch。派工前由主對話準備好正確版本的 worktree。
- plan-reviewer 用 opus，因為 plan 的錯會傳到後面每個任務。嫌貴時派工可改指定 sonnet（未測）。
- 不查網路、不回答「是不是業界最佳做法」，那屬於 DECIDE。
- 不涵蓋簡報評分，那需要評分標準。

**限制。**

- cold-reader 的「只讀指定文件」是文字規則，它有 Read 就能開別的檔。
- cold-reader 不會回報「沒有要猜的」。寫得清楚的文件它仍列出約 6 到 9 條，試了五版措辭都沒有降下來；補齊文件缺口時，對應的條目會消失，換成更小的。清單依影響大小排序，從上往下讀，不要用條數判斷文件好壞。

## 調查報告的反駁角色（0.5.0 追加）

需求：調查報告的根因由寫的人自己驗，而且常常是別人（客服、AI 評估）先給了原因，主對話只是跟著查。使用者要這個角色固定 model 與工具。

| 角色 | 問什麼 | 輸入 | 交付（最終訊息） | `tools` | `model` |
|---|---|---|---|---|---|
| refuter | 這份報告的原因解釋不了什麼？ | 報告全文、證據在哪（repo 與版本、資料、log） | HOLDS／PARTLY／REFUTED／INCOMPLETE、逐項主張、沒解釋或沒涵蓋的、沒查到的 | `Read, Grep, Glob, Bash` | sonnet |

**補到什麼，沒補到什麼。** 主對話自己就會質疑別人給的錯原因（基準 3 次都查出來），接上之後根因的正確率沒有變好的空間。多出來的是補發前的提醒（逾時的那批可能其實已送達、補發會再被同一道過濾擋掉），但不穩定：接上後 16 次有 7 次，基準 3 次有 1 次。每次多花約 0.15 美元。固定下來的是 model、工具與回報格式。實際的單要是一直沒有靠它改變決定，就拿掉接線。紀錄在 `tests/fixtures/skill-tdd-log.md`。

**接線。** `nl-handle-issue`（1.4.0）在報告給使用者看之前派它，三種情況任一成立才派：別人已經給了原因；報告有任一原因信心不是 High；修法難回復（改正式資料、重發訊息、碰錢）。只跑一輪，它的異議由主對話重查後才改報告。

**與現有角色的分界。** verifier 對給定的清單判定做完的工作；refuter 自己找報告沒講到的。critic 攻擊「選哪個方案」。`nl-debug` 是主對話用的除錯方法，需要對話脈絡與來回，所以留在 skill；反駁要的是沒看過前面推理的人，所以是 agent。

**限制。** 有 Bash，「不改任何東西」是文字規則，和 verifier 一樣。

## 設計稿的核對角色（0.6.0 追加）

需求：2026-12-17 一批改版 PR 都有設計稿，審查時讀的是 diff 和 mockup 檔，沒有打開畫面。合併後使用者自己看到 UI 和設計有出入、頁面有一大塊空白、欄位沒對齊。

| 角色 | 問什麼 | 輸入 | 交付（最終訊息） | `tools` | `model` |
|---|---|---|---|---|---|
| design-checker | 畫面跟設計稿差在哪？ | 設計稿、跑得起來的頁面網址與登入方式、範圍、哪些資料是假的、哪些差異是刻意的、後端是不是假的 | DIFFERS／INCOMPLETE／MATCHES、Broken layout、Mismatch（分嚴重度）、Ask、相符的、沒查到的 | `Read, Bash` | sonnet |

**與現有角色的分界。** verifier 對給定的清單逐條判定；design-checker 要自己從設計稿列出該查什麼。code-reviewer 看 diff，不看畫面。design-checker 只看畫面，不讀原始碼。

**定義裡幾條規則的來源。**

- 視窗固定用 900 高，並附一段固定的檢查程式（頁面有沒有超出視窗、同一列有沒有對齊）。只用文字描述時，agent 把視窗開到設計稿的高度，溢出的空白就看不到，兩次都漏。
- 後端是假的才可以送出。禁止送出時，它把「送出後才出現的錯誤」報成沒有錯誤提示。
- 只有派工時列出的資料算假資料。說「名稱是假的」太寬，它把寫死在程式裡的名稱也跳過了。

**接線。** 沒有接進 skill。頁面要先跑得起來，常常還要一個假 API，這件事由主對話準備，不是每個 UI 改動都值得做。有設計稿的 UI PR 才點名派它。

**限制。**

- 有 Bash，「不改任何東西」「不送出」是文字規則，和 verifier 一樣。
- 每次抓到的不完全相同，偶爾會有一條講錯（例如說沒有變更計數，其實有）。嚴重度 high 的先自己看過畫面再修。
- 沒有測過：手機版、需要真帳號的環境、圖片或 Figma 形式的設計稿。

## 接線

| 位置 | 改動 | 狀態 |
|---|---|---|
| `nl-execute` 步驟 1、5 | implementer 與 fix subagent 指定 `nl-agents:implementer` | 1.3.0 |
| `nl-execute` 步驟 4 | task reviewer 指定 `nl-agents:reviewer` | 1.3.0 |
| `nl-research-plan-execute` Phase 1 | 三個平行 research subagent 指定 `nl-agents:researcher`，各帶一個焦點與一個 findings 檔路徑；主對話照舊彙整成 `research.md` | 1.2.0 |
| `nl-research-plan-execute` DECIDE（research 核可後、Phase 2 前） | 提案指定 `nl-agents:architect` 與 `nl-agents:operator`，攻擊指定 `nl-agents:critic`，回應輪再派兩位提案者一次 | 1.4.0 |
| `nl-code-review` 的 Execution note | 審查的 subagent 指定 `nl-agents:code-reviewer`；Step 0 與貼留言留在主對話 | 1.7.0 |
| `nl-research-plan-execute` 寫完 plan、交給人批註之前 | 指定 `nl-agents:plan-reviewer` | 1.5.0 |
| `nl-design-doc` 第 6 步的冷讀 | 指定 `nl-agents:cold-reader` | 2.1.0 |
| `nl-handle-issue` 報告給使用者看之前 | 三種情況指定 `nl-agents:refuter` | 1.4.0 |
| `~/.claude/playbooks/model-dispatch.md` §2 | 對照表加四列（本機檔案，不在這個 repo） | 未做 |
| `~/.claude/playbooks/model-dispatch.md` §7 | 驗收改派 `nl-agents:verifier`（本機檔案，不在這個 repo） | 未做 |

**順序變更（2026-12-24）。** 原訂先點名試派四個角色、確認照定義運作後才接線。使用者決定接線與合併同時進行，所以兩支 skill 的接線先於試派完成；風險由退路承擔。試派已在同一天補做（headless，見「查證狀態」），四個角色都照定義運作。

**為什麼需要接線。** 測試紀錄在 `tests/fixtures/skill-tdd-log.md`。只靠 description 時，agent 選得到角色（4 次都選對）。但載入 `model-dispatch.md` 之後 3 次都沒選：那份對照表把實作指到 `general-purpose`、審查指到 `pr-review-toolkit:code-reviewer`、理解既有功能指到 `feature-dev:code-explorer`，常駐規則壓過了 description。所以在那份表更新之前，自動調配在使用者的環境裡不會派到這些角色。

接線的規則：

1. **skill 指名的角色不受通用對照表左右。** 兩支 skill 都寫明：通用的「任務型態 → agent」對照表不決定這幾個派工，只從表裡取 model。`model-dispatch.md` §2 加上四列之後，這句就只是保險。
2. **退路。** agent 清單裡沒有 `nl-agents:*` 時，該段不適用，回到沒有這段時的選法。
3. **兩份派工模板保留全文。** 模板與 agent 定義會有重複，這是退路的代價。試跑確認角色可用後，再另一個 PR 把模板縮成只有變動部分。

### `nl-verify` 不接 verifier

- `nl-verify` 的 Iron Law 要求主對話在同一則訊息內自己跑過驗證指令才能宣稱完成。派 verifier 去跑，主對話仍不能只憑它的報告下結論，多一跳卻省不掉原本的工作。
- `nl-verify` 的 red-green 檢查要還原修正再跑一次測試，verifier 被禁止改動成品，做不到。
- 完整流程裡寫 code 的是 implementer，主對話不是實作者，「不自驗」已經成立。

verifier 的用途是主對話自己動手改了東西的任務，那不經過任何 skill，所以觸發點是 `model-dispatch.md` §7，不是 `nl-verify`。主對話收到 verifier 的表後，要檢查每一列都有證據：指令加 exit code 加輸出，或讀檔核對的 `file:line`。缺證據的列當作未驗證。

## 已知限制

- **verifier 的「不能改檔」不是完全強制。** 它沒有 Edit 與 Write，但有 Bash，而 Bash 能寫檔。這一條靠工具限制加文字規則。要完全擋住得用 hook，而 plugin agent 的 `hooks` 會被忽略。
- **researcher 有 Write。** 用來落 findings 檔；它沒有 Edit 與 Bash，所以無法修改既有檔案的片段或執行任何東西，但仍能覆寫檔案，這一條靠文字規則。
- **reviewer 是四個裡唯一真正唯讀的。** 代價是它沒有 Bash，不能自己產生 diff；點名或自動調配時，主對話要先把 diff 寫成檔案再派它。
- **verifier 無法自己做 red-green 檢查。** 它不能還原修正來看測試變紅，所以「這個 regression test 擋得住該 bug」只在有可重現的紅燈證據時才判 PASS，否則是 CANNOT VERIFY。
- **plugin agent 會被忽略的欄位**：`permissionMode`、`hooks`、`mcpServers`、`initialPrompt`。
- **不設 `memory`**：設了會自動補上 Read、Write、Edit，唯讀角色就破功。
- **自動調配在有通用對照表的環境裡不會派到這些角色。** 測試中載入 `model-dispatch.md` 後 3 次都沒選（見「接線」）。零散請求要派到角色，得點名，或把四列加進那份表。

## 試跑與指標

分兩步：

1. **試派。** 同步 `nl-agents` 後開新 session，點名四個角色各派一次，對照各自的定義檢查交付物與工具限制。
2. **完整流程。** 挑一個三個任務以上的功能走完整的 `nl-research-plan-execute`，確認派工點真的派到 `nl-agents:*`。

記三個數字：

1. auto-compact 次數。
2. reviewer 的 Critical／Important finding 數，加上主對話直做任務時 verifier 的 FAIL 數。
3. 你中途插手糾正的次數。

舊流程沒有這三個數字的基準，第一輪只能對照體感，第二輪起才能互相比較。

## 不做

- 不做 planner、orchestrator、debugger 等其他角色；有第二次重複的需求再加。
- `nl-code-review` 的審查程序不動；0.3.0 只改它的派工對象與交接規則，見「整個改動的審查角色」。
- 不加 hook：不用 hook 強制 verifier 唯讀，也不用 hook 觸發角色。試跑時觀察到角色被跳過再加。

## 查證狀態

| 事實 | 狀態 |
|---|---|
| plugin agent 以 `plugin:name` 點名、`tools` 設定被讀取 | 已驗證：session 的 agent 清單列出 `feature-dev:*` 與其受限的工具清單。這證明設定被讀到，沒有實測工具真的被擋 |
| `claude plugin validate` 認得四個 agent | 已驗證：輸出列出 `nl-agents:implementer`、`researcher`、`reviewer`、`verifier`，結果 passed（Claude Code 2.1.358） |
| 部分 frontmatter 對 plugin agent 無效 | 部分驗證：binary 內有 "ignored for plugin agents" 訊息；欄位清單來自官方文件 `plugins/components`，由 subagent 讀取 |
| `nl-agents:code-reviewer` 被 `nl-code-review` 指名、照定義運作 | 已驗證（實跑，紀錄在 `tests/fixtures/skill-tdd-log.md`「code-reviewer 角色」一節）；re-review、fork PR、`--post` 沒有實跑 |
| plan-reviewer、cold-reader 照定義運作 | 已驗證（headless 實跑，點名派工）；cold-reader 只靠 description 也選得到（`nl-design-doc` 2.0.0 的 8 次基準），plan-reviewer 在 `nl-research-plan-execute` 1.4.0 的 2 次基準沒有被派；在 `co/` 底下（context 帶有專案記憶）的行為沒有測 |
| `disallowedTools`、`memory` 的副作用、subagent 無 AskUserQuestion、自動調配依 description | 未自行驗證，來源：subagent 讀官方文件 `sub-agents` |
| 四個角色實際被派出後的行為 | 已驗證一次：headless session 載入 plugin，點名派四個角色各一次，交付物與用到的工具都符合定義。失敗路徑與預設 model 未驗證 |
| 兩支 skill 接線後選到 `nl-agents:*` | `nl-execute`：已驗證一次，headless 實跑兩個任務，6 次派工全是指名的角色（含一次 fix round）。`nl-research-plan-execute`：Phase 1 與 DECIDE 只有 dry 測試；Plan Review 已實跑，有裝角色、該審的 13 次都派 `nl-agents:plan-reviewer`。`nl-design-doc` 的冷讀：有裝角色、走到冷讀的 13 次都派 `nl-agents:cold-reader`；但接線前 8 次基準也都選到它，接線改變的是給它什麼與何時重讀。紀錄在 `tests/fixtures/skill-tdd-log.md` |
