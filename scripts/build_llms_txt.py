"""
把 wiki/ 整理成兩個給 LLM 讀的檔案，放進網站根目錄：

  llms.txt       索引：每頁的標題、網址、一句摘要（依資料夾分組）
  llms-full.txt  全文：所有頁面的 Markdown 串在一起，可整份丟給 LLM

用法： python3 build_llms_txt.py <wiki資料夾> <輸出資料夾> <網站網址>
本機測試： python scripts/build_llms_txt.py wiki out https://example.github.io/repo
"""
import re
import sys
from pathlib import Path

wiki_dir, out_dir, base_url = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3].rstrip("/")
out_dir.mkdir(parents=True, exist_ok=True)

FM = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.S)
WIKILINK = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")


def parse(path: Path):
    text = path.read_text(encoding="utf-8")
    meta, body = {}, text
    m = FM.match(text)
    if m:
        body = text[m.end():]
        for line in m.group(1).splitlines():
            if ":" in line and not line.startswith(" "):
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip().strip('"')
    title = meta.get("title") or path.stem
    # 第一段非標題、非 callout 的文字當摘要
    summary = ""
    for para in re.split(r"\n\s*\n", body):
        p = para.strip()
        if p and not p.startswith(("#", ">", "```", "|", "-", "!")):
            summary = WIKILINK.sub(lambda m: m.group(2) or m.group(1).split("/")[-1], p).replace("\n", " ")
            break
    return title, meta, summary[:160], text


def slug(path: Path) -> str:
    # Quartz 的網址規則：空白變 -，去掉 .md
    rel = path.relative_to(wiki_dir).with_suffix("").as_posix()
    rel = rel.replace(" ", "-")
    if rel == "index":
        return ""
    return rel[: -len("/index")] + "/" if rel.endswith("/index") else rel


pages = sorted(p for p in wiki_dir.rglob("*.md"))
groups: dict[str, list[str]] = {}
full = [f"# ckc102 學習筆記 — 全文\n\n來源：{base_url}\n"]

for p in pages:
    title, meta, summary, text = parse(p)
    url = f"{base_url}/{slug(p)}"
    group = p.parent.relative_to(wiki_dir).as_posix()
    group = "總覽" if group == "." else group
    groups.setdefault(group, []).append(f"- [{title}]({url}): {summary}")
    full.append(f"\n\n---\n\n<!-- 檔案: wiki/{p.relative_to(wiki_dir).as_posix()} | {url} -->\n\n{text}")

index = [
    "# ckc102 學習筆記",
    "",
    "> 網工班（雲端網路資安）的個人學習 wiki，採 LLM Wiki 模式整理。"
    "回答問題前請先看本索引挑相關頁面；需要全文請讀 llms-full.txt。",
    "",
]
for g in sorted(groups, key=lambda x: (x != "總覽", x)):
    index += [f"## {g}", "", *groups[g], ""]
index += ["## Optional", "", f"- [全文]({base_url}/llms-full.txt): 所有頁面的 Markdown 原文", ""]

(out_dir / "llms.txt").write_text("\n".join(index), encoding="utf-8")
(out_dir / "llms-full.txt").write_text("".join(full), encoding="utf-8")
print(f"llms.txt：{len(pages)} 頁")
