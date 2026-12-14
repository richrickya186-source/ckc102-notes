---
title: Lab01 Obsidian 部落格 + LLM Wiki
tags: [devops, git, cicd, lab]
type: lab
course: devops
created: 2026-12-14
updated: 2026-12-14
---

用 [[concepts/Obsidian]] 當資料庫寫筆記，推到 [[concepts/GitHub]]，由 [[concepts/GitHub-Actions]] 自動轉成 HTML 發佈到 [[concepts/GitHub-Pages]]，並採用 [[concepts/LLM-Wiki]] 結構，讓之後能用 LLM 查詢筆記。

## 架構
```
Obsidian 寫筆記 ──git push──▶ GitHub repo ──Actions──▶ Quartz build ──▶ GitHub Pages
      ▲                                                     │
      └──── LLM（Claude Code）依 CLAUDE.md 維護 wiki/        └──▶ /llms.txt 給 LLM 讀
```

## 步驟
### 1. 建立 GitHub repo
GitHub → New repository → 名稱例如 `ckc102-notes` → **Public** → 不要勾任何初始化檔案 → Create。

### 2. 推上去（PowerShell，在 vault 資料夾內）
```powershell
cd "$HOME\Desktop\ckc102\雲端課程"
# 把 workflow 放到 GitHub 規定的位置（只需做一次）
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Move-Item scripts\deploy.yml .github\workflows\deploy.yml
git init
git add .
git commit -m "init: LLM wiki 骨架"
git branch -M main
git remote add origin https://github.com/<帳號>/ckc102-notes.git
git push -u origin main
```

### 3. 開啟 Pages
Repo → Settings → Pages → Source：**GitHub Actions**。
然後到 **Actions** 分頁，若第一次執行因 Pages 尚未啟用而失敗，點 **Re-run all jobs**。

### 4. 確認
- 網站：`https://<帳號>.github.io/ckc102-notes/`
- LLM 索引：`https://<帳號>.github.io/ckc102-notes/llms.txt`

### 5. 日常流程
寫筆記 → `git add . && git commit -m "..." && git push` → 等 1–2 分鐘網站更新。

## 結果
> [!question] 待填
> 貼上網站網址、Actions 成功的截圖（放 `raw/assets/`）。

## 遇到的問題
> [!question] 待填
> 例：push 時要求密碼 → 改用 Personal Access Token 或 Git Credential Manager。

相關：[[concepts/DevOps]]、[[concepts/CI-CD]]、[[concepts/靜態網站產生器]]
