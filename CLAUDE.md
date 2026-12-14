# CLAUDE.md — 這個 vault 的 LLM 使用規則（Schema）

> 給任何 LLM agent（Claude Code、Cursor、Codex…）讀的說明書。
> 打開這個資料夾時，**先讀這份，再讀 `wiki/index.md`**，再開始工作。

## 1. 這是什麼

這是我（ckc102 網工班學員）的個人學習知識庫，採用 Karpathy 的 **LLM Wiki** 模式：

| 層 | 資料夾 | 誰寫 | 說明 |
|---|---|---|---|
| 原始資料 | `raw/` | 我 | 上課講義、網頁剪藏、指令輸出、截圖。**LLM 只讀不改。** |
| Wiki | `wiki/` | LLM（我審核） | 整理後、互相連結的筆記。會發佈成 HTML 網站。 |
| Schema | `CLAUDE.md` | 我 + LLM | 就是這份檔案：規則與流程。 |

Obsidian 是閱讀器，LLM 是編輯，wiki 是成品。`wiki/` 會被 GitHub Actions 轉成網站。

## 2. 資料夾規則

```
wiki/
  index.md        ← 總目錄（每次新增頁面都要更新）
  log.md          ← 操作日誌（只能往下追加）
  concepts/       ← 概念頁：一個概念一頁（例：Git.md、VLAN.md）
  labs/           ← 實作紀錄：一次 lab 一頁，含指令與結果
  sources/        ← 來源摘要：raw/ 裡每份資料一頁摘要
  attachments/    ← 要發佈到網站的圖片（例：attachments/lab01/），用相對路徑引用
raw/              ← 原始資料（不發佈到網站）
templates/        ← Obsidian 範本（不發佈）
```

## 3. 頁面格式

每頁開頭都要有 frontmatter：

```yaml
---
title: 頁面標題
tags: [devops, git]          # 小寫英文
type: concept | lab | source
course: devops               # 哪一門課：devops / network / linux / security / cloud
created: 2026-12-14
updated: 2026-12-14
sources: ["[[sources/xxx]]"]  # 這頁的根據
---
```

內文規則：
- 第一段用 1–3 句話講「這是什麼、為什麼重要」（給未來的我和 LLM 快速判斷）。
- 用 `[[wikilink]]` 連到其他頁面；提到已有頁面的概念就一定要連。
- 指令放在程式碼區塊，標明語言（`bash`、`powershell`、`cisco`）。
- 不確定或還沒驗證的內容標 `> [!question]`；矛盾處標 `> [!warning]`。
- 檔名用英文或中文皆可，但不要有空白以外的特殊符號。

## 4. 三個工作流程

### Ingest（收錄新資料）
當我說「收錄 raw/xxx」：
1. 讀完原始資料，跟我講 3–5 個重點，問我要強調什麼。
2. 在 `wiki/sources/` 寫一頁摘要。
3. 更新或新增相關的 `concepts/` 頁面（一份資料通常會動到 3–10 頁）。
4. 更新 `wiki/index.md`。
5. 在 `wiki/log.md` 追加一行：`## [日期] ingest | 標題`。

### Query（查詢）
當我問問題：
1. 先讀 `wiki/index.md` 找相關頁面，再讀那些頁面回答，並附上 `[[頁面]]` 引用。
2. 如果回答本身有保存價值（比較表、整理、排錯步驟），問我要不要存成新的 wiki 頁。
3. wiki 裡沒有的內容要明說「wiki 沒有，以下是一般知識」。

### Lint（健康檢查）
當我說「檢查 wiki」：找出互相矛盾的內容、沒有被連到的孤兒頁、被提到但還沒有頁面的概念、過時內容，列清單給我，再在 `log.md` 記一筆。

## 5. 不要做的事
- 不要修改 `raw/` 裡的檔案。
- 不要刪除頁面，改成在頁首標 `> [!warning] 已過時`。
- 不要把密碼、金鑰、IP 帳號等敏感資訊寫進 `wiki/`（會被發佈成公開網站）。
