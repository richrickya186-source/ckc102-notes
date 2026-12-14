"""
CI 檢查：部署前先檢查 wiki/ 的筆記品質，有錯就擋下部署。

  錯誤（error，會讓 workflow 失敗、不部署）：
    - 缺少 frontmatter 或 title
    - [[wikilink]] 連到不存在的頁面（斷鏈）
  警告（warning，只提醒、照樣部署）：
    - wikilink 顯示文字含 "/"（網站上會只顯示最後一段，例：CI/CD → CD）

用法： python3 scripts/check_wiki.py wiki
在 GitHub Actions 裡會用 ::error / ::warning 格式輸出，直接標在 Actions 頁面上。
"""
import os
import re
import sys
from pathlib import Path

wiki = Path(sys.argv[1] if len(sys.argv) > 1 else "wiki")
pages = sorted(wiki.rglob("*.md"))
stems = {p.stem for p in pages}
paths = {p.relative_to(wiki).with_suffix("").as_posix() for p in pages}

FENCE = re.compile(r"```.*?```", re.S)
INLINE = re.compile(r"`[^`\n]*`")
LINK = re.compile(r"!?\[\[([^\]]+)\]\]")

errors, warnings = [], []


def report(kind, path, line, msg):
    (errors if kind == "error" else warnings).append((path, line, msg))
    print(f"::{kind} file={path},line={line}::{msg}")


for p in pages:
    rel = p.as_posix()
    text = p.read_text(encoding="utf-8")

    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        report("error", rel, 1, "缺少 frontmatter（檔案開頭要有 --- 包起來的屬性區）")
    elif not re.search(r"^title:\s*\S", m.group(1), re.M):
        report("error", rel, 1, "frontmatter 缺少 title")

    # 把程式碼區塊換成同樣行數的空白，避免把範例語法當成連結，又能保留行號
    clean = FENCE.sub(lambda x: "\n" * x.group(0).count("\n"), text)
    clean = INLINE.sub("", clean)

    for n, line in enumerate(clean.splitlines(), 1):
        for lk in LINK.findall(line):
            lk = lk.replace("\\|", "|")
            target, _, alias = lk.partition("|")
            target = target.split("#")[0].strip()
            if target and target not in paths and target.split("/")[-1] not in stems:
                report("error", rel, n, f"斷鏈：[[{target}]] 找不到對應的頁面")
            if "/" in alias:
                report("warning", rel, n, f"顯示文字「{alias}」含 /，網站上只會顯示「{alias.split('/')[-1]}」，建議改成「{alias.replace('/', '-')}」")

print(f"\n檢查 {len(pages)} 頁：{len(errors)} 個錯誤、{len(warnings)} 個警告")

summary = os.environ.get("GITHUB_STEP_SUMMARY")
if summary:
    with open(summary, "a", encoding="utf-8") as f:
        f.write("### 🔍 筆記檢查\n\n| 項目 | 數量 |\n|---|---|\n")
        f.write(f"| 檢查頁數 | {len(pages)} |\n| ❌ 錯誤 | {len(errors)} |\n| ⚠️ 警告 | {len(warnings)} |\n\n")
        for path, line, msg in errors + warnings:
            f.write(f"- `{path}:{line}` {msg}\n")

sys.exit(1 if errors else 0)
