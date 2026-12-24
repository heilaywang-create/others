from rd import load
from collections import defaultdict
import html,datetime
import sys
SRC=sys.argv[1];OUT=sys.argv[2];FX=float(sys.argv[3])  # 人民币兑1美元
R=load(SRC);rev={v:k for k,v in R[1].items()}
YL='27年' if '27年销量' in rev else '26年'  # 新表列名仍写“26年”，内容为2027目标
for n in ('销量','销售额RMB','P1 RMB'):
    if '27年'+n not in rev: rev['27年'+n]=rev['26年'+n]
M={'B':'国家','C':'铁三角','D':'产品品线','E':'产品','F':'27年销量','G':'27年销售额RMB','H':'27年P1 RMB','A':'站内|外'}
rows=[{k:R[r].get(rev[n]) for k,n in M.items()} for r in sorted(R) if r>1]
N_ALL=len(rows)
rows=[x for x in rows if x.get('B') and x.get('E')]  # 去掉空白行
N_BLANK=N_ALL-len(rows)
rows=[x for x in rows if any(float(x.get(k) or 0)!=0 for k in 'FGH')]  # 去掉目标全为0的行
N_ZERO=N_ALL-N_BLANK-len(rows)
for x in rows:
    for k in 'GH': x[k]=float(x.get(k) or 0)/FX
f=lambda x,c:float(x.get(c) or 0)
TQ=sum(f(x,'F') for x in rows);TS=sum(f(x,'G') for x in rows);TP=sum(f(x,'H') for x in rows)
def agg(keyf):
    d=defaultdict(lambda:[0.0,0.0,0.0])
    for x in rows:
        k=keyf(x);d[k][0]+=f(x,'F');d[k][1]+=f(x,'G');d[k][2]+=f(x,'H')
    return sorted(d.items(),key=lambda kv:-kv[1][1])
e=html.escape
def rate(p,s):return f'{p/s*100:.2f}%' if s else '-'
def cls(v):return ' neg' if v<0 else ''
def table(title,desc,data,heads,keyfmt,id_,search=False):
    h=f'<section><h2>{title}</h2><p class="d">{desc}</p>'
    if search:h+=f'<input class="q" placeholder="搜索型号或国家…" oninput="flt(this,\'{id_}\')">'
    h+=f'<table id="{id_}"><thead><tr><th>#</th>'+''.join(f'<th>{x}</th>' for x in heads)+'<th class=n>销量(件)</th><th class=n>销量占比</th><th class=n>销售额(USD)</th><th class=n>销售额占比</th><th class=n>P1(USD)</th><th class=n>P1占比</th><th class=n>P1率</th><th class=bar>销售额占比图</th></tr></thead><tbody>'
    mx=max((v[1] for _,v in data),default=1) or 1
    for i,(k,v) in enumerate(data,1):
        cells=''.join(f'<td>{e(str(c))}</td>' for c in keyfmt(k))
        h+=(f'<tr><td class=i>{i}</td>{cells}<td class=n>{v[0]:,.0f}</td><td class=n>{v[0]/TQ*100:.2f}%</td><td class=n>{v[1]:,.0f}</td><td class=n>{v[1]/TS*100:.2f}%</td>'
            f'<td class="n{cls(v[2])}">{v[2]:,.0f}</td><td class="n{cls(v[2])}"><b>{v[2]/TP*100:.2f}%</b></td><td class="n{cls(v[2])}"><b>{rate(v[2],v[1])}</b></td><td class=bar><div style="width:{max(v[1],0)/mx*100:.1f}%"></div></td></tr>')
    s=[sum(v[j] for _,v in data) for j in range(3)]
    h+=f'<tr class=t><td></td><td colspan={len(heads)}>合计</td><td class=n>{s[0]:,.0f}</td><td class=n>100.00%</td><td class=n>{s[1]:,.0f}</td><td class=n>100.00%</td><td class=n>{s[2]:,.0f}</td><td class=n>100.00%</td><td class=n>{rate(s[2],s[1])}</td><td></td></tr></tbody></table></section>'
    return h
byC=agg(lambda x:x['B']);byF=agg(lambda x:x['D']);byG=agg(lambda x:x['E']);byGC=agg(lambda x:(x['E'],x['B']));byD=agg(lambda x:x['C'].replace(' ',''))
secs=[
 table('01 国家维度','按国家汇总销量、销售额、P1 及 P1率',byC,['国家'],lambda k:[k],'t1'),
 table('02 品线维度','按产品品线汇总',byF,['品线'],lambda k:[k],'t2'),
 table('03 型号维度','按“产品”列（型号）汇总',byG,['型号'],lambda k:[k],'t3'),
 table('04 型号 × 国家维度',f'共 {len(byGC)} 个型号×国家组合，占比均为占全表合计的比例',byGC,['型号','国家'],lambda k:k,'t4',True),
 table('05 铁三角维度','按铁三角汇总（“Dreamer 铁三角”与“Dreamer铁三角”空格差异已合并）',byD,['铁三角'],lambda k:[k],'t5'),
]
negr=[x for x in rows if f(x,'H')<0];NEGN=len(negr);NEGO=sum(1 for x in negr if x['A']=='站外');NEGI=NEGN-NEGO;NEGS=sum(f(x,'H') for x in negr)
NEGTXT=(f'表中有 {NEGN} 行 P1 为负（站外 {NEGO} 行、站内 {NEGI} 行，合计 ${NEGS:,.0f}），负值的 P1、P1占比、P1率用红色显示；P1占比为负表示该项拉低了整体 P1，各项占比之和仍为 100%。' if NEGN else '参与统计的行中没有 P1 为负的行（以前版本中 P1 为负的站外行，在这一版目标均为 0，已不在统计内），各项 P1占比均为正数。')
page=f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><title>{SRC} 销量、销售额与P1报告(USD)</title><style>
body{{margin:0;font-family:"PingFang SC","Microsoft YaHei",sans-serif;background:#f4f6f5;color:#1f2937}}
header{{background:#0d7849;color:#fff;padding:22px 32px}}header h1{{margin:0 0 6px;font-size:22px}}header div{{font-size:13px;opacity:.9}}
.banner{{background:linear-gradient(135deg,#0d7849,#16a34a);color:#fff;display:flex;gap:16px;padding:18px 32px;flex-wrap:wrap}}
.banner div{{flex:1;min-width:160px;background:rgba(255,255,255,.15);border-radius:8px;padding:12px 16px}}.banner b{{display:block;font-size:22px}}.banner span{{font-size:12px;opacity:.9}}
main{{padding:20px 32px}}section{{background:#fff;border-radius:8px;padding:16px 20px;margin-bottom:22px;box-shadow:0 1px 3px #0001;overflow-x:auto}}
h2{{margin:0 0 4px;color:#0d7849;font-size:18px}}.d{{margin:0 0 10px;color:#6b7280;font-size:13px}}
table{{border-collapse:collapse;width:100%;font-size:13px}}th,td{{padding:6px 8px;border-bottom:1px solid #e5e7eb;text-align:left;white-space:nowrap}}th{{background:#ecfdf5;color:#065f46}}
.n{{text-align:right;font-variant-numeric:tabular-nums}}.neg{{color:#dc2626}}.i{{color:#9ca3af;width:32px}}.bar{{width:16%}}.bar div{{height:12px;background:#16a34a;border-radius:3px}}
tr.t td{{font-weight:700;background:#f9fafb}}.q{{margin:0 0 8px;padding:6px 10px;width:260px;border:1px solid #d1d5db;border-radius:6px}}
.note{{font-size:12px;color:#6b7280;line-height:1.8}}.pr{{position:fixed;right:16px;top:14px;background:#fff;color:#0d7849;border:0;border-radius:6px;padding:8px 14px;cursor:pointer;font-weight:700}}
@media print{{.pr,.q{{display:none}}body{{background:#fff}}section{{box-shadow:none}}}}
</style></head><body><button class="pr" onclick="window.print()">打印/导出PDF</button>
<header><h1>2027年目标-AM1（第二版）：销量、销售额与P1报告（美元）</h1><div>数据来源：{SRC}｜生成时间：{datetime.date.today()}｜数据行 {len(rows)}｜国家 {len(byC)}｜品线 {len(byF)}｜型号 {len(byG)}｜铁三角 {len(byD)}</div></header>
<div class="banner"><div><b>{TQ:,.0f} 件</b><span>总销量</span></div><div><b>${TS:,.0f}</b><span>总销售额(USD)</span></div><div><b>${TP:,.0f}</b><span>总P1(USD)</span></div><div><b>{TP/TS*100:.2f}%</b><span>整体P1率 = P1 ÷ 销售额</span></div></div>
<main>{"".join(secs)}

<section><h2>口径说明</h2><div class="note">
1. 销量、销售额、P1 分别取“{YL}销量”“{YL}销售额RMB”“{YL}P1 RMB”三列（该表列名写作“{YL}”，内容为 2027 年目标；三列均等于表内 1–12 月计划之和），原表金额为人民币，本报告所有金额已按 <b>1 美元 = {FX} 元人民币</b>（原表中美国站点汇率）统一换算为美元，销量不受影响，各占比与P1率不受汇率影响。<br>
2. <b>P1占比</b> = 该项P1 ÷ 全表P1合计；<b>P1率</b> = 该项“27年P1 RMB” ÷ “27年销售额RMB”，销售额为 0 时显示“-”。销量占比、销售额占比同理按各自合计计算。<br>
3. {NEGTXT}<br>
4. 原表共 {N_ALL} 行，其中 {N_BLANK} 行为空白行、{N_ZERO} 行目标全为 0（含巴西各行），均未纳入统计，参与统计 {len(rows)} 行。站内、站外都计入，同一型号×国家合并统计；“型号”取“产品”列，未合并相近名称（如“800W喷枪”与“SHARK800喷枪”）。</div></section>
<section><h2>06 人员安排</h2><p class="d">各品线及公共岗位的人员配置</p><table><thead><tr><th>品线 / 类别</th><th>人员配置</th><th>备注</th></tr></thead><tbody>
<tr><td><b>喷枪</b></td><td>3 位广告优化师（2 位 US + 1 位 UK\\EU）<br>2 位成熟运营<br>1 位助理</td><td></td></tr>
<tr><td><b>Pinto</b></td><td>1 位成熟运营</td><td></td></tr>
<tr><td><b>Hornet</b></td><td>2 位广告优化师<br>1 位成熟运营<br>1 位助理</td><td>助理与 Pinto 通用</td></tr>
<tr><td><b>胶枪</b></td><td>1 位广告优化师<br>1 位成熟运营（会做广告的）<br>1 位中级运营<br>1 位助理</td><td></td></tr>
<tr><td><b>测温枪</b></td><td>1 位广告优化师<br>1 位成熟运营 / 中级运营（会做广告的）</td><td></td></tr>
<tr><td><b>其他</b></td><td>1 位折扣专员<br>2 位客服</td><td></td></tr>
</tbody></table></section></main>
<script>function flt(i,id){{var q=i.value.toLowerCase();document.querySelectorAll('#'+id+' tbody tr:not(.t)').forEach(function(r){{r.style.display=r.textContent.toLowerCase().indexOf(q)<0?'none':''}})}}</script></body></html>'''
out=OUT
open(out,'w',encoding='utf-8').write(page)
for n,d in [('国家',byC),('品线',byF),('铁三角',byD)]:
    print(n,[(k,round(v[1]/TS*100,2),round(v[2]/TP*100,2),rate(v[2],v[1])) for k,v in d])
print(len(byG),len(byGC),TQ,TS,TP,TP/TS)
