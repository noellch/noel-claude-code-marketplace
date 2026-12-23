---
name: resume
description: Use when the user asks where work stands or what to do next — 下一步, 進度, 做到哪, 回報進度, 還剩什麼, what's next, status — or opens a session by asking to read a project's docs so they can pick the work back up (讀 X 相關文件).
---

# Resume

## Overview

The user is about to act and wants to know one thing: what do I do now. Answer like a **standup** — where it stands, who it waits on, the next thing — not like a report. A complete ordered backlog answers a question they did not ask, and they will reply 「簡單說」.

You already check claims against reality and read selectively; keep doing both. This skill fixes the shape of the answer and where you may look.

## Steps

1. **Warm or cold.**
   - *Warm* — the work happened in this session: answer from the session. Re-check only what can have changed since you last looked (a PR's state, CI, a deploy). Re-read no docs.
   - *Cold* — a new session: find the project's folder in the plan tree (`docs/plans/<topic>/`; ask one question if two fit). Read its memory note if one exists, the **newest** handoff by date, and the status part of the plan or checklist that handoff points at. No handoff: the plan's status section and the latest dated update in the research or plan. Older handoffs and design docs stay closed unless the newest one sends you to them.
   *Done when:* you can name what is finished, what is in flight, and what the docs say comes next.
2. **Check what the answer rests on.** Every PR, branch, release or flag state that decides the next step: look it up now (`gh`, git, the tool that owns it). When a doc or memory note disagrees with what you find, reality wins, and the answer says in one clause which doc is behind. A state no tool can show you (a manual test someone ran, a checklist you cannot open) is tagged 「（未查）」; it does not change which step you pick.
   *Done when:* nothing in your next step depends on a state you only read in a doc, except what is tagged.
3. **Look where the project lives, not where the user lives.** The project's sources are the repo, the plan tree, memory, the hosts that hold the work (GitHub, the tracker) — and, when the newest doc is older than today, the places its conversation continues: the project's channel, its mail thread, its deck or shared doc, as the docs or memory name them. Read only what is newer than the newest doc, and stop once you know what changed. Off limits as evidence: the user's own folders and other sessions' transcripts — what the user may have done today is theirs to tell you.
   *Done when:* you know what happened between the newest doc and now, or the answer says 「（未查）」 on the part you could not reach.
4. **Write the standup.** Three parts, in the user's language:
   - **現況** — one or two sentences: what is done, what is in flight.
   - **卡在** — who or what it waits on, by name (a reviewer, a customer reply, the user). 「沒有」 if nothing.
   - **下一步** — **one** action the user or you can start now, with the precondition it needs. Items of one kind done in one sitting (two checklist rows to retest) are one action. Then one line: 「之後還有 N 件」, where N counts the pieces of work left before the nearest dated commitment (a meeting, a deadline, a start date), not every task in the plan — something you only wait for belongs under 卡在, not here; name them in a few words each only if N ≤ 3.
   Choosing the one: the first thing that is unblocked and that other things wait on. If two are truly parallel, pick the one with a deadline and say so. When the next thing is a scheduled meeting, the action is what to have ready for it. **Before you name it, check it is not already done** — open the thing it would produce (the deck page, the PR, the checklist row).
   Tag anything you could not check 「（未查）」 where it appears; no separate section for it.
5. **Gate the length.** The whole answer fits in 300 characters. Write the draft to a temp file and run `python3 <this skill's base directory>/scripts/count.py <file>`. Fix every line it prints. Send the draft that printed `OK`, as gated.

Then stop. Do not start the next step, update any doc, or list what you read — the user will say go, or ask for the full list.

## Red flags

- A numbered list under 下一步
- A section telling the user which files to read or which checklist to open
- "Probably already in progress" inferred from the user's own files or other sessions
- A blocker mentioned only inside the status paragraph
- Re-reading the project docs when the work happened in this session

## Rationalization table

| Excuse | Reality |
|---|---|
| "A full ordered list is safer, nothing gets missed" | They asked what to do now. The list is one question away; eight items make them ask 「簡單說」. |
| "I'll group the steps by date so it's clear" | Four time buckets is still a backlog. One action, then the count. |
| "They should open the checklist to confirm before continuing" | Reading is your job. Open it; if you cannot reach it, say 「（未查）」 on the item it affects. |
| "Their Downloads folder / another session shows what they did today" | That is the user's, not the project's. Tag the item 「（未查）」 and let them tell you. |
| "The project's mail and chat are private, I'll stay in the docs" | When the docs are a day old, the thread is where the project is. Skipping it names a next step that is already done. |
| "Everything I found is relevant context" | Context you leave out is still there when they ask. The standup carries what decides the next move. |
| "The handoff says the PRs await review" | A handoff is a snapshot. Look up the PRs. |
