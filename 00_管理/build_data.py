# -*- coding: utf-8 -*-
"""生成 04_模拟工单数据.csv + SQL基础分析（个人项目/模拟数据/沙盒验证）"""
import csv, json, random, sqlite3
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(r"D:\国内电商个人项目\04_售后工单CRM流程_数据看板")
DATA = ROOT / "04_模拟数据" / "04_模拟工单数据.csv"
STATS = ROOT / "00_管理" / "analysis_stats.json"
SEED = 20261224
N = 600
STAT_TIME = datetime(2026, 12, 24, 18, 0)
START = datetime(2026, 9, 25, 8, 0)
END = datetime(2026, 12, 20, 20, 0)

rng = random.Random(SEED)
COLS = ["工单ID", "用户ID", "订单号", "问题类型", "优先级", "状态", "分配人",
        "创建时间", "首次响应时间", "处理时长", "SLA截止", "超时标记", "满意度"]

TYPES = ["物流异常", "退换货", "退款未到账", "商品破损", "错发漏发", "发票问题",
         "价格争议", "售后政策咨询", "账号与订单异常", "质量投诉", "安装使用指导", "赠品缺失", "其他"]
TYPE_W = [0.20, 0.14, 0.12, 0.09, 0.08, 0.07, 0.06, 0.08, 0.06, 0.04, 0.03, 0.02, 0.01]
TYPE_FACTOR = {"物流异常": 1.35, "退款未到账": 1.55, "商品破损": 1.30, "错发漏发": 1.25,
               "质量投诉": 1.40, "发票问题": 1.15, "价格争议": 1.10, "退换货": 1.05,
               "账号与订单异常": 1.00, "售后政策咨询": 0.60, "安装使用指导": 0.65,
               "赠品缺失": 0.75, "其他": 0.70}
SLA = {"P0": (10, 120), "P1": (30, 480), "P2": (120, 1440), "P3": (240, 2880)}
AGENTS = {
    "HD": ["CS-HD-01", "CS-HD-02", "CS-HD-03", "CS-HD-04", "CS-HD-05", "CS-HD-06"],
    "HN": ["CS-HN-01", "CS-HN-02", "CS-HN-03", "CS-HN-04"],
    "HB": ["CS-HB-01", "CS-HB-02", "CS-HB-03", "CS-HB-04"],
    "XN": ["CS-XN-01", "CS-XN-02", "CS-XN-03"],
}
REGION_W = [0.40, 0.27, 0.21, 0.12]
OVERLOAD = {"CS-HD-02": 1.35, "CS-HD-03": 1.28, "CS-HN-01": 1.22, "CS-HB-02": 1.15}
STATUS = ["已关闭", "处理中", "待回访", "超时升级", "待分配", "新建"]
STATUS_W = [0.77, 0.11, 0.05, 0.04, 0.02, 0.01]

def pick_priority(t):
    if t in ("退款未到账", "账号与订单异常", "质量投诉"):
        return rng.choices(["P0", "P1", "P2", "P3"], [0.08, 0.48, 0.37, 0.07])[0]
    if t in ("物流异常", "商品破损", "错发漏发", "退换货"):
        return rng.choices(["P0", "P1", "P2", "P3"], [0.02, 0.42, 0.48, 0.08])[0]
    if t in ("售后政策咨询", "安装使用指导", "其他"):
        return rng.choices(["P0", "P1", "P2", "P3"], [0.00, 0.05, 0.35, 0.60])[0]
    return rng.choices(["P0", "P1", "P2", "P3"], [0.01, 0.20, 0.55, 0.24])[0]

def rand_created(closed):
    # 大促(11.01~11.15)加权；未关闭单集中在近11天，保证积压合理
    if not closed:
        lo = STAT_TIME - timedelta(days=6)
        return lo + timedelta(minutes=rng.randint(0, int((END - lo).total_seconds() // 60)))
    for _ in range(20):
        d = START + timedelta(minutes=rng.randint(0, int((END - START).total_seconds() // 60)))
        promo = datetime(2026, 11, 1) <= d <= datetime(2026, 11, 15)
        if promo or rng.random() < 0.72:
            return d
    return START + timedelta(days=30)

rows = []
for i in range(N):
    status = rng.choices(STATUS, STATUS_W)[0]
    closed = status in ("已关闭", "待回访")
    created = rand_created(closed)
    t = rng.choices(TYPES, TYPE_W)[0]
    p = pick_priority(t)
    region = rng.choices(["HD", "HN", "HB", "XN"], REGION_W)[0]
    if status == "超时升级":
        agent = rng.choice(["TL-01", "TL-02"])
    else:
        agent = rng.choice(AGENTS[region])
    rows.append({
        "工单ID": f"TK-{created:%Y%m%d}-{i+1:04d}",
        "用户ID": f"U-{rng.randint(100001, 999999)}",
        "订单号": f"O-{rng.randint(100001, 999999)}",
        "问题类型": t, "优先级": p, "状态": status, "分配人": agent,
        "创建时间": created, "首次响应时间": None, "处理时长": None,
        "SLA截止": created + timedelta(minutes=SLA[p][1]),
        "超时标记": "否", "满意度": None,
    })

# 注入45条7日内同用户+同订单+同问题类型的非一次解决关联单
closed_by_type = {}
for r in rows:
    if r["状态"] == "已关闭":
        closed_by_type.setdefault(r["问题类型"], []).append(r)
for lst in closed_by_type.values():
    lst.sort(key=lambda x: x["创建时间"])

injected = 0
candidates = [r for r in rows if r["状态"] not in ("新建", "待分配")
              and r["创建时间"] >= datetime(2026, 10, 5)]
rng.shuffle(candidates)
for r in candidates:
    if injected >= 45:
        break
    donors = [d for d in closed_by_type.get(r["问题类型"], [])
              if timedelta(hours=12) <= (r["创建时间"] - d["创建时间"]) <= timedelta(days=7)]
    if not donors:
        continue
    d = rng.choice(donors)
    r["用户ID"], r["订单号"], r["问题类型"] = d["用户ID"], d["订单号"], d["问题类型"]
    injected += 1

# 首次响应、处理时长、超时标记、满意度
for r in rows:
    p = r["优先级"]
    frt_target, proc_target = SLA[p]
    af = OVERLOAD.get(r["分配人"], 0.85 if r["分配人"].startswith("TL") else 1.0)
    tf = TYPE_FACTOR[r["问题类型"]]
    frt = None
    if r["状态"] not in ("新建", "待分配"):
        frt = round(min(frt_target * af * rng.uniform(0.12, 1.15), 720), 1)
        frt = max(2.0, frt)
        r["首次响应时间"] = (r["创建时间"] + timedelta(minutes=frt)).replace(second=0, microsecond=0)
        frt = round((r["首次响应时间"] - r["创建时间"]).total_seconds() / 60, 1)
    if r["状态"] in ("已关闭", "待回访"):
        avail = max(frt + 5, (STAT_TIME - r["创建时间"]).total_seconds() / 60 - 5)
        af_h = 1.0 + (af - 1.0) * 0.5
        h = round(min(proc_target * 0.55 * tf * af_h * rng.uniform(0.30, 1.20), proc_target * 3.2, avail), 1)
        r["处理时长"] = max(frt + 2.0 if frt else 5.0, h)
    # C1~C4 超时判定
    c1 = frt is not None and frt > frt_target
    c2 = r["状态"] == "已关闭" and r["处理时长"] is not None and r["处理时长"] > proc_target
    c3 = r["状态"] not in ("已关闭",) and STAT_TIME > r["SLA截止"]
    c4 = r["状态"] == "超时升级"
    r["超时标记"] = "是" if (c1 or c2 or c3 or c4) else "否"
    if r["状态"] == "已关闭" and rng.random() < 0.68:
        s = 5 if rng.random() < 0.55 else 4
        if r["超时标记"] == "是":
            s -= rng.choice([1, 1, 2])
        if r["处理时长"] and r["处理时长"] > proc_target * 1.5:
            s -= 1
        r["满意度"] = max(1, min(5, s))

rows.sort(key=lambda x: (x["创建时间"], x["工单ID"]))
for idx, r in enumerate(rows, 1):
    r["工单ID"] = f"TK-{r['创建时间']:%Y%m%d}-{idx:04d}"

def fmt(v):
    if v is None:
        return ""
    if isinstance(v, datetime):
        return v.strftime("%Y-%m-%d %H:%M")
    return str(v)

with DATA.open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    for r in rows:
        w.writerow({k: fmt(r[k]) for k in COLS})
print("WROTE", DATA, "rows=", len(rows), "injected_non_fcr=", injected)

# ---- SQL 基础分析 ----
con = sqlite3.connect(":memory:")
with DATA.open("r", encoding="utf-8", newline="") as f:
    rd = csv.DictReader(f)
    cur = con.cursor()
    cur.execute("CREATE TABLE tickets (" + ",".join(
        f'"{c}" TEXT' for c in rd.fieldnames) + ")")
    cur.executemany("INSERT INTO tickets VALUES (" + ",".join("?" * len(rd.fieldnames)) + ")",
                    [tuple(r[c] for c in rd.fieldnames) for r in rd])

def q(sql):
    return [dict(zip([d[0] for d in cur.description], row)) for row in cur.execute(sql).fetchall()]

stats = {"n": len(rows), "stat_time": STAT_TIME.strftime("%Y-%m-%d %H:%M"),
         "injected_non_fcr": injected}
stats["status_dist"] = q('SELECT 状态, COUNT(*) n FROM tickets GROUP BY 状态 ORDER BY n DESC')
stats["type_dist"] = q('SELECT 问题类型, COUNT(*) n, SUM(CASE WHEN 超时标记="是" THEN 1 ELSE 0 END) overtime FROM tickets GROUP BY 问题类型 ORDER BY n DESC')
stats["priority_dist"] = q('SELECT 优先级, COUNT(*) n, SUM(CASE WHEN 超时标记="是" THEN 1 ELSE 0 END) overtime FROM tickets GROUP BY 优先级 ORDER BY 优先级')
stats["region_dist"] = q('''SELECT CASE WHEN 分配人 LIKE "TL%" THEN "TL升级池" ELSE SUBSTR(分配人,4,2) END region,
 COUNT(*) n, SUM(CASE WHEN 超时标记="是" THEN 1 ELSE 0 END) overtime,
 SUM(CASE WHEN 状态 NOT IN ("已关闭","待回访") THEN 1 ELSE 0 END) backlog
 FROM tickets GROUP BY region ORDER BY n DESC''')
stats["agent_dist"] = q('SELECT 分配人, COUNT(*) n, SUM(CASE WHEN 超时标记="是" THEN 1 ELSE 0 END) overtime, SUM(CASE WHEN 状态 NOT IN ("已关闭","待回访") THEN 1 ELSE 0 END) backlog FROM tickets GROUP BY 分配人 ORDER BY overtime DESC, n DESC')
stats["overall"] = q('''SELECT COUNT(*) total,
  SUM(CASE WHEN 状态="已关闭" THEN 1 ELSE 0 END) closed,
  SUM(CASE WHEN 超时标记="是" THEN 1 ELSE 0 END) overtime,
  ROUND(AVG(CASE WHEN 首次响应时间<>"" THEN (julianday(首次响应时间)-julianday(创建时间))*1440 END),2) avg_frt,
  ROUND(AVG(CASE WHEN 处理时长<>"" THEN CAST(处理时长 AS REAL) END),2) avg_handling,
  ROUND(AVG(CASE WHEN 满意度<>"" THEN CAST(满意度 AS REAL) END),2) avg_csat,
  SUM(CASE WHEN 满意度<>"" THEN 1 ELSE 0 END) csat_n,
  SUM(CASE WHEN 状态 NOT IN ("已关闭","待回访") THEN 1 ELSE 0 END) backlog
  FROM tickets''')[0]
stats["overtime_causes"] = q('''SELECT
 SUM(CASE WHEN 首次响应时间<>"" AND (julianday(首次响应时间)-julianday(创建时间))*1440 >
     CASE 优先级 WHEN "P0" THEN 10 WHEN "P1" THEN 30 WHEN "P2" THEN 120 ELSE 240 END THEN 1 ELSE 0 END) C1_响应超时,
 SUM(CASE WHEN 状态="已关闭" AND 处理时长<>"" AND CAST(处理时长 AS REAL) >
     CASE 优先级 WHEN "P0" THEN 120 WHEN "P1" THEN 480 WHEN "P2" THEN 1440 ELSE 2880 END THEN 1 ELSE 0 END) C2_处理超时,
 SUM(CASE WHEN 状态<>"已关闭" AND julianday("2026-12-24 18:00") > julianday(SLA截止) THEN 1 ELSE 0 END) C3_在途超截止,
 SUM(CASE WHEN 状态="超时升级" THEN 1 ELSE 0 END) C4_升级态 FROM tickets''')[0]
stats["monthly"] = q('SELECT SUBSTR(创建时间,1,7) ym, COUNT(*) n, SUM(CASE WHEN 超时标记="是" THEN 1 ELSE 0 END) overtime FROM tickets GROUP BY ym ORDER BY ym')
stats["overtime_by_priority"] = q('SELECT 优先级, COUNT(*) n, SUM(CASE WHEN 超时标记="是" THEN 1 ELSE 0 END) overtime FROM tickets GROUP BY 优先级')
stats["top_slow_types"] = q('SELECT 问题类型, COUNT(*) n, ROUND(AVG(CASE WHEN 处理时长<>"" THEN CAST(处理时长 AS REAL) END),1) avg_h FROM tickets WHERE 处理时长<>"" GROUP BY 问题类型 ORDER BY avg_h DESC')
stats["csat_by_overtime"] = q('SELECT 超时标记, COUNT(*) n, ROUND(AVG(CAST(满意度 AS REAL)),2) avg_csat FROM tickets WHERE 满意度<>"" GROUP BY 超时标记')

# 一次解决率派生：已关闭主单在7日内无同用户+订单+问题类型新单
fcr = q('''SELECT COUNT(*) closed_n,
 SUM(CASE WHEN EXISTS (SELECT 1 FROM tickets b WHERE b.用户ID=a.用户ID AND b.订单号=a.订单号
      AND b.问题类型=a.问题类型 AND b.创建时间>a.创建时间
      AND (julianday(b.创建时间)-julianday(a.创建时间))<=7) THEN 0 ELSE 1 END) fcr_n
 FROM tickets a WHERE a.状态="已关闭"''')[0]
stats["fcr"] = fcr
STATS.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
print("STATS:", json.dumps({"overall": stats["overall"], "fcr": fcr,
      "status": stats["status_dist"], "overtime_by_priority": stats["overtime_by_priority"]}, ensure_ascii=False))
