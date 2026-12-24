# -*- coding: utf-8 -*-
"""生成 01_工单泳道图.png（个人项目/模拟数据/沙盒验证）"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.font_manager import FontProperties

FP = FontProperties(fname="C:/Windows/Fonts/msyh.ttc")
FPB = FontProperties(fname="C:/Windows/Fonts/msyhbd.ttc")
OUT = r"D:\国内电商个人项目\04_售后工单CRM流程_数据看板\01_流程调研\01_工单泳道图.png"

LANES = ["客户", "AI客服前端", "客服（工单后台）", "主管", "仓储·财务", "系统·规则引擎"]
COLS = ["S1 咨询/售后申请", "S2 工单创建", "S3 自动分配", "S4 处理", "S5 回访", "S6 关闭"]
CX = [4.3, 7.6, 10.9, 14.2, 17.5, 20.8]
CW = 3.0
LY = [11.2 - i * 1.62 for i in range(6)]
LH = 1.34

C_MAIN = "#E8F1FB"; E_MAIN = "#2E6FB7"
C_AI = "#E7F6EE"; E_AI = "#2C8A5B"
C_SYS = "#F0ECFA"; E_SYS = "#6C4AB6"
C_EXC = "#FFF0E0"; E_EXC = "#D97706"
C_COOP = "#FDF2F2"; E_COOP = "#C0504D"

boxes = {}
def add(key, lane, col, text, fc=C_MAIN, ec=E_MAIN, fs=9.0, w=2.72, h=1.02, dy=0.0):
    x = CX[col] - w / 2
    y = LY[lane] - h / 2 + dy
    boxes[key] = (x, y, w, h)
    return (x, y, w, h, text, fc, ec, fs)

specs = [
    ("c_s1", 0, 0, "发起咨询/售后申请\n订单号 · 凭证", C_MAIN, E_MAIN, 9.0),
    ("c_s2", 0, 1, "确认信息", C_MAIN, E_MAIN, 9.0),
    ("c_s4", 0, 3, "补充凭证 / 确认方案", C_MAIN, E_MAIN, 8.5),
    ("c_s5", 0, 4, "满意度评价与确认", C_MAIN, E_MAIN, 9.0),
    ("c_s6", 0, 5, "结果闭环", C_MAIN, E_MAIN, 9.0),

    ("ai_s1", 1, 0, "意图识别 / 自助分流\n无法闭环→转人工", C_AI, E_AI, 8.7),
    ("ai_s2", 1, 1, "会话摘要 · 问题分类\n字段预填（待人工确认）", C_AI, E_AI, 8.5),

    ("cs_s2", 2, 1, "核对并正式建单", C_MAIN, E_MAIN, 9.0),
    ("cs_s3", 2, 2, "接收分配", C_MAIN, E_MAIN, 9.0),
    ("cs_s4", 2, 3, "核查处理\n发起协同子任务", C_MAIN, E_MAIN, 8.8),
    ("cs_s5", 2, 4, "回访确认", C_MAIN, E_MAIN, 9.0),
    ("cs_s6", 2, 5, "关闭归档", C_MAIN, E_MAIN, 9.0),

    ("tl_s3", 3, 2, "分配失败兜底\n人工改派", C_EXC, E_EXC, 8.5),
    ("tl_s4", 3, 3, "超时升级接管\n改派 / 加资源", C_EXC, E_EXC, 8.6),
    ("tl_s5", 3, 4, "争议复核", C_MAIN, E_MAIN, 8.8),

    ("co_s4", 4, 3, "仓储：收货 / 补发 / 换货\n财务：退款 / 补偿 / 发票", C_COOP, E_COOP, 8.3),

    ("sy_s2", 5, 1, "重复单检测 · 字段校验", C_SYS, E_SYS, 8.4),
    ("sy_s2b", 5, 1, "重复单→合并关联", C_EXC, E_EXC, 8.0),
    ("sy_s3", 5, 2, "四维自动分配\n品类·地区·负载·优先级\n计算SLA截止", C_SYS, E_SYS, 8.2),
    ("sy_s4", 5, 3, "SLA倒计时\n超时判定", C_SYS, E_SYS, 8.5),
    ("sy_s5", 5, 4, "重开判定", C_SYS, E_SYS, 8.5),
    ("sy_s6", 5, 5, "关闭校验 · 审计留痕", C_SYS, E_SYS, 8.4),
]

def arrow(a, b, color="#64748B", style="-|>", ls="-", conn="arc3,rad=0.0", lw=1.3):
    x1, y1, w1, h1 = boxes[a]
    x2, y2, w2, h2 = boxes[b]
    p = FancyArrowPatch((x1 + w1 / 2, y1 + h1 / 2), (x2 + w2 / 2, y2 + h2 / 2),
                        arrowstyle=style, mutation_scale=11, color=color,
                        linewidth=lw, linestyle=ls, connectionstyle=conn,
                        shrinkA=6, shrinkB=6, zorder=3)
    ax.add_patch(p)

fig, ax = plt.subplots(figsize=(20, 11.5), dpi=130)
fig.patch.set_facecolor("white")
ax.set_facecolor("white")
ax.set_xlim(0, 22.6)
ax.set_ylim(-0.5, 13.3)
ax.axis("off")

# 标题
ax.text(0.35, 13.05, "电商售后工单 / CRM 端到端泳道图", fontproperties=FPB, fontsize=19, color="#16324F")
ax.text(22.25, 13.08, "个人项目 / 模拟数据 / 沙盒验证", fontproperties=FP, fontsize=10,
        color="#64748B", ha="right")
ax.text(0.35, 12.62, "主干：咨询/申请 → 建单 → 四维自动分配 → 处理 → 回访 → 关闭    |    橙色虚线 = 异常与超时升级分支",
        fontproperties=FP, fontsize=10, color="#475569")

# 阶段表头
for i, name in enumerate(COLS):
    ax.add_patch(FancyBboxPatch((CX[i] - CW / 2 - 0.06, 11.95), CW + 0.12, 0.46,
                                boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor="#16324F", edgecolor="none", zorder=1))
    ax.text(CX[i], 12.18, name, fontproperties=FPB, fontsize=10.5, color="white",
            ha="center", va="center", zorder=2)

# 泳道底板与标签
lane_colors = ["#F8FAFC", "#F0FDF6", "#F8FAFC", "#FFFBEB", "#FEF6F6", "#F7F5FD"]
for i, name in enumerate(LANES):
    y0 = LY[i] - LH / 2
    ax.add_patch(FancyBboxPatch((0.35, y0), 22.05, LH,
                                boxstyle="round,pad=0.01,rounding_size=0.04",
                                facecolor=lane_colors[i], edgecolor="#CBD5E1", linewidth=0.8, zorder=0))
    ax.add_patch(FancyBboxPatch((0.45, y0 + 0.12), 2.45, LH - 0.24,
                                boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor="#E2E8F0", edgecolor="#94A3B8", linewidth=0.7, zorder=1))
    ax.text(1.675, LY[i], name, fontproperties=FPB, fontsize=10.5, color="#1E293B",
            ha="center", va="center", zorder=2)
    if i < 5:
        ax.plot([CX[0] - CW / 2, CX[5] + CW / 2], [y0 - 0.14, y0 - 0.14], color="#E2E8F0", lw=0.6, zorder=0)

# 节点
for key, lane, col, text, fc, ec, fs, *rest in specs:
    dy = rest[0] if rest else 0.0
    w = 2.72
    h = 0.72 if key == "sy_s2b" or (key.startswith("sy_s2") and dy != 0) else 1.02
    if key == "sy_s2":
        h = 0.66; dy = 0.23
    if key == "sy_s2b":
        h = 0.60; dy = -0.24
    x, y = CX[col] - w / 2, LY[lane] - h / 2 + dy
    boxes[key] = (x, y, w, h)
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.03,rounding_size=0.12",
                                facecolor=fc, edgecolor=ec, linewidth=1.35, zorder=4))
    ax.text(x + w / 2, y + h / 2, text, fontproperties=FP, fontsize=fs, color="#1E293B",
            ha="center", va="center", linespacing=1.28, zorder=5)

# 主干箭头
for a, b in [
    ("c_s1", "ai_s1"), ("ai_s1", "ai_s2"), ("ai_s2", "cs_s2"), ("c_s2", "cs_s2"),
    ("cs_s2", "sy_s2"), ("sy_s2", "sy_s3"), ("cs_s2", "cs_s3"), ("cs_s3", "cs_s4"),
    ("sy_s3", "sy_s4"), ("cs_s4", "cs_s5"), ("cs_s5", "c_s5"), ("c_s4", "cs_s4"),
    ("cs_s5", "cs_s6"), ("cs_s6", "sy_s6"), ("sy_s5", "sy_s6"), ("c_s6", "cs_s6"),
    ("cs_s4", "co_s4"), ("co_s4", "cs_s4"), ("sy_s4", "sy_s5"),
]:
    arrow(a, b, color="#2E6FB7" if not (a.startswith("ai") or b.startswith("ai")) else "#2C8A5B",
          conn="arc3,rad=0.08" if a == "co_s4" else "arc3,rad=0.0")

# 异常分支箭头（橙色虚线）
for a, b in [
    ("sy_s2", "sy_s2b"), ("sy_s3", "tl_s3"), ("tl_s3", "cs_s3"),
    ("sy_s4", "tl_s4"), ("tl_s4", "cs_s4"), ("cs_s5", "sy_s5"),
]:
    arrow(a, b, color="#D97706", ls="--", conn="arc3,rad=-0.12")

# 图例
ax.text(0.45, 0.12, "图例：  ", fontproperties=FPB, fontsize=9.5, color="#334155")
for i, (fc, ec, label) in enumerate([
    (C_MAIN, E_MAIN, "客服/客户主流程"), (C_AI, E_AI, "AI前端"),
    (C_SYS, E_SYS, "系统规则引擎"), (C_COOP, E_COOP, "仓储/财务协同"), (C_EXC, E_EXC, "异常/超时升级"),
]):
    x0 = 1.55 + i * 3.5
    ax.add_patch(FancyBboxPatch((x0, 0.04), 0.42, 0.24, boxstyle="round,pad=0.01,rounding_size=0.04",
                                facecolor=fc, edgecolor=ec, linewidth=1.0))
    ax.text(x0 + 0.55, 0.16, label, fontproperties=FP, fontsize=9.2, color="#334155", va="center")
ax.text(22.2, 0.16, "橙色虚线 = 异常分支", fontproperties=FP, fontsize=9.2, color="#D97706", ha="right", va="center")

plt.tight_layout(pad=0.2)
plt.savefig(OUT, dpi=130, facecolor="white")
plt.close()
print("OK:", OUT)
