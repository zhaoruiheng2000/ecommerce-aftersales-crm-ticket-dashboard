# -*- coding: utf-8 -*-
"""生成 Excel 看板原型 05_售后工单CRM看板.xlsx（个人项目/模拟数据/沙盒验证）"""
import csv, json
from collections import Counter, defaultdict
from pathlib import Path
from openpyxl import Workbook
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ROOT = Path(r"D:\国内电商个人项目\04_售后工单CRM流程_数据看板")
SRC = ROOT / "04_模拟数据" / "04_模拟工单数据.csv"
OUT = ROOT / "05_看板原型" / "05_售后工单CRM看板.xlsx"
S = json.loads((ROOT / "00_管理" / "analysis_stats.json").read_text(encoding="utf-8"))
with SRC.open(encoding="utf-8", newline="") as f:
    rd = csv.DictReader(f); cols = rd.fieldnames; rows = list(rd)

wb = Workbook()
ws = wb.active; ws.title = "看板总览"
HEAD = PatternFill("solid", fgColor="16324F")
SUB = PatternFill("solid", fgColor="E8F1FB")
HF = Font(color="FFFFFF", bold=True, size=10)
TF = Font(bold=True, size=15, color="16324F")

def put(ws, r, c, v, bold=False, fill=None, color=None):
    x = ws.cell(r, c, v)
    if bold: x.font = Font(bold=True, color=color or "16324F")
    if fill: x.fill = fill
    return x

put(ws, 1, 1, "电商售后工单 / CRM 数据看板（Excel原型）", True, color="16324F").font = Font(bold=True, size=16, color="16324F")
put(ws, 2, 1, "个人项目 / 模拟数据 / 沙盒验证｜统计时点 2026-12-24 18:00｜数据源 04_模拟工单数据.csv（600条）", color="64748B")
ws.merge_cells("A1:H1"); ws.merge_cells("A2:H2")

# 7个KPI
o = S["overall"]
kpis = [
    ("工单量", o["total"], "COUNT(DISTINCT 工单ID)"),
    ("办结率", round(o["closed"]/o["total"]*100,2), "已关闭/全部×100%"),
    ("首次响应时长(分)", o["avg_frt"], "AVG(响应-创建)，n=585"),
    ("平均处理时长(分)", o["avg_handling"], "AVG(处理时长)，n=499"),
    ("超时率", round(o["overtime"]/o["total"]*100,2), "超时数/全部×100%"),
    ("积压量", o["backlog"], "未关闭主单存量"),
    ("满意度", o["avg_csat"], "AVG(满意度)，n=312"),
]
for i, (name, val, formula) in enumerate(kpis):
    c = 1 + i * 2 if i < 4 else 1 + (i - 4) * 2
    r = 4 if i < 4 else 7
    put(ws, r, c, name, True, SUB)
    put(ws, r+1, c, val, True, color="C0504D" if name == "超时率" else "16324F")
    put(ws, r+2, c, formula, color="64748B")
    ws.column_dimensions[get_column_letter(c)].width = 18
    ws.column_dimensions[get_column_letter(c+1)].width = 4

def block(start_row, title, header, data, chart=None):
    put(ws, start_row, 1, title, True, SUB)
    for j, h in enumerate(header, 1):
        put(ws, start_row+1, j, h, True, HEAD, "FFFFFF")
    for i, row in enumerate(data, start_row+2):
        for j, v in enumerate(row, 1):
            put(ws, i, j, v)
    return start_row + 2 + len(data)

# ① 状态分布
r = block(10, "① 状态分布", ["状态", "工单量", "占比(%)"],
          [[x["状态"], x["n"], round(x["n"]/600*100,2)] for x in S["status_dist"]])
pie = PieChart(); pie.title = "状态分布（模拟数据）"
pie.add_data(Reference(ws, min_col=2, min_row=11, max_row=11+len(S["status_dist"])), titles_from_data=True)
pie.set_categories(Reference(ws, min_col=1, min_row=12, max_row=11+len(S["status_dist"])))
pie.width, pie.height = 11, 7
ws.add_chart(pie, "E10")

# ② 问题类型 Top7
r2 = block(r+2, "② 问题类型 Top7 与超时数", ["问题类型", "工单量", "超时数", "超时率(%)"],
           [[x["问题类型"], x["n"], x["overtime"], round(x["overtime"]/x["n"]*100,2)] for x in S["type_dist"][:7]])
bar = BarChart(); bar.type = "bar"; bar.title = "问题类型 Top7（模拟数据）"
bar.add_data(Reference(ws, min_col=2, min_row=r+3, max_row=r+2+7), titles_from_data=True)
bar.set_categories(Reference(ws, min_col=1, min_row=r+4, max_row=r+2+7))
bar.width, bar.height = 12, 8
ws.add_chart(bar, "E25")

# ③ 积压分布（按处理人Top8）
ag = sorted(S["agent_dist"], key=lambda x: -x["backlog"])[:8]
r3 = block(r2+2, "③ 积压分布（按处理人 Top8）", ["分配人", "积压数", "总工单", "超时数"],
           [[x["分配人"], x["backlog"], x["n"], x["overtime"]] for x in ag])

# ④ 超时率：优先级+地区
r4 = block(r3+2, "④ 超时率：按优先级与地区", ["维度", "分组", "工单量", "超时数", "超时率(%)"],
           [["优先级", x["优先级"], x["n"], x["overtime"], round(x["overtime"]/x["n"]*100,2)] for x in S["priority_dist"]] +
           [["地区", x["region"], x["n"], x["overtime"], round(x["overtime"]/x["n"]*100,2)] for x in S["region_dist"]])

# ⑤ 首次响应时长按优先级
frt_by = {}
for x in rows:
    if x["首次响应时间"]:
        from datetime import datetime
        m = (datetime.strptime(x["首次响应时间"], "%Y-%m-%d %H:%M") - datetime.strptime(x["创建时间"], "%Y-%m-%d %H:%M")).total_seconds()/60
        frt_by.setdefault(x["优先级"], []).append(m)
r5 = block(r4+2, "⑤ 首次响应时长（按优先级）", ["优先级", "平均首次响应(分)", "SLA目标(分)", "样本量"],
           [[p, round(sum(frt_by[p])/len(frt_by[p]),2), {"P0":10,"P1":30,"P2":120,"P3":240}[p], len(frt_by[p])] for p in ["P0","P1","P2","P3"]])

# ⑥ 满意度分布与超时关联
sat = Counter(x["满意度"] for x in rows if x["满意度"])
r6 = block(r5+2, "⑥ 满意度分布与超时关联", ["评分", "工单数"],
           [[s+"分", sat[s]] for s in ["5","4","3","2","1"]] +
           [["未超时平均分", S["csat_by_overtime"][1]["avg_csat"]], ["超时平均分", S["csat_by_overtime"][0]["avg_csat"]]])

# ⑦ 坐席热点表
r7 = block(r6+2, "⑦ 超时坐席热点表（Top10）", ["分配人", "工单量", "超时数", "超时率(%)", "积压数"],
           [[x["分配人"], x["n"], x["overtime"], round(x["overtime"]/x["n"]*100,2), x["backlog"]] for x in S["agent_dist"][:10]])
put(ws, r7+2, 1, "口径与权限说明：主单去重；超时=C1响应/C2处理/C3在途/C4升级任一；明细导出需主管审批+二次确认+审计留痕；全部为模拟数据。", color="64748B")

# 筛选维度页
w2 = wb.create_sheet("筛选维度")
put(w2, 1, 1, "看板筛选维度与可选值（模拟数据）", True, SUB)
dims = [
    ("月份", sorted(set(x["创建时间"][:7] for x in rows))),
    ("地区", ["HD华东", "HN华南", "HB华北", "XN西南", "TL升级池"]),
    ("优先级", ["P0", "P1", "P2", "P3"]),
    ("问题类型", sorted(set(x["问题类型"] for x in rows))),
    ("状态", ["新建", "待分配", "处理中", "待回访", "已关闭", "超时升级"]),
    ("分配人", sorted(set(x["分配人"] for x in rows))),
]
for i, (k, v) in enumerate(dims, 3):
    put(w2, i, 1, k, True); put(w2, i, 2, " / ".join(v))
w2.column_dimensions["A"].width = 16; w2.column_dimensions["B"].width = 110

# 明细页（可筛选）
w3 = wb.create_sheet("数据明细")
for j, h in enumerate(cols, 1):
    put(w3, 1, j, h, True, HEAD, "FFFFFF")
for i, x in enumerate(rows, 2):
    for j, c in enumerate(cols, 1):
        put(w3, i, j, x[c])
for j in range(1, len(cols)+1):
    w3.column_dimensions[get_column_letter(j)].width = 20
w3.auto_filter.ref = f"A1:{get_column_letter(len(cols))}{len(rows)+1}"
w3.freeze_panes = "A2"

for c in range(1, 9):
    ws.column_dimensions[get_column_letter(c)].width = ws.column_dimensions[get_column_letter(c)].width or 16
ws.column_dimensions["A"].width = 20
wb.save(OUT)
print("OK:", OUT, "sheets=", wb.sheetnames)
