# -*- coding: utf-8 -*-
"""按器械分类导出健身动作 HTML 报告（GIF 动图 + 中英双语 + 搜索）

用法:
    python export_html.py          生成普通版（引用 videos/ 下的 GIF）
    python export_html.py --embed  生成单文件版（WebP 压缩内嵌 base64，适合拷贝到手机）
"""
import base64
import html
import json
import os
import sys
from collections import Counter

from PIL import Image, ImageSequence

from translations import CATEGORY_ZH, EQUIPMENT_ZH, MUSCLE_ZH, zh_of

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EMBED = "--embed" in sys.argv
OUT = os.path.join(BASE_DIR,
                   "exercises_mobile.html" if EMBED else "exercises_by_equipment.html")
WEBP_CACHE = os.path.join(BASE_DIR, "_webp_cache")

def gif_to_webp(gif_path):
    """把 GIF 转成动画 WebP，缓存到 _webp_cache/，返回文件路径。"""
    name = os.path.basename(gif_path).replace(".gif", ".webp")
    out = os.path.join(WEBP_CACHE, name)
    if os.path.exists(out):
        return out
    frames = [f.convert("RGB")
              for f in ImageSequence.Iterator(Image.open(gif_path))]
    os.makedirs(WEBP_CACHE, exist_ok=True)
    frames[0].save(out, save_all=True, append_images=frames[1:],
                   duration=80, loop=0, quality=70, method=4)
    return out

with open(os.path.join(BASE_DIR, "data/exercises.json"), "r", encoding="utf-8") as f:
    data = json.load(f)

by_equip = {}
for e in data:
    by_equip.setdefault(e["equipment"], []).append(e)

equip_order = sorted(by_equip.keys(), key=lambda k: -len(by_equip[k]))
cat_order = {c: i for i, c in enumerate(CATEGORY_ZH)}
for eq in equip_order:
    by_equip[eq].sort(key=lambda e: (cat_order.get(e["category"], 99), e["name"]))


def esc(s):
    return html.escape(str(s), quote=True)


def card_html(row):
    steps_zh = row["instruction_steps"].get("zh", [])
    steps_en = row["instruction_steps"].get("en", [])
    n = max(len(steps_zh), len(steps_en))

    step_rows = []
    for i in range(n):
        z = steps_zh[i] if i < len(steps_zh) else ""
        e = steps_en[i] if i < len(steps_en) else ""
        step_rows.append(f"<tr><td>{i + 1}</td><td>{esc(z)}</td><td>{esc(e)}</td></tr>")

    meta = [
        ("部位", zh_of(CATEGORY_ZH, row["category"]), row["category"]),
        ("器械", zh_of(EQUIPMENT_ZH, row["equipment"]), row["equipment"]),
    ]
    meta_lines = [f"部位：{zh_of(CATEGORY_ZH, row['category'])} ｜ "
                  f"器械：{zh_of(EQUIPMENT_ZH, row['equipment'])} ｜ 编号：{row['id']}"]
    muscles = [
        ("目标肌群", row["target"]),
        ("主练肌群", row["muscle_group"]),
        ("协同肌群", "、".join(row["secondary_muscles"])),
    ]
    for label, m in muscles:
        meta_lines.append(
            f"{label}：{zh_of(MUSCLE_ZH, m)}（{esc(m)}）")

    search_text = " ".join([
        row["name"], row["category"], row["equipment"], row["target"],
        row["muscle_group"], " ".join(row["secondary_muscles"]),
        row["instructions"].get("zh", ""), row["instructions"].get("en", ""),
        " ".join(steps_zh), " ".join(steps_en),
        zh_of(CATEGORY_ZH, row["category"]),
        zh_of(EQUIPMENT_ZH, row["equipment"]),
        zh_of(MUSCLE_ZH, row["target"]),
        zh_of(MUSCLE_ZH, row["muscle_group"]),
        " ".join(zh_of(MUSCLE_ZH, m) for m in row["secondary_muscles"]),
    ]).lower()

    if EMBED:
        with open(gif_to_webp(os.path.join(BASE_DIR, row["gif_url"])), "rb") as f:
            src = "data:image/webp;base64," + base64.b64encode(f.read()).decode()
    else:
        src = row["gif_url"]

    parts = [
        f'<article class="card" data-search="{esc(search_text)}" '
        f'data-category="{esc(row["category"])}">',
        '  <div class="head">',
        f'    <img src="{esc(src)}" alt="{esc(row["name"])}" loading="lazy">',
        '    <div class="meta">',
        f'      <h3>{esc(row["name"])}</h3>',
    ]
    parts.append(f'      <p class="tag">{esc(meta_lines[0])}</p>')
    for line in meta_lines[1:]:
        parts.append(f'      <p class="muscle">{esc(line)}</p>')
    parts.append("    </div>")
    parts.append("  </div>")
    parts.append('  <div class="desc">')
    if row["instructions"].get("zh"):
        parts.append(f'    <p class="zh"><b>【说明】</b>{esc(row["instructions"]["zh"])}</p>')
    if row["instructions"].get("en"):
        parts.append(f'    <p class="en">{esc(row["instructions"]["en"])}</p>')
    parts.append("  </div>")
    parts.append('  <table class="steps">')
    parts.append("    <tr><th>步骤</th><th>中文要领</th><th>English</th></tr>")
    parts.extend(f"    {r}" for r in step_rows)
    parts.append("  </table>")
    parts.append("</article>")
    return "\n".join(parts)


# ---------- 侧边导航 ----------
nav_items = []
for i, eq in enumerate(equip_order):
    nav_items.append(
        f'<a href="#eq-{i}">{esc(zh_of(EQUIPMENT_ZH, eq))} '
        f'<span class="en">{esc(eq)}</span>'
        f'<span class="cnt">{len(by_equip[eq])}</span></a>')
nav_html = "\n".join(nav_items)

# ---------- 锻炼部位筛选 ----------
cat_counts = Counter(e["category"] for e in data)
cat_chips = ['<button class="chip active" data-cat="">全部</button>']
for cat in CATEGORY_ZH:  # 按固定顺序
    cat_chips.append(
        f'<button class="chip" data-cat="{esc(cat)}">'
        f'{esc(CATEGORY_ZH[cat])}<span class="cnt">{cat_counts.get(cat, 0)}</span></button>')
chips_html = "\n".join(cat_chips)

# ---------- 章节 ----------
sections = []
for i, eq in enumerate(equip_order):
    cards = "\n".join(card_html(r) for r in by_equip[eq])
    sections.append(
        f'<section id="eq-{i}">\n'
        f'<h1>{esc(zh_of(EQUIPMENT_ZH, eq))}（{esc(eq)}）· {len(by_equip[eq])} 个动作</h1>\n'
        f'{cards}\n</section>')
sections_html = "\n".join(sections)

html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>健身动作大全（按器械分类）</title>
<style>
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: "Microsoft YaHei", "PingFang SC", sans-serif;
       background: #f4f6fa; color: #222; }}
#sidebar {{ position: fixed; left: 0; top: 0; bottom: 0; width: 270px;
       background: #16213e; color: #e8eef7; overflow-y: auto;
       padding: 18px 14px; }}
#sidebar h2 {{ font-size: 17px; margin: 0 6px 12px; color: #fff; }}
#search {{ width: 100%; padding: 9px 12px; border: none; border-radius: 8px;
       font-size: 13px; margin-bottom: 12px; outline: none; }}
.chips-title {{ font-size: 11px; color: #8fa0c0; margin: 10px 6px 6px;
       letter-spacing: 1px; }}
#chips {{ display: flex; flex-wrap: wrap; gap: 5px; margin-bottom: 8px; }}
.chip {{ display: inline-flex; align-items: center; gap: 4px;
       background: #26355c; color: #cdd6e8; border: none; border-radius: 12px;
       padding: 3px 9px; font-size: 12px; cursor: pointer; }}
.chip:hover {{ background: #354a80; color: #fff; }}
.chip.active {{ background: #e94560; color: #fff; }}
.chip .cnt {{ color: #8fa0c0; font-size: 10.5px; }}
.chip.active .cnt {{ color: #ffd4dc; }}
#sidebar nav a {{ display: flex; align-items: baseline; gap: 6px;
       color: #cdd6e8; text-decoration: none; font-size: 13px;
       padding: 5px 8px; border-radius: 6px; }}
#sidebar nav a:hover {{ background: #26355c; color: #fff; }}
#sidebar nav a .en {{ color: #8fa0c0; font-size: 11px; flex: 1; overflow: hidden;
       text-overflow: ellipsis; white-space: nowrap; }}
#sidebar nav a .cnt {{ color: #7c8db0; font-size: 11px; }}
#backtop {{ display: block; margin-top: 16px; text-align: center;
       color: #8fa0c0; font-size: 12px; text-decoration: none; }}
main {{ margin-left: 270px; padding: 28px 36px 60px; max-width: 1050px; }}
.cover {{ background: linear-gradient(135deg, #16213e, #0f3460);
       color: #fff; border-radius: 14px; padding: 44px 32px;
       text-align: center; margin-bottom: 10px; }}
.cover h1 {{ margin: 0 0 10px; font-size: 30px; }}
.cover p {{ margin: 4px 0; color: #c9d6ef; font-size: 14px; }}
section h1 {{ font-size: 21px; color: #16213e; border-bottom: 2px solid #16213e;
       padding-bottom: 7px; margin: 36px 0 14px; }}
.card {{ background: #fff; border-radius: 12px; padding: 18px;
       box-shadow: 0 1px 4px rgba(22, 33, 62, .08); margin: 14px 0; }}
.head {{ display: flex; gap: 18px; align-items: flex-start; }}
.head img {{ width: 180px; height: 180px; border-radius: 10px;
       background: #eef1f6; flex-shrink: 0; }}
.head h3 {{ margin: 0 0 6px; font-size: 17px; color: #0f3460; }}
.meta .tag {{ color: #666; font-size: 12.5px; margin: 0 0 4px; }}
.meta .muscle {{ color: #444; font-size: 13px; margin: 2px 0; }}
.desc {{ margin-top: 12px; }}
.desc .zh {{ font-size: 14px; line-height: 1.65; margin: 4px 0; }}
.desc .zh b {{ color: #0f3460; }}
.desc .en {{ font-size: 12.5px; line-height: 1.6; color: #666; margin: 4px 0; }}
.steps {{ width: 100%; border-collapse: collapse; margin-top: 12px; font-size: 13px; }}
.steps th {{ background: #e8eef7; color: #16213e; }}
.steps th, .steps td {{ border: 1px solid #d8dde5; padding: 6px 8px;
       vertical-align: top; text-align: left; }}
.steps td:first-child {{ width: 44px; text-align: center; color: #0f3460; font-weight: 600; }}
.steps td:nth-child(2) {{ width: 46%; }}
#menu-btn {{ display: none; }}
@media (max-width: 900px) {{
  #menu-btn {{ display: block; position: fixed; top: 10px; left: 10px;
       z-index: 100; background: #16213e; color: #fff; border: none;
       border-radius: 8px; padding: 8px 14px; font-size: 15px;
       box-shadow: 0 2px 6px rgba(0,0,0,.3); }}
  #sidebar {{ transform: translateX(-105%); transition: transform .25s ease;
       z-index: 99; width: 280px; box-shadow: 2px 0 12px rgba(0,0,0,.35); }}
  body.nav-open #sidebar {{ transform: translateX(0); }}
  main {{ margin-left: 0; padding: 56px 14px 40px; }}
  .head {{ flex-direction: column; align-items: center; text-align: center; }}
  .steps {{ font-size: 12px; }}
}}
</style>
</head>
<body>
<button id="menu-btn">☰ 菜单</button>
<aside id="sidebar">
  <h2>健身动作大全</h2>
  <input id="search" type="text" placeholder="搜索动作（中/英）…">
  <div class="chips-title">按锻炼部位筛选</div>
  <div id="chips">
{chips_html}
  </div>
  <div class="chips-title">按器械分类</div>
  <nav>
{nav_html}
  </nav>
  <a id="backtop" href="#">▲ 回到顶部</a>
</aside>
<main>
  <div class="cover">
    <h1>健身动作大全</h1>
    <p>按器械分类 · 中英双语 · GIF 动图示范</p>
    <p>共 {len(data)} 个动作 ｜ {len(by_equip)} 种器械</p>
  </div>
{sections_html}
</main>
<script>
const menuBtn = document.getElementById("menu-btn");
menuBtn.addEventListener("click", () =>
  document.body.classList.toggle("nav-open"));
document.querySelectorAll("#sidebar a, #sidebar .chip").forEach(el => {{
  el.addEventListener("click", () =>
    document.body.classList.remove("nav-open"));
}});
const input = document.getElementById("search");
let activeCat = "";
function applyFilter() {{
  const q = input.value.trim().toLowerCase();
  document.querySelectorAll("section").forEach(sec => {{
    let visible = 0;
    sec.querySelectorAll(".card").forEach(card => {{
      const textOk = !q || card.dataset.search.includes(q);
      const catOk = !activeCat || card.dataset.category === activeCat;
      const show = textOk && catOk;
      card.style.display = show ? "" : "none";
      if (show) visible++;
    }});
    const hideSec = visible === 0;
    sec.style.display = hideSec ? "none" : "";
    const link = document.querySelector(`nav a[href="#${{sec.id}}"]`);
    if (link) link.style.display = hideSec ? "none" : "";
  }});
}}
input.addEventListener("input", applyFilter);
document.querySelectorAll(".chip").forEach(chip => {{
  chip.addEventListener("click", () => {{
    document.querySelectorAll(".chip").forEach(c => c.classList.remove("active"));
    chip.classList.add("active");
    activeCat = chip.dataset.cat;
    applyFilter();
  }});
}});
</script>
</body>
</html>
"""

with open(OUT, "w", encoding="utf-8") as f:
    f.write(html_doc)

print(f"HTML generated: {OUT}")
print("Size: %.1f MB" % (os.path.getsize(OUT) / 1024 / 1024))
print("Sections:", len(by_equip))
if EMBED:
    print("Mode: single-file embed (animated WebP base64)")
