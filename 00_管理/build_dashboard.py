# -*- coding: utf-8 -*-
"""生成离线可运行看板 05_售后工单CRM看板.html（个人项目/模拟数据/沙盒验证）"""
import csv, json
from pathlib import Path

ROOT = Path(r"D:\国内电商个人项目\04_售后工单CRM流程_数据看板")
SRC = ROOT / "04_模拟数据" / "04_模拟工单数据.csv"
OUT = ROOT / "05_看板原型" / "05_售后工单CRM看板.html"

with SRC.open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
data = json.dumps(rows, ensure_ascii=False, separators=(",", ":"))

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>电商售后工单 CRM 数据看板｜个人项目/模拟数据/沙盒验证</title>
<style>
:root{--bg:#f4f7fb;--card:#fff;--ink:#16324f;--sub:#64748b;--line:#e2e8f0;--blue:#2e6fb7;
--green:#2c8a5b;--orange:#d97706;--red:#c0504d;--purple:#6c4ab6;--shadow:0 2px 10px rgba(22,50,79,.06)}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);
font-family:"Microsoft YaHei","PingFang SC",sans-serif;font-size:13px}
header{background:linear-gradient(110deg,#16324f,#24527f);color:#fff;padding:16px 24px;display:flex;
justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px}
header h1{margin:0;font-size:20px;letter-spacing:.3px}
.badge{background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.35);padding:4px 10px;
border-radius:20px;font-size:11px;color:#eaf2fb}
.meta{font-size:11px;color:#cbd9e8}
.wrap{max-width:1500px;margin:0 auto;padding:16px 20px 32px}
.filters{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px;
display:flex;gap:12px;flex-wrap:wrap;align-items:center;box-shadow:var(--shadow)}
.filters label{font-size:11px;color:var(--sub);display:flex;flex-direction:column;gap:3px}
select{padding:5px 8px;border:1px solid #cbd5e1;border-radius:6px;background:#fff;color:var(--ink);font-size:12px;min-width:110px}
button{background:var(--blue);color:#fff;border:0;border-radius:6px;padding:7px 14px;cursor:pointer;font-size:12px}
button:hover{background:#245a96}
.kpis{display:grid;grid-template-columns:repeat(7,1fr);gap:10px;margin:14px 0}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px;box-shadow:var(--shadow)}
.kpi .t{color:var(--sub);font-size:11px}.kpi .v{font-size:23px;font-weight:700;margin:4px 0 2px}
.kpi .f{font-size:10px;color:#94a3b8;line-height:1.35}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}
.panel{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;box-shadow:var(--shadow)}
.panel h2{margin:0 0 4px;font-size:14px}.panel .desc{font-size:10px;color:var(--sub);margin-bottom:10px}
.row{display:flex;gap:18px;align-items:center;flex-wrap:wrap}
svg{display:block;max-width:100%}
table{width:100%;border-collapse:collapse;font-size:11.5px}
th,td{padding:6px 8px;border-bottom:1px solid var(--line);text-align:left}
th{background:#f1f5f9;color:#475569;font-weight:600}
.foot{margin-top:14px;font-size:10.5px;color:var(--sub);line-height:1.7;background:#fff;
border:1px solid var(--line);border-radius:10px;padding:10px 14px}
.tag{display:inline-block;padding:1px 6px;border-radius:4px;font-size:10px}
.hot{background:#fef2e6;color:#b45309}.ok{background:#e7f6ee;color:#2c8a5b}
@media(max-width:1150px){.kpis{grid-template-columns:repeat(4,1fr)}.grid{grid-template-columns:1fr}}
</style>
</head>
<body>
<header>
 <div>
  <h1>电商售后工单 / CRM 数据看板</h1>
  <div class="meta">端到端流程可视化 · 7大模块 · 支持维度筛选 · 统计时点 2026-12-24 18:00</div>
 </div>
 <div style="text-align:right">
  <span class="badge">个人项目 / 模拟数据 / 沙盒验证</span>
  <div class="meta" style="margin-top:6px" id="countInfo"></div>
 </div>
</header>
<div class="wrap">
 <div class="filters">
  <label>月份<select id="fMonth"></select></label>
  <label>地区<select id="fRegion"></select></label>
  <label>优先级<select id="fPrio"></select></label>
  <label>问题类型<select id="fType"></select></label>
  <label>状态<select id="fStatus"></select></label>
  <label>分配人<select id="fAgent"></select></label>
  <button onclick="resetFilters()">重置筛选</button>
  <span style="font-size:11px;color:#64748b;margin-left:auto">口径：主单ID去重 · 超时=C1响应/C2处理/C3在途/C4升级任一</span>
 </div>
 <div class="kpis" id="kpis"></div>
 <div class="grid">
  <div class="panel"><h2>① 状态分布</h2><div class="desc">口径：状态分组 COUNT(工单ID)；已关闭=办结，其余为在途</div><div id="cStatus"></div></div>
  <div class="panel"><h2>② 问题类型 Top7 与超时数</h2><div class="desc">口径：按问题类型聚合工单量与超时标记='是'数量</div><div id="cType"></div></div>
  <div class="panel"><h2>③ 积压分布（按处理人 Top8）</h2><div class="desc">口径：状态∈新建/待分配/处理中/超时升级，按分配人统计存量</div><div id="cBacklog"></div></div>
  <div class="panel"><h2>④ 超时率：按优先级与地区</h2><div class="desc">公式：COUNT(超时标记='是')/COUNT(全部)×100%</div><div id="cOvertime"></div></div>
  <div class="panel"><h2>⑤ 首次响应时长与SLA目标（按优先级）</h2><div class="desc">公式：AVG((首次响应时间-创建时间)分钟)，仅非空响应</div><div id="cFrt"></div></div>
  <div class="panel"><h2>⑥ 满意度分布与超时关联</h2><div class="desc">公式：AVG(满意度) 1~5分，仅已评价工单；对比超时/未超时</div><div id="cCsat"></div></div>
  <div class="panel" style="grid-column:1/-1"><h2>⑦ 超时坐席热点表（Top10）</h2>
   <div class="desc">用于按坐席下钻定位瓶颈；超时率=超时数/该坐席工单量×100%，标记为模拟沙盒热点</div>
   <div id="cAgents"></div></div>
 </div>
 <div class="foot">
  <b>数据来源：</b>04_模拟工单数据.csv（600条程序生成模拟工单，seed=20261224）｜
  <b>指标口径：</b>03_指标口径表.csv M01~M08｜<b>规则：</b>02_SLA与超时升级规则.txt C1~C4｜
  <b>权限：</b>看板默认聚合展示；明细导出按 02_角色权限RBAC表.csv 受控（主管审批+二次确认+审计留痕）。<br>
  <b>声明：</b>全部数值为个人项目模拟数据沙盒验证结果，不代表任何真实公司业绩；真实业务结果以【】占位。
 </div>
</div>
<script>
const RAW = __DATA__;
const SLA_FRT = {P0:10,P1:30,P2:120,P3:240};
const COLORS = ["#2e6fb7","#2c8a5b","#d97706","#6c4ab6","#c0504d","#0ea5e9","#94a3b8","#f59e0b","#14b8a6","#8b5cf6"];
const $ = id => document.getElementById(id);
function options(id, key){
 const vals = [...new Set(RAW.map(r=>key==="月份"?r.创建时间.slice(0,7):key==="地区"?(r.分配人.startsWith("TL")?"TL升级池":r.分配人.slice(3,5)):r[key]))].sort();
 $(id).innerHTML = '<option value="">全部</option>' + vals.map(v=>`<option value="${v}">${v}</option>`).join("");
}
function region(r){return r.分配人.startsWith("TL")?"TL升级池":r.分配人.slice(3,5);}
function filtered(){
 return RAW.filter(r=>{
  const m=$("fMonth").value, g=$("fRegion").value, p=$("fPrio").value,
        t=$("fType").value, s=$("fStatus").value, a=$("fAgent").value;
  return (!m||r.创建时间.startsWith(m))&&(!g||region(r)===g)&&(!p||r.优先级===p)
   &&(!t||r.问题类型===t)&&(!s||r.状态===s)&&(!a||r.分配人===a);
 });
}
function resetFilters(){["fMonth","fRegion","fPrio","fType","fStatus","fAgent"].forEach(i=>$(i).value="");render();}
function esc(s){return String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));}
function donut(items,total){
 const R=62,r=40,cx=80,cy=80;let acc=0,paths="";
 items.forEach((it,i)=>{
  const a0=acc/total*Math.PI*2-Math.PI/2;acc+=it.v;const a1=acc/total*Math.PI*2-Math.PI/2;
  const large=(a1-a0)>Math.PI?1:0;
  const p=(rad,a)=>`${(cx+rad*Math.cos(a)).toFixed(1)},${(cy+rad*Math.sin(a)).toFixed(1)}`;
  paths+=`<path d="M ${p(R,a0)} A ${R} ${R} 0 ${large} 1 ${p(R,a1)} L ${p(r,a1)} A ${r} ${r} 0 ${large} 0 ${p(r,a0)} Z" fill="${COLORS[i%COLORS.length]}"/>`;
 });
 const legend=items.map((it,i)=>`<div style="display:flex;align-items:center;gap:6px;margin:5px 0">
   <span style="width:10px;height:10px;border-radius:2px;background:${COLORS[i%COLORS.length]};display:inline-block"></span>
   <span style="min-width:78px">${esc(it.k)}</span><b>${it.v}</b><span style="color:#94a3b8">(${(it.v/total*100).toFixed(1)}%)</span></div>`).join("");
 return `<div class="row"><svg width="160" height="160" viewBox="0 0 160 160">${paths}
   <text x="80" y="77" text-anchor="middle" font-size="19" font-weight="700" fill="#16324f">${total}</text>
   <text x="80" y="94" text-anchor="middle" font-size="10" fill="#64748b">工单总数</text></svg>
   <div>${legend}</div></div>`;
}
function barH(items, maxV, extra){
 const w=560,rowH=26,pad=96,svgH=Math.max(items.length*rowH+10,60);
 let s=`<svg width="${w}" height="${svgH}" viewBox="0 0 ${w} ${svgH}">`;
 items.forEach((it,i)=>{
  const y=i*rowH+4,bw=(it.v/maxV)*(w-pad-70);
  s+=`<text x="${pad-8}" y="${y+14}" text-anchor="end" font-size="11" fill="#334155">${esc(it.k)}</text>`;
  s+=`<rect x="${pad}" y="${y+2}" width="${Math.max(bw,1)}" height="16" rx="3" fill="${it.c||COLORS[0]}"/>`;
  s+=`<text x="${pad+bw+6}" y="${y+14}" font-size="10.5" fill="#334155">${it.label||it.v}${extra&&it.ev!==undefined?" / 超时"+it.ev:""}</text>`;
 });
 return s+"</svg>";
}
function barGroups(cats, series, maxV){
 const w=560,h=185,padL=42,padB=30,gw=(w-padL-10)/cats.length;
 let s=`<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">
  <line x1="${padL}" y1="15" x2="${padL}" y2="${h-padB}" stroke="#cbd5e1"/>
  <line x1="${padL}" y1="${h-padB}" x2="${w-8}" y2="${h-padB}" stroke="#cbd5e1"/>`;
 for(let t=0;t<=4;t++){const y=h-padB-t*(h-padB-20)/4;s+=`<text x="${padL-6}" y="${y+3}" text-anchor="end" font-size="9" fill="#94a3b8">${Math.round(maxV*t/4)}%</text>`;}
 cats.forEach((c,i)=>{
  const x0=padL+i*gw+5,bw=(gw-12)/series.length;
  series.forEach((se,j)=>{
   const bh=se.v[i]/maxV*(h-padB-20),x=x0+j*bw,y=h-padB-bh;
   s+=`<rect x="${x}" y="${y}" width="${bw-2}" height="${Math.max(bh,0.5)}" rx="2" fill="${se.c}"/>`;
   s+=`<text x="${x+bw/2-1}" y="${y-2}" text-anchor="middle" font-size="9" fill="#475569">${se.v[i].toFixed(1)}</text>`;
  });
  s+=`<text x="${padL+i*gw+gw/2}" y="${h-10}" text-anchor="middle" font-size="10.5" fill="#334155">${esc(c)}</text>`;
 });
 return s+"</svg>";
}
function render(){
 const d=filtered(),n=d.length;
 $("countInfo").textContent=`当前筛选：${n} / ${RAW.length} 条（模拟数据）`;
 if(!n){$("kpis").innerHTML="";return;}
 const closed=d.filter(r=>r.状态==="已关闭");
 const ot=d.filter(r=>r.超时标记==="是");
 const frt=d.filter(r=>r.首次响应时间).map(r=>(new Date(r.首次响应时间.replace(" ","T"))-new Date(r.创建时间.replace(" ","T")))/60000);
 const hand=d.filter(r=>r.处理时长).map(r=>parseFloat(r.处理时长));
 const csat=d.filter(r=>r.满意度).map(r=>parseInt(r.满意度));
 const backlog=d.filter(r=>!["已关闭","待回访"].includes(r.状态));
 const avg=a=>a.length?a.reduce((x,y)=>x+y,0)/a.length:0;
 const kpis=[
  ["工单量",n+" 条","COUNT(DISTINCT 工单ID)"],
  ["办结率",(closed.length/n*100).toFixed(2)+"%","已关闭/全部×100%"],
  ["首次响应时长",avg(frt).toFixed(1)+" 分",`AVG(响应-创建)，n=${frt.length}`],
  ["平均处理时长",avg(hand).toFixed(1)+" 分",`AVG(处理时长)，n=${hand.length}`],
  ["超时率",(ot.length/n*100).toFixed(2)+"%","超时标记='是'/全部×100%"],
  ["积压量",backlog.length+" 条","状态∈新建/待分配/处理中/超时升级"],
  ["满意度",avg(csat).toFixed(2)+" 分",`AVG(满意度)，n=${csat.length}`],
 ];
 $("kpis").innerHTML=kpis.map((k,i)=>`<div class="kpi"><div class="t">${k[0]}</div>
   <div class="v" style="color:${i===4?(ot.length/n>0.35?"#c0504d":"#2c8a5b"):"#16324f"}">${k[1]}</div>
   <div class="f">${k[2]}</div></div>`).join("");
 // 状态分布
 const sc={};d.forEach(r=>sc[r.状态]=(sc[r.状态]||0)+1);
 $("cStatus").innerHTML=donut(Object.entries(sc).sort((a,b)=>b[1]-a[1]).map(x=>({k:x[0],v:x[1]})),n);
 // 问题类型 Top7
 const tc={};d.forEach(r=>{tc[r.问题类型]=tc[r.问题类型]||{v:0,ev:0};tc[r.问题类型].v++;if(r.超时标记==="是")tc[r.问题类型].ev++;});
 const topT=Object.entries(tc).sort((a,b)=>b[1].v-a[1].v).slice(0,7);
 $("cType").innerHTML=barH(topT.map(x=>({k:x[0],v:x[1].v,ev:x[1].ev,c:"#2e6fb7"})),Math.max(...topT.map(x=>x[1].v)),true);
 // 积压按处理人 Top8
 const bc={};backlog.forEach(r=>bc[r.分配人]=(bc[r.分配人]||0)+1);
 const topB=Object.entries(bc).sort((a,b)=>b[1]-a[1]).slice(0,8);
 $("cBacklog").innerHTML=barH(topB.map(x=>({k:x[0],v:x[1],c:x[0].startsWith("TL")?"#d97706":"#6c4ab6"})),Math.max(...topB.map(x=>x[1])));
 // 超时率按优先级+地区
 const pr=["P0","P1","P2","P3"],rg=["HD","HN","HB","XN","TL升级池"];
 const rate=(pred)=>{const s=d.filter(pred);return s.length?s.filter(r=>r.超时标记==="是").length/s.length*100:0;};
 $("cOvertime").innerHTML=`<div class="row">`+
  barGroups(pr,[{v:pr.map(p=>rate(r=>r.优先级===p)),c:"#d97706"}],100)+
  barGroups(rg,[{v:rg.map(g=>rate(r=>region(r)===g)),c:"#2e6fb7"}],100)+`</div>`;
 // 首次响应按优先级
 const frtBy=pr.map(p=>({k:p,v:+avg(d.filter(r=>r.优先级===p&&r.首次响应时间).map(r=>(new Date(r.首次响应时间.replace(" ","T"))-new Date(r.创建时间.replace(" ","T")))/60000)).toFixed(1),c:"#2c8a5b",label:" 分 / 目标"+SLA_FRT[p]+"分"}));
 $("cFrt").innerHTML=barH(frtBy,Math.max(300,...frtBy.map(x=>x.v)));
 // 满意度分布+超时关联
 const satDist=[5,4,3,2,1].map(s=>({k:s+"分",v:d.filter(r=>r.满意度&&parseInt(r.满意度)===s).length,c:s>=4?"#2c8a5b":"#d97706"}));
 const sOt=d.filter(r=>r.满意度&&r.超时标记==="是"),sNo=d.filter(r=>r.满意度&&r.超时标记==="否");
 $("cCsat").innerHTML=`<div class="row">`+barH(satDist,Math.max(1,...satDist.map(x=>x.v)))+
  `<div style="font-size:11.5px;line-height:2">
   <div>未超时满意度：<b>${avg(sNo.map(r=>+r.满意度)).toFixed(2)}</b> 分（n=${sNo.length}）</div>
   <div>超时满意度：<b style="color:#c0504d">${avg(sOt.map(r=>+r.满意度)).toFixed(2)}</b> 分（n=${sOt.length}）</div>
   <div>评价率：<b>${(d.filter(r=>r.满意度).length/(closed.length||1)*100).toFixed(1)}%</b></div>
  </div></div>`;
 // 坐席热点表
 const ac={};d.forEach(r=>{ac[r.分配人]=ac[r.分配人]||{n:0,ot:0,bl:0};ac[r.分配人].n++;
  if(r.超时标记==="是")ac[r.分配人].ot++;if(!["已关闭","待回访"].includes(r.状态))ac[r.分配人].bl++;});
 const topA=Object.entries(ac).sort((a,b)=>b[1].ot-a[1].ot).slice(0,10);
 $("cAgents").innerHTML=`<table><tr><th>分配人</th><th>工单量</th><th>超时数</th><th>超时率</th><th>积压数</th><th>状态</th></tr>`+
  topA.map(x=>`<tr><td>${esc(x[0])}</td><td>${x[1].n}</td><td>${x[1].ot}</td>
   <td><b>${(x[1].ot/x[1].n*100).toFixed(2)}%</b></td><td>${x[1].bl}</td>
   <td><span class="tag ${x[1].ot/x[1].n>0.4?"hot":"ok"}">${x[1].ot/x[1].n>0.4?"模拟热点":"常规"}</span></td></tr>`).join("")+`</table>`;
}
["fMonth","fRegion","fPrio","fType","fStatus","fAgent"].forEach((id,i)=>{
 options(id,["月份","地区","优先级","问题类型","状态","分配人"][i]);
 $(id).addEventListener("change",render);
});
render();
</script>
</body>
</html>"""

OUT.write_text(HTML.replace("__DATA__", data), encoding="utf-8")
print("OK:", OUT, "bytes=", OUT.stat().st_size)
