# -*- coding: utf-8 -*-
"""04_数据质量检查自动化校验（个人项目/模拟数据/沙盒验证）"""
import csv
from datetime import datetime
from pathlib import Path

ROOT = Path(r"D:\国内电商个人项目\04_售后工单CRM流程_数据看板")
DATA = ROOT / "04_模拟数据" / "04_模拟工单数据.csv"
SCHEMA = ROOT / "02_流程与规则" / "02_工单字段表.csv"
SLA = {"P0": (10, 120), "P1": (30, 480), "P2": (120, 1440), "P3": (240, 2880)}
STAT = datetime(2026, 12, 24, 18, 0)
FMT = "%Y-%m-%d %H:%M"

with DATA.open(encoding="utf-8", newline="") as f:
    rd = csv.DictReader(f); cols = rd.fieldnames; rows = list(rd)
with SCHEMA.open(encoding="utf-8", newline="") as f:
    schema_cols = [r["字段名"] for r in csv.DictReader(f)]

res = {}
res["记录数"] = len(rows)
res["字段表列名一致"] = (cols == schema_cols)
res["工单ID唯一"] = len(set(r["工单ID"] for r in rows)) == len(rows)
res["必填字段缺失数"] = sum(1 for r in rows for c in cols
                      if c not in ("首次响应时间", "处理时长", "满意度") and r[c] == "")
fail = {
    "创建时间格式": 0, "首次响应早于创建": 0, "处理时长小于首次响应": 0,
    "SLA截止不等于创建+目标": 0, "超时标记不一致": 0, "满意度超范围": 0,
    "枚举非法": 0, "状态与空值逻辑冲突": 0, "未来时间": 0,
}
enums = {
    "优先级": {"P0", "P1", "P2", "P3"},
    "状态": {"新建", "待分配", "处理中", "待回访", "已关闭", "超时升级"},
    "超时标记": {"是", "否"},
}
for r in rows:
    ct = datetime.strptime(r["创建时间"], FMT)
    if r["创建时间"] != ct.strftime(FMT): fail["创建时间格式"] += 1
    if ct > STAT or r["SLA截止"] > "2026-12-24 18:00": fail["未来时间"] += 1
    for k, vals in enums.items():
        if r[k] not in vals: fail["枚举非法"] += 1
    ft, pt = SLA[r["优先级"]]
    sla = datetime.strptime(r["SLA截止"], FMT)
    if sla != ct + __import__("datetime").timedelta(minutes=pt): fail["SLA截止不等于创建+目标"] += 1
    frt = None
    if r["首次响应时间"]:
        frt_dt = datetime.strptime(r["首次响应时间"], FMT)
        frt = (frt_dt - ct).total_seconds() / 60
        if frt < 0: fail["首次响应早于创建"] += 1
    if r["状态"] in ("新建", "待分配") and r["首次响应时间"]: fail["状态与空值逻辑冲突"] += 1
    if r["状态"] not in ("已关闭", "待回访") and r["处理时长"]: fail["状态与空值逻辑冲突"] += 1
    if r["处理时长"] and frt is not None and float(r["处理时长"]) < frt: fail["处理时长小于首次响应"] += 1
    if r["满意度"] and (not r["满意度"].isdigit() or not 1 <= int(r["满意度"]) <= 5):
        fail["满意度超范围"] += 1
    c1 = frt is not None and frt > ft
    c2 = r["状态"] == "已关闭" and r["处理时长"] and float(r["处理时长"]) > pt
    c3 = r["状态"] != "已关闭" and STAT > sla
    c4 = r["状态"] == "超时升级"
    expect = "是" if (c1 or c2 or c3 or c4) else "否"
    if r["超时标记"] != expect: fail["超时标记不一致"] += 1

res["异常项"] = fail
for k, v in res.items():
    print(k, "=", v)
