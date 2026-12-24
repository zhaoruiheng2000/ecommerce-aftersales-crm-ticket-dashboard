# -*- coding: utf-8 -*-
"""用 Excel(openpyxl) 对模拟工单做基础分析：04_基础分析.xlsx（个人项目/模拟数据/沙盒验证）"""
import csv, json, sqlite3
from collections import Counter, defaultdict
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ROOT = Path(r"D:\国内电商个人项目\04_售后工单CRM流程_数据看板")
SRC = ROOT / "04_模拟数据" / "04_模拟工单数据.csv"
OUT = ROOT / "04_模拟数据" / "04_基础分析.xlsx"
STATS = json.loads((ROOT / "00_管理" / "analysis_stats.json").read_text(encoding="utf-8"))

with SRC.open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
cols = list(rows[0].keys())

wb = Workbook()
wb.remove(wb.active)
HEAD = PatternFill("solid", fgColor="16324F")
HFont = Font(color="FFFFFF", bold=True, size=10)
TITLE = Font(bold=True, size=12, color="16324F")

def sheet(name, header, data, widths=None, note=None):
    ws = wb.create_sheet(name)
    r0 = 1
    if note:
        ws.cell(1, 1, note).font = Font(size=9, color="64748B", italic=True)
        r0 = 2
    for j, h in enumerate(header, 1):
        c = ws.cell(r0, j, h)
        c.fill = HEAD; c.font = HFont; c.alignment = Alignment(horizontal="center")
    for i, row in enumerate(data, r0 + 1):
        for j, v in enumerate(row, 1):
            ws.cell(i, j, v)
    for j in range(1, len(header) + 1):
        ws.column_dimensions[get_column_letter(j)].width = (widths[j-1] if widths else 18)
    ws.freeze_panes = f"A{r0+1}"
    return ws

o = STATS["overall"]
summary = [
    ["工单总量(条)", o["total"], "COUNT(DISTINCT 工单ID)", "样本量600条模拟工单"],
    ["已关闭(条)", o["closed"], "COUNT(状态='已关闭')", ""],
    ["办结率(%)", round(o["closed"]/o["total"]*100, 2), "已关闭/全部×100%", ""],
    ["超时工单(条)", o["overtime"], "COUNT(超时标记='是')", ""],
    ["超时率(%)", round(o["overtime"]/o["total"]*100, 2), "超时数/全部×100%", ""],
    ["平均首次响应时长(分钟)", o["avg_frt"], "AVG(首次响应时间-创建时间)", "仅非空响应"],
    ["平均处理时长(分钟)", o["avg_handling"], "AVG(处理时长)", "仅已关闭/待回访"],
    ["积压工单(条)", o["backlog"], "状态 IN (新建,待分配,处理中,超时升级)", "统计时点2026-12-24 18:00"],
    ["一次解决率(%)", round(STATS["fcr"]["fcr_n"]/STATS["fcr"]["closed_n"]*100, 2),
     "无7日内同键新单的已关闭数/已关闭数×100%", "同键=用户ID+订单号+问题类型"],
    ["平均满意度(分)", o["avg_csat"], "AVG(满意度)", f"评价数={o['csat_n']}"],
    ["评价率(%)", round(o["csat_n"]/o["closed"]*100, 2), "评价数/已关闭数×100%", ""],
]
sheet("汇总指标", ["指标", "模拟值", "计算公式", "口径说明"], summary,
      [26, 14, 46, 40], "个人项目/模拟数据/沙盒验证｜SQL+Excel基础分析｜统计时点2026-12-24 18:00")

def dist_table(key, extra=None):
    cnt = Counter(r[key] for r in rows)
    ot = Counter(r[key] for r in rows if r["超时标记"] == "是")
    data = []
    for k, n in cnt.most_common():
        rate = round(ot[k]/n*100, 2)
        data.append([k, n, ot[k], rate])
    return data

for name, key in [("状态分布", "状态"), ("问题类型分布", "问题类型"), ("优先级分布", "优先级"), ("坐席分布", "分配人")]:
    sheet(name, [key, "工单量", "超时数", "超时率(%)"], dist_table(key), [20, 12, 12, 14],
          "个人项目/模拟数据/沙盒验证｜超时率=超时数/工单量×100%")

reg = defaultdict(lambda: [0, 0, 0])
for r in rows:
    g = "TL升级池" if r["分配人"].startswith("TL") else r["分配人"][3:5]
    reg[g][0] += 1
    if r["超时标记"] == "是": reg[g][1] += 1
    if r["状态"] not in ("已关闭", "待回访"): reg[g][2] += 1
sheet("地区分布", ["地区", "工单量", "超时数", "超时率(%)", "积压数"],
      [[k, v[0], v[1], round(v[1]/v[0]*100, 2), v[2]] for k, v in sorted(reg.items(), key=lambda x: -x[1][0])],
      [14, 12, 12, 14, 12], "个人项目/模拟数据/沙盒验证｜HD华东/HN华南/HB华北/XN西南/TL升级池")

sheet("月度趋势", ["月份", "工单量", "超时数", "超时率(%)"],
      [[x["ym"], x["n"], x["overtime"], round(x["overtime"]/x["n"]*100, 2)] for x in STATS["monthly"]],
      [14, 12, 12, 14], "个人项目/模拟数据/沙盒验证｜按创建时间归属月份")

sheet("明细数据", cols, [[r[c] for c in cols] for r in rows], [20]*len(cols),
      "个人项目/模拟数据/沙盒验证｜与04_模拟工单数据.csv完全一致，共600条")

wb.save(OUT)
print("OK:", OUT, "sheets=", wb.sheetnames)
