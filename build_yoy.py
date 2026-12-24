import sys,html,datetime,zipfile
from collections import defaultdict
from rd import load
FX=6.7468
e=html.escape
# ---------- load ----------
SRC27=sys.argv[1];OUTN=sys.argv[2]
A=load(SRC27);rv={v:k for k,v in A[1].items()}
t27=[A[r] for r in sorted(A) if r>1 and A[r].get(rv['产品'])]
g=lambda x,n:float(x.get(rv[n]) or 0)
B=load('2026年销售数据.xlsx');t26=[B[r] for r in sorted(B) if r>1]
fl=lambda x,k:float(x.get(k) or 0)
# 2026型号名 -> 2027型号名
MAP={'W106S胶枪':'W106s胶枪','Shark700喷枪':'shark700喷枪','pinto升级款':'Pinto升级款气动喷枪','pinto GT':'Pinto GT气动喷枪','Pinto基础款':'Pinto基础款气动喷枪','pinto CHROME':'Pinto CHROME气动喷枪','100根胶棒':'胶棒100pcs','胶棒200根':'胶棒200pcs','胶棒50根':'胶棒50pcs','彩色胶棒':'彩色胶棒20pcs','防毒面具':'防毒面罩'}
CMAP={'澳大利亚':'澳洲'}
P={}  # model -> dict
def get(m):
    return P.setdefault(m,{'line':'2027无计划产品','q27':0,'s27':0,'p27':0,'ad27':0,'q26':0,'s26':0,'p26':0,'in27':False,'src26':set()})
for x in t27:
    d=get(x[rv['产品']]);d['in27']=True;d['line']=x.get(rv['产品品线']) or d['line']
    d['q27']+=g(x,'26年销量');d['s27']+=g(x,'26年销售额RMB');d['p27']+=g(x,'26年P1 RMB');d['ad27']+=g(x,'26年广告花费RMB')
for x in t26:
    m=MAP.get(x['B'],x['B']);d=get(m);d['q26']+=fl(x,'D');d['s26']+=fl(x,'C');d['p26']+=fl(x,'E');d['src26'].add(x['B'])
# ---------- difficulty ----------
def rate(p,s):return p/s if s else None
def difficulty(d):
    if d['in27'] and d['s27']==0 and d['s26']==0:return ('-','2027无目标值')
    if not d['in27']:return ('-','2027无计划')
    if d['s26']<=0:return ('高','新品/2026无销售,无历史验证')
    pts=0;why=[]
    gq=d['q27']/d['q26']-1 if d['q26'] else 99
    if gq>=1:pts+=2;why.append(f'销量需增长{gq*100:.0f}%')
    elif gq>=.5:pts+=1;why.append(f'销量需增长{gq*100:.0f}%')
    r26=rate(d['p26'],d['s26']);r27=rate(d['p27'],d['s27']) or 0
    dr=(r27-r26)*100
    if dr>=20:pts+=2;why.append(f'毛利率需提升{dr:.1f}个百分点')
    elif dr>=10:pts+=1;why.append(f'毛利率需提升{dr:.1f}个百分点')
    if d['p26']<0 and d['p27']>0:pts+=1;why.append('需由亏损转盈利')
    if d['p26']>0 and d['p27']>=5*d['p26']:pts+=1;why.append(f'毛利额需增至2026年的{d["p27"]/d["p26"]:.0f}倍')
    lvl='高' if pts>=3 else '中' if pts==2 else '低'
    return (lvl,'；'.join(why) if why else '增长幅度与利润率提升均在合理范围')
for m,d in P.items():d['lvl'],d['why']=difficulty(d)
prods=sorted(P.items(),key=lambda kv:(-kv[1]['in27'],-kv[1]['s27'],-kv[1]['s26']))
prods=[p for p in prods if any(p[1][k] for k in ('q27','s27','p27','q26','s26','p26'))]
T=lambda k:sum(d[k] for _,d in prods)
tot={k:T(k) for k in ('q27','s27','p27','q26','s26','p26','ad27')}
# ---------- line / country ----------
def agg(keyf):
    out=defaultdict(lambda:{k:0 for k in ('q27','s27','p27','q26','s26','p26')})
    for m,d in prods:
        o=out[keyf(m,d)]
        for k in o:o[k]+=d[k]
    return sorted(out.items(),key=lambda kv:-kv[1]['s27'] if kv[1]['s27'] else -kv[1]['s26']*1e-9)
lines=agg(lambda m,d:d['line'])
C={}
for x in t27:
    c=x.get(rv['国家'])
    if not c:continue
    o=C.setdefault(c,{'q27':0,'s27':0,'p27':0,'q26':0,'s26':0,'p26':0});o['q27']+=g(x,'26年销量');o['s27']+=g(x,'26年销售额RMB');o['p27']+=g(x,'26年P1 RMB')
for x in t26:
    c=CMAP.get(x['A'],x['A']);o=C.setdefault(c,{'q27':0,'s27':0,'p27':0,'q26':0,'s26':0,'p26':0});o['q26']+=fl(x,'D');o['s26']+=fl(x,'C');o['p26']+=fl(x,'E')
C={k:v for k,v in C.items() if any(v.values())}
ctry=sorted(C.items(),key=lambda kv:-kv[1]['s27'] if kv[1]['s27'] else -kv[1]['s26']*1e-9)
inner=sum(g(x,'26年销售额RMB') for x in t27 if x.get(rv['站内|外'])=='站内');outer=tot['s27']-inner
# ---------- key stats ----------
newp=[(m,d) for m,d in prods if d['in27'] and d['s27']>0 and d['s26']<=0]
new_s=sum(d['s27'] for _,d in newp);new_p=sum(d['p27'] for _,d in newp)
new_names='、'.join(m for m,_ in sorted(newp,key=lambda kv:-kv[1]['s27']))
cont=[(m,d) for m,d in prods if d['in27'] and d['s27']>0 and d['s26']>0]
cont_s27=sum(d['s27'] for _,d in cont);cont_s26=sum(d['s26'] for _,d in cont)
cont_p27=sum(d['p27'] for _,d in cont);cont_p26=sum(d['p26'] for _,d in cont)
dropped=[(m,d) for m,d in prods if not d['in27'] and d['s26']>0]
drop_s=sum(d['s26'] for _,d in dropped);drop_p=sum(d['p26'] for _,d in dropped)
neg26=[(m,d) for m,d in cont if d['p26']<0 and d['p27']>0]
lvl_cnt={l:[(m,d) for m,d in prods if d['lvl']==l] for l in ('高','中','低')}
lvl_s={l:sum(d['s27'] for _,d in v) for l,v in lvl_cnt.items()}
top=sorted(cont,key=lambda kv:-kv[1]['s27'])[:6]
us=C['美国'];de=C['德国']
# ---------- helpers ----------
def pct(a,b):return None if not b else a/b-1
def gtxt(a,b):
    if not b:return '新增' if a else '-'
    v=(a/b-1)*100;return f'{v:+.0f}%' if abs(v)>=1 else f'{v:+.1f}%'
def ptxt(p,s):return '-' if not s else f'{p/s*100:.1f}%'
def money(v,cls=''):
    return f'<td class="n m{" neg" if v<0 else ""}{cls}" data-v="{v:.2f}"></td>'
def num(v):return f'<td class="n{" neg" if v<0 else ""}">{v:,.0f}</td>'
def gcell(a,b,neg_bad=True):
    t=gtxt(a,b);c=''
    if t.startswith('+'):c=' up'
    elif t.startswith('-') and t!='-':c=' neg'
    return f'<td class="n{c}">{t}</td>'
def dcell(a,b):
    v=a-b;return f'<td class="n m{" neg" if v<0 else " up"}" data-v="{v:.2f}" data-sign="1"></td>'
LC={'高':'bad','中':'warn','低':'good','-':'neu'}
def row27(m,d,i):
    return (f'<tr><td class=i>{i}</td><td>{e(m)}</td><td>{e(d["line"])}</td>'
      f'{num(d["q27"])}{money(d["s27"])}{money(d["p27"])}<td class="n">{ptxt(d["p27"],d["s27"])}</td>'
      f'{num(d["q26"])}{money(d["s26"])}{money(d["p26"])}<td class="n{" neg" if d["p26"]<0 else ""}">{ptxt(d["p26"],d["s26"])}</td>'
      f'{gcell(d["q27"],d["q26"])}{gcell(d["s27"],d["s26"])}{dcell(d["p27"],d["p26"])}'
      f'<td><span class="tag {LC[d["lvl"]]}">{d["lvl"]}</span></td><td class=why>{e(d["why"])}</td></tr>')
def totrow(label,d,cols=2):
    return (f'<tr class=t><td></td><td colspan="{cols}">{label}</td>{num(d["q27"])}{money(d["s27"])}{money(d["p27"])}<td class="n">{ptxt(d["p27"],d["s27"])}</td>'
      f'{num(d["q26"])}{money(d["s26"])}{money(d["p26"])}<td class="n{" neg" if d["p26"]<0 else ""}">{ptxt(d["p26"],d["s26"])}</td>'
      f'{gcell(d["q27"],d["q26"])}{gcell(d["s27"],d["s26"])}{dcell(d["p27"],d["p26"])}')
HEAD='<th class=n>2027销量</th><th class=n>2027销售额</th><th class=n>2027毛利(P1)</th><th class=n>2027毛利率</th><th class=n>2026销量</th><th class=n>2026销售额</th><th class=n>2026毛利</th><th class=n>2026毛利率</th><th class=n>销量环比</th><th class=n>销售额环比</th><th class=n>毛利增减额</th>'
def table(id_,first,rows_html,total_html,extra_head='',extra_cols=''):
    return f'<table id="{id_}"><thead><tr><th>#</th>{first}{HEAD}{extra_head}</tr></thead><tbody>{rows_html}{total_html}</tbody></table>'
# product table
prow=''.join(row27(m,d,i) for i,(m,d) in enumerate(prods,1))
T1=table('t1','<th>型号</th><th>品线</th>',prow,totrow('合计',tot)+'<td></td><td></td></tr>','<th>实现难度</th><th>判断依据</th>')
lrow=''
for i,(l,d) in enumerate(lines,1):
    lrow+=(f'<tr><td class=i>{i}</td><td>{e(l)}</td>{num(d["q27"])}{money(d["s27"])}{money(d["p27"])}<td class="n">{ptxt(d["p27"],d["s27"])}</td>{num(d["q26"])}{money(d["s26"])}{money(d["p26"])}<td class="n{" neg" if d["p26"]<0 else ""}">{ptxt(d["p26"],d["s26"])}</td>{gcell(d["q27"],d["q26"])}{gcell(d["s27"],d["s26"])}{dcell(d["p27"],d["p26"])}</tr>')
T2=table('t2','<th>品线</th>',lrow,totrow('合计',tot,1)+'</tr>')
crow=''
for i,(c,d) in enumerate(ctry,1):
    crow+=(f'<tr><td class=i>{i}</td><td>{e(c)}</td>{num(d["q27"])}{money(d["s27"])}{money(d["p27"])}<td class="n">{ptxt(d["p27"],d["s27"])}</td>{num(d["q26"])}{money(d["s26"])}{money(d["p26"])}<td class="n{" neg" if d["p26"]<0 else ""}">{ptxt(d["p26"],d["s26"])}</td>{gcell(d["q27"],d["q26"])}{gcell(d["s27"],d["s26"])}{dcell(d["p27"],d["p26"])}</tr>')
ctot={k:sum(d[k] for _,d in ctry) for k in ('q27','s27','p27','q26','s26','p26')}
T3=table('t3','<th>国家</th>',crow,totrow('合计',ctot,1)+'</tr>')
# ---------- judgement text ----------
r26=tot['p26']/tot['s26']*100;r27=tot['p27']/tot['s27']*100
def M(v):return f'<span class="m" data-v="{v:.2f}"></span>'
J=[]
J.append(('1','利润是最大的难点：毛利要从亏损转为 21.5% 的利润率',
 f'2026 年全年毛利 {M(tot["p26"])}（毛利率 {r26:.1f}%），2027 年目标毛利(P1) {M(tot["p27"])}（{r27:.1f}%），需要增加 {M(tot["p27"]-tot["p26"])}。销售额只需增长 {pct(tot["s27"],tot["s26"])*100:.0f}%，销量增长 {pct(tot["q27"],tot["q26"])*100:.0f}%，所以目标的主要缺口在利润率。其中有 {len(neg26)} 个 2026 年亏损的在售产品，2027 年目标都是盈利。','高'))
J.append(('2','美国市场：2026 年最大亏损来源，2027 年要承担最大的利润目标',
 f'美国占 2026 年销售额 {us["s26"]/tot["s26"]*100:.0f}%，毛利 {M(us["p26"])}（{us["p26"]/us["s26"]*100:.1f}%）。2027 年目标美国销售额 {M(us["s27"])}（{gtxt(us["s27"],us["s26"])}），毛利 {M(us["p27"])}（{us["p27"]/us["s27"]*100:.1f}%），占全部目标毛利的 {us["p27"]/tot["p27"]*100:.0f}%。美国毛利率达不到目标时，会直接拉低全年毛利。','高'))
J.append(('3','依赖 2026 年没有销售的新品，销售额没有历史验证',
 f'2026 年无销售、2027 年有目标的产品共 {len(newp)} 个（{new_names}），目标销售额 {M(new_s)}，占 2027 年总目标 {new_s/tot["s27"]*100:.0f}%，目标毛利 {M(new_p)}，占 {new_p/tot["p27"]*100:.0f}%。这部分只能靠新品上市节奏和预估单价判断，缺少 2026 年数据支撑。其中原浆油漆、免稀释油漆因 2026 年的“油漆”无法确定对应关系，也按无历史处理，金额较小。','高'))
J.append(('4','在售产品销量要大幅放量',
 f'2027 年有目标且 2026 年有销售的 {len(cont)} 个产品，销售额由 {M(cont_s26)} 增至 {M(cont_s27)}（{gtxt(cont_s27,cont_s26)}），毛利由 {M(cont_p26)} 增至 {M(cont_p27)}。同时 2026 年有销售而 2027 年没有计划的 {len(dropped)} 个产品，销售额 {M(drop_s)}，毛利 {M(drop_p)}，目标里没有承接这部分销量。','中'))
big=sorted([(m,d) for m,d in cont if d['q26']>0 and d['q27']/d['q26']>=2],key=lambda kv:-kv[1]['s27'])[:6]
J.append(('5','销量需要翻倍以上的主力产品',
 '；'.join(f'{m}：销量 {d["q26"]:,.0f}→{d["q27"]:,.0f} 件（{gtxt(d["q27"],d["q26"])}）' for m,d in big)+'。这些产品的目标是用 2026 年的基数乘以多倍，实现难度取决于库存、广告投入和排名能否同步提升。','高'))
J.append(('6','德国和美国的增长倍数最高',
 '；'.join(f'{c}：销售额 {M(d["s26"])}→{M(d["s27"])}（{gtxt(d["s27"],d["s26"])}）' for c,d in ctry if c in ('美国','德国','英国'))+f'。2026 年有销售的墨西哥、荷兰、波兰在 2027 年目标中没有计划。','中'))
J.append(('7','站外销售占比',
 f'2027 年目标中站外销售额 {M(outer)}，占 {outer/tot["s27"]*100:.1f}%；2026 年数据没有站内外拆分，无法对比历史。','中'))
adr=tot['ad27']/tot['s27']*100
J.append(('8','广告费用',
 f'2027 年目标广告花费合计 {M(tot["ad27"])}，占目标销售额 {adr:.1f}%。2026 年数据里没有广告花费，无法验证这个比例是否合理，需要补充 2026 年实际广告花费后再核对。','中'))
SUG=[
 f'先验证利润假设：2026 年毛利为负的 {len(neg26)} 个产品，逐个核对 2027 年目标毛利率依据（价格、成本、广告占比变化），没有依据的下调目标。',
 '美国站单独拆目标：先给美国设定扭亏时间点和月度毛利率，再看全年毛利能否达到。',
 f'新品目标分阶段：{new_names}按上市时间和库存计划拆月度，上市延迟时同步调整全年目标。',
 '销量翻倍以上的产品，提前确认库存、广告预算和排名提升路径，设置月度跟踪点，出现差距时及时调整。',
 '补充 2026 年的月度数据、广告花费和站内外拆分，用于判断季节性和目标节奏。']
# ---------- html ----------
LVLTXT=f'高 {len(lvl_cnt["高"])} 个（占 2027 目标销售额 {lvl_s["高"]/tot["s27"]*100:.0f}%）、中 {len(lvl_cnt["中"])} 个（{lvl_s["中"]/tot["s27"]*100:.0f}%）、低 {len(lvl_cnt["低"])} 个（{lvl_s["低"]/tot["s27"]*100:.0f}%）'
jhtml=''.join(f'<div class="j"><div class="jh"><span class="tag {LC[l]}">{l}</span> <b>{i}. {e(t)}</b></div><div class="jb">{b}</div></div>' for i,t,b,l in J)
shtml=''.join(f'<li>{e(s)}</li>' for s in SUG)
page=f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><title>2027年目标 vs 2026年销售数据 对比与实现难度判断</title><style>
body{{margin:0;font-family:"PingFang SC","Microsoft YaHei",sans-serif;background:#f4f6f5;color:#1f2937}}
header{{background:#0d7849;color:#fff;padding:22px 32px}}header h1{{margin:0 0 6px;font-size:22px}}header div{{font-size:13px;opacity:.9}}
.banner{{background:linear-gradient(135deg,#0d7849,#16a34a);color:#fff;display:flex;gap:16px;padding:18px 32px;flex-wrap:wrap}}
.banner div{{flex:1;min-width:200px;background:rgba(255,255,255,.15);border-radius:8px;padding:12px 16px}}.banner b{{display:block;font-size:20px}}.banner span{{font-size:12px;opacity:.95}}
main{{padding:20px 32px}}section{{background:#fff;border-radius:8px;padding:16px 20px;margin-bottom:22px;box-shadow:0 1px 3px #0001;overflow-x:auto}}
h2{{margin:0 0 4px;color:#0d7849;font-size:18px}}.d{{margin:0 0 10px;color:#6b7280;font-size:13px}}
table{{border-collapse:collapse;width:100%;font-size:12.5px}}th,td{{padding:6px 7px;border-bottom:1px solid #e5e7eb;text-align:left;white-space:nowrap}}th{{background:#ecfdf5;color:#065f46}}
td.why{{white-space:normal;min-width:260px;color:#4b5563}}.n{{text-align:right;font-variant-numeric:tabular-nums}}.neg{{color:#dc2626}}.up{{color:#16a34a}}.i{{color:#9ca3af}}
tr.t td{{font-weight:700;background:#f9fafb}}.tag{{display:inline-block;padding:1px 9px;border-radius:10px;font-size:12px;color:#fff;font-weight:700}}
.tag.bad{{background:#dc2626}}.tag.warn{{background:#d97706}}.tag.good{{background:#16a34a}}.tag.neu{{background:#9ca3af}}
.j{{border-left:4px solid #0d7849;background:#f9fafb;margin:10px 0;padding:8px 14px;border-radius:4px}}.jh{{margin-bottom:4px}}.jb{{font-size:13px;line-height:1.8}}
.note{{font-size:12.5px;color:#4b5563;line-height:1.9}}ol,ul{{line-height:1.9;font-size:13px}}
.bar{{position:fixed;right:16px;top:14px;display:flex;gap:8px}}.bar button{{background:#fff;color:#0d7849;border:0;border-radius:6px;padding:8px 14px;cursor:pointer;font-weight:700}}.bar button.on{{background:#facc15}}
@media print{{.bar{{display:none}}body{{background:#fff}}section{{box-shadow:none}}}}
</style></head><body>
<div class="bar"><button id="bu" class="on" onclick="cur('USD')">美元 USD</button><button id="br" onclick="cur('RMB')">人民币 RMB</button><button onclick="window.print()">打印/导出PDF</button></div>
<header><h1>2027年目标 vs 2026年销售数据：对比与实现难度判断</h1><div>数据来源：{SRC27}（工作表“2027年目标 第二版”）、2026年销售数据.xlsx｜生成时间：{datetime.date.today()}｜产品 {len(prods)} 个｜汇率 1 美元 = {FX} 元人民币（可切换币种）</div></header>
<div class="banner"><div><span>2027目标销量 / 2026销量</span><b>{tot["q27"]:,.0f} / {tot["q26"]:,.0f} 件</b><span>环比 {gtxt(tot["q27"],tot["q26"])}</span></div>
<div><span>2027目标销售额 / 2026销售额</span><b>{M(tot["s27"])} / {M(tot["s26"])}</b><span>环比 {gtxt(tot["s27"],tot["s26"])}</span></div>
<div><span>2027目标毛利(P1) / 2026毛利</span><b>{M(tot["p27"])} / {M(tot["p26"])}</b><span>毛利率 {r27:.1f}% / {r26:.1f}%</span></div></div>
<main>
<section><h2>01 各产品 2027 目标与 2026 实际对比</h2><p class="d">按 2027 目标销售额从高到低排列，之后是 2026 年有销售但 2027 年无计划的产品。毛利率 = 毛利 ÷ 销售额；环比 = 2027 目标 ÷ 2026 − 1；“新增”表示 2026 年没有数据。实现难度的评分规则见“口径说明”。难度评级分布：{LVLTXT}。</p>{T1}</section>
<section><h2>02 品线汇总</h2><p class="d">品线按 2027 年目标表的“产品品线”归类，2026 年有销售而 2027 年无计划的产品归入“2027无计划产品”。</p>{T2}</section>
<section><h2>03 国家汇总</h2><p class="d">2026 年的“澳大利亚”按“澳洲”对应。</p>{T3}</section>
<section><h2>04 判断意见：2027 目标的实现难度</h2><p class="d">基于 2026 年实际数据对 2027 年目标逐项判断。标签表示难度：高、中、低。</p>{jhtml}
<h3 style="color:#0d7849;font-size:15px">建议的处理顺序</h3><ol>{shtml}</ol></section>
<section><h2>口径说明与待确认事项</h2><div class="note">
1. <b>毛利口径（待确认）</b>：2027 年目标表没有“毛利”，只有 P1，所以本报告用 2027 年的 P1 对比 2026 年的“毛利”。2026 年毛利合计 {r26:.1f}% 的利润率，不像不含广告的毛利，更像扣除广告等费用后的口径，所以这样对比。如果 2026 年毛利是未扣广告的口径，请告诉我，结论会变。<br>
2. <b>币种</b>：两份表的金额都按人民币处理（同款 W101 的 2026 年单价约 102 元，2027 年约 95 元，量级一致）。美元按 1 美元 = {FX} 元人民币换算（取自之前原表里美国站的汇率），页面右上角可切换。<br>
3. <b>2026 年数据期间</b>：2026 年销售数据表里没有日期，我按全年数据处理。若只到 12 月某日，全年环比会偏高。<br>
4. <b>2027 年目标版本</b>：本报告使用 <code>{SRC27}</code>，销售额合计 {M(tot["s27"])}，毛利(P1) {M(tot["p27"])}。与此前上传的 <code>2027年目标.xlsx</code> 相比，销量、销售额不变，只有 Hornet S 喷枪的 P1 由 ¥17,294,999 降为 ¥14,937,683，因此总 P1 由 ¥45,385,427 降为 ¥43,028,111，广告花费合计由 ¥20,045,300 升为 ¥22,402,616。与更早的 12.06 版（含巴西，销售额 ¥357.9M）相比目标明显更低，此版本里巴西没有目标值。<br>
5. <b>型号对应</b>：两表型号写法不同，已按名称对应：W106S胶枪→W106s胶枪、Shark700喷枪→shark700喷枪、pinto升级款/GT/基础款/CHROME→Pinto对应款、100根/200根/50根胶棒→胶棒100/200/50pcs、彩色胶棒→彩色胶棒20pcs、防毒面具→防毒面罩。2026 年的“油漆”无法确定对应 2027 年的原浆油漆还是免稀释油漆，按各自独立处理。2026 年同一站点和型号有多行，已按型号合计。<br>
6. <b>难度评分规则</b>：2026 年无销售的新品为“高”；其他产品按三项计分：销量需增长 ≥100% 计 2 分、50–100% 计 1 分；毛利率需提升 ≥20 个百分点计 2 分、10–20 个百分点计 1 分；2026 年亏损而 2027 年目标盈利计 1 分；2026 年毛利为正而 2027 年目标毛利 ≥5 倍计 1 分。总分 ≥3 为“高”，2 分为“中”，≤1 分为“低”。2027 年无计划的产品不评级。<br>
7. “环比”按你的说法使用，实际是 2027 年目标对 2026 年的同比增幅。</div></section></main>
<script>var FX={FX},C='USD';
function fmt(v){{var a=Math.abs(v),s=C=='USD'?v/FX:v;var p=C=='USD'?'$':'¥';var t=Math.abs(s).toLocaleString('en-US',{{maximumFractionDigits:0}});return (s<0?'-':'')+p+t}}
function cur(c){{C=c;document.getElementById('bu').className=c=='USD'?'on':'';document.getElementById('br').className=c=='RMB'?'on':'';
document.querySelectorAll('.m').forEach(function(e){{var v=parseFloat(e.getAttribute('data-v'));var t=fmt(v);if(e.getAttribute('data-sign')&&v>0)t='+'+t;e.textContent=t}})}}
cur('USD');</script></body></html>'''
open(OUTN+'.html','w',encoding='utf-8').write(page)
# ---------- xlsx ----------
def colname(i):
    s=''
    while True:
        s=chr(65+i%26)+s;i=i//26-1
        if i<0:break
    return s
def sheet(rows,widths,pcts=(),money=()):
    out=['<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><cols>']
    for i,w in enumerate(widths,1):out.append(f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>')
    out.append('</cols><sheetData>')
    for r,row in enumerate(rows,1):
        out.append(f'<row r="{r}">')
        for c,v in enumerate(row):
            ref=f'{colname(c)}{r}'
            if v is None or v=='':continue
            if isinstance(v,(int,float)):
                st=4 if c in pcts and r>1 else 3 if c in money and r>1 else 2 if r>1 else 1
                out.append(f'<c r="{ref}" s="{st}"><v>{v}</v></c>')
            else:
                out.append(f'<c r="{ref}" t="inlineStr" s="{1 if r==1 else 0}"><is><t xml:space="preserve">{e(str(v))}</t></is></c>')
        out.append('</row>')
    out.append('</sheetData></worksheet>');return ''.join(out)
def frac(a,b):return None if not b else a/b
def block(items,first_cols):
    hdr=first_cols+['2027销量','2027销售额(RMB)','2027毛利P1(RMB)','2027毛利率','2026销量','2026销售额(RMB)','2026毛利(RMB)','2026毛利率','销量环比','销售额环比','毛利增减额(RMB)','2027销售额(USD)','2027毛利P1(USD)','2026销售额(USD)','2026毛利(USD)','毛利增减额(USD)']
    return hdr
n0=None
def datarow(first,d):
    gq=None if not d['q26'] else d['q27']/d['q26']-1;gs=None if not d['s26'] else d['s27']/d['s26']-1
    return first+[d['q27'],round(d['s27'],2),round(d['p27'],2),frac(d['p27'],d['s27']),d['q26'],round(d['s26'],2),round(d['p26'],2),frac(d['p26'],d['s26']),gq if gq is not None else ('新增' if d['q27'] else ''),gs if gs is not None else ('新增' if d['s27'] else ''),round(d['p27']-d['p26'],2),round(d['s27']/FX,2),round(d['p27']/FX,2),round(d['s26']/FX,2),round(d['p26']/FX,2),round((d['p27']-d['p26'])/FX,2)]
# sheet1
fc=1+2
r1=[block(None,['型号','品线'])+['实现难度','判断依据']]
for m,d in prods:r1.append(datarow([m,d['line']],d)+[d['lvl'],d['why']])
r1.append(datarow(['合计',''],tot)+['',''])
r2=[block(None,['品线'])]+[datarow([l],d) for l,d in lines]+[datarow(['合计'],tot)]
r3=[block(None,['国家'])]+[datarow([c],d) for c,d in ctry]+[datarow(['合计'],ctot)]
r4=[['序号','标题','难度','内容']]
import re
for i,t,b,l in J:r4.append([i,t,l,re.sub(r'<[^>]+>','',b)])
r4+=[['','','',''],['','建议的处理顺序','','']]+[[str(i),s,'',''] for i,s in enumerate(SUG,1)]
r4+=[['','','',''],['','口径说明','','']]+[[str(i),re.sub(r'<[^>]+>','',t),'',''] for i,t in enumerate(re.findall(r'(?:^|<br>)\s*\d\. (.*?)(?=<br>\s*\d\. |</div>)',page.split('口径说明与待确认事项')[1],re.S),1)]
w=[26,12]+[12,16,16,10,12,16,16,10,10,10,16,16,16,16,16,16]
pc=(6,10,11,12);mo=(4,5,7,8,13,14,15,16,17,18)
def shift(rows,k):return rows
sheets=[('产品对比',sheet(r1,[26,12]+w[2:]+[10,50],pcts=(5,9,10,11),money=(4,5,7,8,12,13,14,15,16,17))),
 ('品线汇总',sheet(r2,[16]+w[2:],pcts=(4,8,9,10),money=(2,3,5,6,10,11,12,13,14,15))),
 ('国家汇总',sheet(r3,[12]+w[2:],pcts=(4,8,9,10),money=(2,3,5,6,10,11,12,13,14,15))),
 ('判断意见',sheet(r4,[6,40,8,120]))]
# fix: columns indices for sheet1 have 2 leading text cols
styles='''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><numFmts count="2"><numFmt numFmtId="164" formatCode="#,##0;[Red]-#,##0"/><numFmt numFmtId="165" formatCode="0.0%;[Red]-0.0%"/></numFmts><fonts count="2"><font><sz val="11"/><name val="Microsoft YaHei"/></font><font><b/><color rgb="FFFFFFFF"/><sz val="11"/><name val="Microsoft YaHei"/></font></fonts><fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF0D7849"/></patternFill></fill></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="5"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/><xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/><xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/><xf numFmtId="165" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/></cellXfs></styleSheet>'''
def write_xlsx(path):
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        n=len(sheets)
        z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'+''.join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' for i in range(1,n+1))+'</Types>')
        z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        z.writestr('xl/workbook.xml','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'+''.join(f'<sheet name="{nm}" sheetId="{i}" r:id="rId{i}"/>' for i,(nm,_) in enumerate(sheets,1))+'</sheets></workbook>')
        z.writestr('xl/_rels/workbook.xml.rels','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+''.join(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in range(1,n+1))+f'<Relationship Id="rId{n+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>')
        z.writestr('xl/styles.xml',styles)
        for i,(_,x) in enumerate(sheets,1):z.writestr(f'xl/worksheets/sheet{i}.xml',x)
write_xlsx(OUTN+'.xlsx')
print('prods',len(prods),'tot',{k:round(v) for k,v in tot.items()})
print('new',len(newp),round(new_s),round(new_p),new_names);print('cont',len(cont),round(cont_s26),round(cont_s27),round(cont_p26),round(cont_p27))
print('dropped',len(dropped),round(drop_s),round(drop_p));print('neg26->pos',len(neg26),[m for m,_ in neg26])
print({l:(len(v),round(lvl_s[l])) for l,v in lvl_cnt.items()})
print('inner',round(inner),'outer',round(outer),'ad',round(tot['ad27']))
