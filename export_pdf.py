# -*- coding: utf-8 -*-
"""按器械分类导出健身动作 PDF（中英双语，嵌入图片）"""
import json
import os
from collections import Counter

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Image,
    Table, TableStyle, PageBreak, KeepTogether, HRFlowable,
)
from reportlab.platypus.tableofcontents import TableOfContents

# ---------- 字体 ----------
pdfmetrics.registerFont(TTFont("MSYH", "C:/Windows/Fonts/msyh.ttc", subfontIndex=0))
pdfmetrics.registerFont(TTFont("SimHei", "C:/Windows/Fonts/simhei.ttf"))

# ---------- 翻译表 ----------
from translations import CATEGORY_ZH, EQUIPMENT_ZH, MUSCLE_ZH, zh_of

# ---------- 样式 ----------
S_TITLE = ParagraphStyle("Title", fontName="SimHei", fontSize=26, leading=34,
                         alignment=TA_CENTER, textColor=colors.HexColor("#1a1a2e"))
S_SUBTITLE = ParagraphStyle("Subtitle", fontName="MSYH", fontSize=12, leading=18,
                            alignment=TA_CENTER, textColor=colors.HexColor("#555555"))
S_H1 = ParagraphStyle("H1", fontName="SimHei", fontSize=17, leading=24,
                      textColor=colors.HexColor("#16213e"), spaceBefore=6, spaceAfter=6)
S_NAME = ParagraphStyle("Name", fontName="SimHei", fontSize=12.5, leading=17,
                        textColor=colors.HexColor("#0f3460"))
S_META = ParagraphStyle("Meta", fontName="MSYH", fontSize=8.5, leading=13,
                        textColor=colors.HexColor("#444444"))
S_BODY_ZH = ParagraphStyle("BodyZH", fontName="MSYH", fontSize=9, leading=14)
S_BODY_EN = ParagraphStyle("BodyEN", fontName="MSYH", fontSize=8, leading=12,
                           textColor=colors.HexColor("#555555"))
S_STEP_ZH = ParagraphStyle("StepZH", fontName="MSYH", fontSize=8.5, leading=12.5)
S_STEP_EN = ParagraphStyle("StepEN", fontName="MSYH", fontSize=7.5, leading=11,
                           textColor=colors.HexColor("#666666"))
S_LABEL = ParagraphStyle("Label", fontName="SimHei", fontSize=9, leading=13,
                         textColor=colors.HexColor("#0f3460"))

# ---------- 页眉页脚 ----------
def on_page(canv, doc):
    canv.saveState()
    canv.setFont("MSYH", 7.5)
    canv.setFillColor(colors.HexColor("#999999"))
    canv.drawCentredString(A4[0] / 2, 1.0 * cm, f"- {doc.page} -")
    canv.drawRightString(A4[0] - 1.6 * cm, 1.0 * cm, "健身动作大全 · 按器械分类")
    canv.restoreState()

# ---------- 章节标题（带书签，供目录引用） ----------
class Heading(Paragraph):
    def __init__(self, text, key):
        super().__init__(f'<a name="{key}"/>{text}', S_H1)
        self.key = key
        self.plain = text

# ---------- 单个动作卡片 ----------
def exercise_card(row):
    img_path = os.path.join(BASE_DIR, row["image"])
    img = Image(img_path, width=3.4 * cm, height=3.4 * cm)
    img.hAlign = "CENTER"

    cat = zh_of(CATEGORY_ZH, row["category"])
    eq = zh_of(EQUIPMENT_ZH, row["equipment"])
    target = zh_of(MUSCLE_ZH, row["target"])
    mg = zh_of(MUSCLE_ZH, row["muscle_group"])
    sec = "、".join(zh_of(MUSCLE_ZH, m) for m in row["secondary_muscles"])

    info = [
        Paragraph(f'<b>{row["name"]}</b>', S_NAME),
        Spacer(1, 3),
        Paragraph(f"部位：{cat} ｜ 器械：{eq} ｜ 编号：{row['id']}", S_META),
        Spacer(1, 2),
        Paragraph(f"目标肌群：{target}（{row['target']}）", S_META),
        Paragraph(f"主练肌群：{mg}（{row['muscle_group']}）", S_META),
        Paragraph(f"协同肌群：{sec}", S_META),
    ]
    head = Table([[img, info]], colWidths=[4.0 * cm, 12.4 * cm])
    head.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))

    parts = [head, Spacer(1, 4)]
    if row["instructions"].get("zh"):
        parts += [Paragraph('<font color="#0f3460">【说明】</font>'
                            + row["instructions"]["zh"], S_BODY_ZH),
                  Spacer(1, 2)]
    if row["instructions"].get("en"):
        parts += [Paragraph(row["instructions"]["en"], S_BODY_EN), Spacer(1, 4)]

    # 中英分步对照表
    steps_zh = row["instruction_steps"].get("zh", [])
    steps_en = row["instruction_steps"].get("en", [])
    step_rows = [[Paragraph("步骤", S_LABEL),
                  Paragraph("中文要领", S_LABEL),
                  Paragraph("English", S_LABEL)]]
    for i in range(max(len(steps_zh), len(steps_en))):
        step_rows.append([
            Paragraph(str(i + 1), S_STEP_ZH),
            Paragraph(steps_zh[i] if i < len(steps_zh) else "", S_STEP_ZH),
            Paragraph(steps_en[i] if i < len(steps_en) else "", S_STEP_EN),
        ])
    t = Table(step_rows, colWidths=[1.0 * cm, 7.5 * cm, 7.9 * cm], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eef7")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c8d0dc")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    # 头部与说明保持同页，分步表允许跨页
    return [KeepTogether(parts), t, Spacer(1, 8),
            HRFlowable(width="100%", thickness=0.5,
                       color=colors.HexColor("#d8dde5"))]

# ---------- 主流程 ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE_DIR, "exercises_by_equipment.pdf")

with open(os.path.join(BASE_DIR, "data/exercises.json"), "r", encoding="utf-8") as f:
    data = json.load(f)

by_equip = {}
for e in data:
    by_equip.setdefault(e["equipment"], []).append(e)

equip_order = sorted(by_equip.keys(), key=lambda k: -len(by_equip[k]))
cat_order = {c: i for i, c in enumerate(CATEGORY_ZH)}
for eq in equip_order:
    by_equip[eq].sort(key=lambda e: (cat_order.get(e["category"], 99), e["name"]))

doc = BaseDocTemplate(OUT, pagesize=A4,
                      leftMargin=1.6 * cm, rightMargin=1.6 * cm,
                      topMargin=1.8 * cm, bottomMargin=1.6 * cm,
                      title="健身动作大全（按器械分类）", author="exercises-dataset")
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")
doc.addPageTemplates([PageTemplate(id="page", frames=[frame], onPage=on_page)])

story = []

# 封面
story.append(Spacer(1, 5 * cm))
story.append(Paragraph("健身动作大全", S_TITLE))
story.append(Spacer(1, 0.6 * cm))
story.append(Paragraph("按器械分类 · 中英双语 · 图文并茂", S_SUBTITLE))
story.append(Spacer(1, 2 * cm))
story.append(Paragraph(f"共 {len(data)} 个动作 ｜ {len(by_equip)} 种器械 ｜ "
                       f"{sum(1 for e in data if e['instructions'].get('zh'))} 个含中文说明",
                       S_SUBTITLE))
story.append(PageBreak())

# 目录
toc = TableOfContents()
toc.levelStyles = [ParagraphStyle("TOC1", fontName="MSYH", fontSize=11,
                                  leading=18, leftIndent=6)]
story.append(Paragraph("目录", S_H1))
story.append(Spacer(1, 6))
story.append(toc)
story.append(PageBreak())

# 各章节
def after_flowable(flowable):
    if isinstance(flowable, Heading):
        doc.notify("TOCEntry", (0, flowable.plain, doc.page))
        doc.canv.bookmarkPage(flowable.key)
        doc.canv.addOutlineEntry(flowable.plain, flowable.key, level=0)

for eq in equip_order:
    items = by_equip[eq]
    zh_eq = zh_of(EQUIPMENT_ZH, eq)
    story.append(Heading(f"{zh_eq}（{eq}）· {len(items)} 个动作", f"equip_{eq}"))
    story.append(Spacer(1, 4))
    for row in items:
        story += exercise_card(row)
    story.append(PageBreak())

doc.afterFlowable = after_flowable
doc.multiBuild(story)
print(f"PDF generated: {OUT}")

# 报告
print("Sections:", len(by_equip))
for eq in equip_order:
    print(f"  {eq}: {len(by_equip[eq])}")
print("Size: %.1f MB" % (os.path.getsize(OUT) / 1024 / 1024))
