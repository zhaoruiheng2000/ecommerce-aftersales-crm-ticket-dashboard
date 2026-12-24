# -*- coding: utf-8 -*-
"""生成看板截图 08_看板截图.png（个人项目/模拟数据/沙盒验证）"""
import csv, json
from collections import Counter
from datetime import datetime
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import FancyBboxPatch

ROOT = Path(r"D:\国内电商个人项目\04_售后工单CRM流程_数据看板")
S = json.loads((ROOT / "00_管理" / "analysis_stats.json").read_text(encoding="utf-8"))
with (ROOT / "04_模拟数据" / "04_模拟工单数据.csv").open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
OUT = ROOT / "08_截图与演示" / "08_看板截图.png"

FP = FontProperties(fname="C:/Windows/Fonts/msyh.ttc")
FPB = FontProperties(fname="C:/Windows/Fonts/msyhbd.ttc")
BLUE, GREEN, ORANGE, RED, PURPLE, GREY = "#2e6fb7", "#2c8a5b", "#d97706", "#c0504d", "#6c4ab6", "#94a3b8"
INK, SUB = "#16324f", "#64748b"

fig = plt.figure(figsize=(20, 12.8), dpi=130, facecolor="#f4f7fb")
fig.text(0.028, 0.962, "电商售后工单 / CRM 数据看板", fontproperties=FPB, fontsize=20, color="white", va="center")
fig.text(0.028, 0.930, "端到端流程可视化 · 7大模块 · 统计时点 2026-12-24 18:00 · 数据源 04_模拟工单数据.csv",
         fontproperties=FP, fontsize=10, color="#cbd9e8")
fig.text(0.972, 0.962, "个人项目 / 模拟数据 / 沙盒验证", fontproperties=FPB, fontsize=10.5,
         color="#eaf2fb", ha="right", va="center")
fig.patches.append(FancyBboxPatch((0, 0.908), 1, 0.092, transform=fig.transFigure,
                                  boxstyle="square,pad=0", facecolor="#16324f", edgecolor="none", zorder=-1))
fig.patches.append(FancyBboxPatch((0.02, 0.884), 0.96, 0.018, transform=fig.transFigure,
                                  boxstyle="round,pad=0.002,rounding_size=0.004", facecolor="white",
                                  edgecolor="#e2e8f0", linewidth=0.8, zorder=-1))
fig.text(0.032, 0.893, "筛选：月份[全部]  地区[全部]  优先级[全部]  问题类型[全部]  状态[全部]  分配人[全部]      口径：主单ID去重；超时=C1响应/C2处理/C3在途/C4升级任一",
         fontproperties=FP, fontsize=9, color="#475569", va="center")

gs = fig.add_gridspec(4, 6, height_ratios=[1.05, 2.55, 2.55, 2.05],
                      hspace=0.55, wspace=0.45, left=0.035, right=0.975, top=0.865, bottom=0.045)

def panel(ax, title, desc):
    ax.set_facecolor("white")
    ax.set_title(title, fontproperties=FPB, fontsize=11.5, color=INK, loc="left", pad=26)
    ax.text(0, 1.07, desc, transform=ax.transAxes, fontproperties=FP, fontsize=8.3, color=SUB, va="bottom")
    for sp in ax.spines.values(): sp.set_visible(False)
    ax.tick_params(axis="both", labelsize=8.5, colors="#475569")
    for lab in ax.get_xticklabels() + ax.get_yticklabels(): lab.set_fontproperties(FP); lab.set_fontsize(8.5)

# KPI 行
o = S["overall"]
kpis = [
    ("工单量", f"{o['total']} 条", "COUNT(DISTINCT 工单ID)"),
    ("办结率", f"{o['closed']/o['total']*100:.2f}%", "已关闭/全部×100%"),
    ("首次响应时长", f"{o['avg_frt']:.1f} 分", "AVG(响应-创建) n=585"),
    ("平均处理时长", f"{o['avg_handling']:.1f} 分", "AVG(处理时长) n=499"),
    ("超时率", f"{o['overtime']/o['total']*100:.2f}%", "超时数/全部×100%"),
    ("积压量", f"{o['backlog']} 条", "未关闭主单存量"),
    ("满意度", f"{o['avg_csat']:.2f} 分", "AVG(满意度) n=312"),
]
sub0 = gs[0, :].subgridspec(1, 7, wspace=0.22)
for i, (name, val, formula) in enumerate(kpis):
    ax = fig.add_subplot(sub0[0, i]); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.02, 0.04), 0.96, 0.92, transform=ax.transAxes,
                                boxstyle="round,pad=0.02,rounding_size=0.06", facecolor="white",
                                edgecolor="#e2e8f0", linewidth=1))
    ax.text(0.09, 0.74, name, transform=ax.transAxes, fontproperties=FPB, fontsize=9.5, color=SUB)
    ax.text(0.09, 0.43, val, transform=ax.transAxes, fontproperties=FPB, fontsize=17,
            color=RED if name == "超时率" else INK)
    ax.text(0.09, 0.16, formula, transform=ax.transAxes, fontproperties=FP, fontsize=7.6, color="#94a3b8")

# ① 状态分布（环形）
ax = fig.add_subplot(gs[1, 0:2]); panel(ax, "① 状态分布", "状态分组 COUNT(工单ID)；已关闭=办结，其余为在途")
sd = S["status_dist"]
cols = [GREEN, BLUE, ORANGE, PURPLE, "#0ea5e9", RED]
wedges, _ = ax.pie([x["n"] for x in sd], colors=cols[:len(sd)], startangle=90,
                   wedgeprops=dict(width=0.36, edgecolor="white", linewidth=1.5))
ax.text(0, 0.05, "600", ha="center", fontproperties=FPB, fontsize=18, color=INK)
ax.text(0, -0.22, "工单总数", ha="center", fontproperties=FP, fontsize=8.5, color=SUB)
ax.legend([f"{x['状态']}  {x['n']} ({x['n']/600*100:.1f}%)" for x in sd],
          prop=FP, fontsize=8.5, loc="center left", bbox_to_anchor=(0.98, 0.5), frameon=False)

# ② 问题类型 Top7
ax = fig.add_subplot(gs[1, 2:4]); panel(ax, "② 问题类型 Top7 与超时数", "按问题类型聚合工单量与超时标记='是'数量")
t7 = S["type_dist"][:7][::-1]
y = range(len(t7))
ax.barh([i+0.18 for i in y], [x["n"] for x in t7], height=0.34, color=BLUE, label="工单量")
ax.barh([i-0.18 for i in y], [x["overtime"] for x in t7], height=0.34, color=ORANGE, label="超时数")
ax.set_yticks(list(y)); ax.set_yticklabels([x["问题类型"] for x in t7])
for i, x in enumerate(t7):
    ax.text(x["n"]+1.5, i+0.18, str(x["n"]), va="center", fontproperties=FP, fontsize=8, color=INK)
ax.set_xlim(0, 135); ax.grid(axis="x", color="#e2e8f0", lw=0.7); ax.set_axisbelow(True)
ax.legend(prop=FP, fontsize=8.5, frameon=False, loc="lower right")

# ③ 积压分布按处理人 Top8
ax = fig.add_subplot(gs[1, 4:6]); panel(ax, "③ 积压分布（按处理人 Top8）", "状态∈新建/待分配/处理中/超时升级，统计时点存量")
b8 = sorted(S["agent_dist"], key=lambda x: -x["backlog"])[:8][::-1]
ax.barh([x["分配人"] for x in b8], [x["backlog"] for x in b8],
        color=[ORANGE if x["分配人"].startswith("TL") else PURPLE for x in b8])
for i, x in enumerate(b8):
    ax.text(x["backlog"]+0.2, i, str(x["backlog"]), va="center", fontproperties=FP, fontsize=8.5, color=INK)
ax.set_xlim(0, max(x["backlog"] for x in b8)*1.22)
ax.grid(axis="x", color="#e2e8f0", lw=0.7); ax.set_axisbelow(True)

# ④ 超时率按优先级与地区
ax = fig.add_subplot(gs[2, 0:2]); panel(ax, "④ 超时率：按优先级与地区", "公式：COUNT(超时标记='是')/COUNT(全部)×100%")
cats = ["P0", "P1", "P2", "P3", "HD", "HN", "HB", "XN", "TL池"]
vals = ([x["overtime"]/x["n"]*100 for x in S["priority_dist"]] +
        [x["overtime"]/x["n"]*100 for x in S["region_dist"]])
colors = [ORANGE]*4 + [BLUE]*5
ax.bar(cats, vals, color=colors, width=0.68)
for i, v in enumerate(vals):
    ax.text(i, v+1.5, f"{v:.1f}%", ha="center", fontproperties=FP, fontsize=7.8, color=INK)
ax.set_ylim(0, 115); ax.set_ylabel("超时率(%)", fontproperties=FP, fontsize=8.5)
ax.grid(axis="y", color="#e2e8f0", lw=0.7); ax.set_axisbelow(True)
ax.text(0.02, 0.93, "左：优先级", transform=ax.transAxes, fontproperties=FP, fontsize=8, color=ORANGE)
ax.text(0.50, 0.93, "右：地区", transform=ax.transAxes, fontproperties=FP, fontsize=8, color=BLUE)

# ⑤ 首次响应时长按优先级
ax = fig.add_subplot(gs[2, 2:4]); panel(ax, "⑤ 首次响应时长与SLA目标（按优先级）", "AVG((首次响应时间-创建时间)分钟)，仅非空响应")
frt_by = {}
for x in rows:
    if x["首次响应时间"]:
        m = (datetime.strptime(x["首次响应时间"], "%Y-%m-%d %H:%M") -
             datetime.strptime(x["创建时间"], "%Y-%m-%d %H:%M")).total_seconds()/60
        frt_by.setdefault(x["优先级"], []).append(m)
pr = ["P0", "P1", "P2", "P3"]
avg_f = [sum(frt_by[p])/len(frt_by[p]) for p in pr]
tgt = [10, 30, 120, 240]
ax.bar([i-0.18 for i in range(4)], avg_f, width=0.34, color=GREEN, label="实际平均")
ax.bar([i+0.18 for i in range(4)], tgt, width=0.34, color="#cbd5e1", label="SLA目标")
for i, v in enumerate(avg_f):
    ax.text(i-0.18, v+6, f"{v:.1f}", ha="center", fontproperties=FP, fontsize=8, color=INK)
ax.set_xticks(range(4)); ax.set_xticklabels(pr); ax.set_ylabel("分钟", fontproperties=FP, fontsize=8.5)
ax.set_ylim(0, 300); ax.grid(axis="y", color="#e2e8f0", lw=0.7); ax.set_axisbelow(True)
ax.legend(prop=FP, fontsize=8.5, frameon=False, loc="upper right")

# ⑥ 满意度分布与超时关联
ax = fig.add_subplot(gs[2, 4:6]); panel(ax, "⑥ 满意度分布与超时关联", "AVG(满意度) 1~5分，仅已评价工单 n=312")
sat = Counter(x["满意度"] for x in rows if x["满意度"])
scores = ["5分", "4分", "3分", "2分", "1分"]
xs = [0, 1, 2, 3, 4]
sat_vals = [sat[s.split("分")[0]] for s in scores]
ax.bar(xs, sat_vals, color=[GREEN, GREEN, ORANGE, RED, RED], width=0.6)
for i, v in enumerate(sat_vals):
    ax.text(i, v+3, str(v), ha="center", fontproperties=FP, fontsize=8.5, color=INK)
ax.set_xticks(xs); ax.set_xticklabels(scores)
so = {x["超时标记"]: x["avg_csat"] for x in S["csat_by_overtime"]}
ax.set_xlim(-0.6, 9.0)
ax.text(5.2, 120, f"未超时满意度：{so['否']:.2f} 分", fontproperties=FPB, fontsize=9, color=GREEN)
ax.text(5.2, 86, f"超时满意度：{so['是']:.2f} 分", fontproperties=FPB, fontsize=9, color=RED)
ax.text(5.2, 52, "评价率：65.41%（312/477）", fontproperties=FP, fontsize=8.5, color=SUB)
ax.set_ylim(0, 175); ax.grid(axis="y", color="#e2e8f0", lw=0.7); ax.set_axisbelow(True)

# ⑦ 超时坐席热点表
ax = fig.add_subplot(gs[3, :]); ax.axis("off")
ax.set_title("⑦ 超时坐席热点表（Top10，用于下钻定位瓶颈）", fontproperties=FPB, fontsize=11.5, color=INK, loc="left", pad=22)
ax.text(0, 1.055, "超时率=超时数/该坐席工单量×100%；橙色标记为模拟热点（>40%）；真实业务结果以【】占位",
        transform=ax.transAxes, fontproperties=FP, fontsize=8.3, color=SUB)
cols_t = ["分配人", "工单量", "超时数", "超时率", "积压数", "模拟判定"]
data_t = [[x["分配人"], x["n"], x["overtime"], f"{x['overtime']/x['n']*100:.2f}%", x["backlog"],
           "热点" if x["overtime"]/x["n"] > 0.4 else "常规"] for x in S["agent_dist"][:10]]
tbl = ax.table(cellText=data_t, colLabels=cols_t, cellLoc="center", colLoc="center",
               bbox=[0, 0.02, 1, 0.92], colWidths=[0.16, 0.12, 0.12, 0.14, 0.12, 0.14])
tbl.auto_set_font_size(False); tbl.set_fontsize(9)
for (r0, c0), cell in tbl.get_celld().items():
    cell.set_edgecolor("#e2e8f0"); cell.set_linewidth(0.7)
    cell.set_text_props(fontproperties=FPB if r0 == 0 else FP,
                        color="white" if r0 == 0 else INK,
                        fontsize=9 if r0 == 0 else 8.8)
    if r0 == 0: cell.set_facecolor("#16324f")
    else: cell.set_facecolor("#fef7ee" if data_t[r0-1][5] == "热点" else ("white" if r0 % 2 else "#f8fafc"))

fig.text(0.028, 0.018, "数据来源：04_模拟工单数据.csv（600条，seed=20261224）｜指标口径：03_指标口径表.csv M01~M08｜"
         "权限：默认聚合展示，明细导出按 RBAC 审批+二次确认+审计留痕｜非真实公司业绩",
         fontproperties=FP, fontsize=8.5, color=SUB)
plt.savefig(OUT, dpi=130, facecolor="#f4f7fb")
plt.close()
print("OK:", OUT)
