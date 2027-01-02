import re
import sys,html,datetime,zipfile
from share_brand import *
SRC27=sys.argv[1];OUTN=sys.argv[2]
e=html.escape
T=targets(SRC27);INV={v:k for k,v in CC.items()}
LINES={'喷枪':['US','UK','DE','IT','FR','ES'],'胶枪':['US','UK','DE'],'测温枪':['US','UK','DE','FR']}
def usd_local(c,v):return v*RATE[c]/USD
def p(v,d=1):
    x=round(v*100,d);return f'{(0.0 if x==0 else x):.{d}f}%'
def fmtn(v):return f'{v:,.0f}'
def fmtm(v):return f'${v:,.0f}'
res={}   # (line,c) -> dict
for line,cs in LINES.items():
    for c in cs:
        key=(line,c);t=T.get((line,INV[c]),[0,0,0]);m=MK[key]
        mu=sum(m['u']);mg=sum(m['g'])
        r=dict(mu=mu,mg=mg,mg_usd=usd_local(c,mg),tu=t[0],tg=t[1]/RATE[c],tg_usd=t[1]/USD,uyoy=m['uyoy'],gyoy=m['gyoy'],umiss=m['umiss'],gmiss=m['gmiss'])
        r['us']=r['tu']/mu;r['gs']=r['tg']/mg
        r['us_lo']=r['tu']/(mu*1.1);r['us_hi']=r['tu']/(mu*.9);r['gs_lo']=r['tg']/(mg*1.1);r['gs_hi']=r['tg']/(mg*.9)
        if True:
            til=BRL[(line,c)].get('TILSWALL')
            for what,val,k in (('units',r['tu'],'u'),('gms',r['tg'],'g')):
                have=any(b[what] is not None for b in BRL[(line,c)].values())
                if not have:r[k+'rank']=None;continue
                rk,L,ab,be=rank((line,c),val,what,excl='TILSWALL')
                r[k+'rank']=(rk,len(L),ab,be)
                if til and til[what] is not None:
                    r[k+'til']=til[what];r[k+'tilrank']=rank((line,c),til[what],what)[0]
                    r[k+'tilshare']=til[what]/(mu if what=='units' else mg)
                r[k+'list']=rank((line,c),val,what)[1]
        res[key]=r
def between(rk,conv):
    if rk is None:return '无品牌数据'
    r,n,ab,be=rk
    f=lambda x:f'{x[1]}（{conv(x[0])}）'
    if r==1:return f'高于第 1 名竞品 {f(be)}' if be else '高于所有已收录竞品'
    if be is None:return f'低于所有已收录竞品（共 {n} 个）'
    return f'介于 {f(ab)} 与 {f(be)} 之间'
def rktxt(rk):
    if rk is None:return '-'
    r,n,_,be=rk;return f'第 {r} 名' if be is not None else f'第 {r} 名及以后'
def cu(c):return lambda v:f'{v:,.0f}件'
def cg(c):return lambda v:fmtm(usd_local(c,v))
TH=lambda hs:''.join(f'<th class="n">{h}</th>' if i else f'<th>{h}</th>' for i,h in enumerate(hs))
def tr(cells,cls=''):return f'<tr class="{cls}">'+''.join(f'<td class="n">{c}</td>' if i and not str(c).startswith('<') else (f'<td>{c}</td>' if i==0 else f'{c}') for i,c in enumerate(cells))+'</tr>'
def tdl(t):return f'<td class="txt">{e(t)}</td>'
def tdn(t,cls=''):return f'<td class="n {cls}">{t}</td>'
def unit_table(line):
    cs=LINES[line];has=True
    hs=['国家','2026大盘销量（全年估）','大盘同比','2027目标销量','销量市占','市场-10%时','市场+10%时']+(['2026 TILSWALL 销量','2026 TILSWALL 份额','2026名次','2027目标名次','2027目标介于'] if has else [])
    h=f'<table><thead><tr>{TH(hs)}</tr></thead><tbody>'
    A=[0,0,0,0]
    for c in cs:
        r=res[(line,c)]
        row=f'<tr><td>{INV[c]}</td>{tdn(fmtn(r["mu"]))}{tdn(("%+.1f%%"%(r["uyoy"]*100)),"neg" if r["uyoy"]<0 else "up")}{tdn(fmtn(r["tu"]))}{tdn("<b>"+p(r["us"])+"</b>")}{tdn(p(r["us_lo"]))}{tdn(p(r["us_hi"]))}'
        if has:
            rk=r['urank']
            if rk is None:row+=f'{tdn("-")}{tdn("-")}{tdn("-")}{tdn("-")}{tdl("无该国品牌销量数据")}'
            else:row+=f'{tdn(fmtn(r["util"]) if "util" in r else "-")}{tdn(p(r["utilshare"]) if "utilshare" in r else "-")}{tdn("第 %d 名"%r["utilrank"] if "utilrank" in r else "未列入榜单")}{tdn("<b>"+rktxt(rk)+"</b>")}{tdl(between(rk,cu(c)))}'
            if 'util' in r:A[3]+=r['util']
        row+='</tr>';h+=row;A[0]+=r['mu'];A[1]+=r['tu']
    tot=f'<tr class="t"><td>可比国家合计</td>{tdn(fmtn(A[0]))}{tdn("")}{tdn(fmtn(A[1]))}{tdn("<b>"+p(A[1]/A[0])+"</b>")}{tdn(p(A[1]/(A[0]*1.1)))}{tdn(p(A[1]/(A[0]*.9)))}'
    if has:tot+=f'{tdn(fmtn(A[3]))}{tdn(p(A[3]/A[0]))}{tdn("")}{tdn("")}{tdl("")}'
    return h+tot+'</tr></tbody></table>',A
def sales_table(line):
    cs=LINES[line];has=True
    hs=['国家','2026大盘销售额（全年估，美元）','大盘同比','2027目标销售额（美元）','销售额市占','市场-10%时','市场+10%时']+(['2026 TILSWALL 销售额（美元）','2026 TILSWALL 份额','2026名次','2027目标名次','2027目标介于'] if has else [])
    h=f'<table><thead><tr>{TH(hs)}</tr></thead><tbody>'
    A=[0,0,0]
    for c in cs:
        r=res[(line,c)]
        row=f'<tr><td>{INV[c]}</td>{tdn(fmtm(r["mg_usd"]))}{tdn(("%+.1f%%"%(r["gyoy"]*100)).replace("-0.0%","0.0%"),"neg" if r["gyoy"]<-0.0005 else "up")}{tdn(fmtm(r["tg_usd"]))}{tdn("<b>"+p(r["gs"])+"</b>")}{tdn(p(r["gs_lo"]))}{tdn(p(r["gs_hi"]))}'
        if has:
            rk=r['grank']
            if rk is None:row+=f'{tdn("-")}{tdn("-")}{tdn("-")}{tdn("-")}{tdl("无该国品牌销售额数据")}'
            else:
                if 'gtil' in r:
                    row+=f'{tdn(fmtm(usd_local(c,r["gtil"])))}{tdn(p(r["gtilshare"]))}{tdn("第 %d 名"%r["gtilrank"])}'
                    A[2]+=usd_local(c,r['gtil'])
                else:row+=f'{tdn("-")}{tdn("-")}{tdn("未列入榜单")}'
                row+=f'{tdn("<b>"+rktxt(rk)+"</b>")}{tdl(between(rk,cg(c)))}'
        row+='</tr>';h+=row;A[0]+=r['mg_usd'];A[1]+=r['tg_usd']
    tot=f'<tr class="t"><td>可比国家合计</td>{tdn(fmtm(A[0]))}{tdn("")}{tdn(fmtm(A[1]))}{tdn("<b>"+p(A[1]/A[0])+"</b>")}{tdn(p(A[1]/(A[0]*1.1)))}{tdn(p(A[1]/(A[0]*.9)))}'
    miss=[INV[c] for c in cs if res[(line,c)]['grank'] is None]
    if has:tot+=f'{tdn("")}{tdn("")}{tdn("")}{tdn("")}{tdl("品牌销售额合计不含"+"、".join(miss) if miss else "")}'
    return h+tot+'</tr></tbody></table>',A
tabs={}
for line in LINES:tabs[line]=(unit_table(line),sales_table(line))
tot_line={}
for line,cs in LINES.items():
    mu=sum(res[(line,c)]['mu'] for c in cs);tu=sum(res[(line,c)]['tu'] for c in cs)
    mg=sum(res[(line,c)]['mg_usd'] for c in cs);tg=sum(res[(line,c)]['tg_usd'] for c in cs)
    # 目标总量(该品线全部国家)
    allu=sum(v[0] for (l,_),v in T.items() if l==line);alls=sum(v[1] for (l,_),v in T.items() if l==line)/USD
    tot_line[line]=dict(mu=mu,tu=tu,mg=mg,tg=tg,us=tu/mu,gs=tg/mg,cov_u=tu/allu if allu else 0,cov_s=tg/alls if alls else 0,allu=allu,alls=alls)
# ---- 表内设定对比(喷枪) ----
PLAN={'US':.1,'UK':.2,'DE':.2,'IT':.2,'FR':.2,'ES':.2}
plan_rows='';ps=0;pt=0
for c,sh in PLAN.items():
    base=MK[('喷枪',c)]['u25'];pu=base*sh;tu=res[('喷枪',c)]['tu'];ps+=pu;pt+=tu
    plan_rows+=f'<tr><td>{INV[c]}</td>{tdn(fmtn(base))}{tdn(p(sh,0))}{tdn(fmtn(pu))}{tdn(fmtn(tu))}{tdn("%+.0f%%"%((tu/pu-1)*100),"neg" if tu<pu else "up")}{tdn(p(tu/base))}</tr>'
plan_rows+=f'<tr class="t"><td>合计</td>{tdn(fmtn(sum(MK[("喷枪",c)]["u25"] for c in PLAN)))}{tdn("")}{tdn(fmtn(ps))}{tdn(fmtn(pt))}{tdn("%+.0f%%"%((pt/ps-1)*100),"neg" if pt<ps else "up")}{tdn("")}</tr>'
# ---- 摘要 ----
def sumrow(line,c):
    r=res[(line,c)];x=f'<tr><td>{line}</td><td>{INV[c]}</td>{tdn(p(r["us"]))}'
    x+=f'{tdn("<b>"+rktxt(r["urank"])+"</b>" if r["urank"] else "无品牌数据")}{tdn("第 %d 名"%r["utilrank"] if "utilrank" in r else ("未列入榜单" if r["urank"] else "-"))}{tdn(p(r["gs"]))}{tdn("<b>"+rktxt(r["grank"])+"</b>" if r["grank"] else "无品牌数据")}{tdn("第 %d 名"%r["gtilrank"] if "gtilrank" in r else ("未列入榜单" if r["grank"] else "-"))}'
    return x+'</tr>'
summary=''.join(sumrow(l,c) for l,cs in LINES.items() for c in cs)
for l in LINES:
    t=tot_line[l];summary+=f'<tr class="t"><td>{l}</td><td>可比国家合计</td>{tdn(p(t["us"]))}{tdn("")}{tdn("")}{tdn(p(t["gs"]))}{tdn("")}{tdn("")}</tr>'
def cards():
    out=''
    for l in LINES:
        t=tot_line[l];out+=f'<div><span>{l}（{len(LINES[l])} 国可比）</span><b>销量 {p(t["us"])} ／ 销售额 {p(t["gs"])}</b><span>目标覆盖该品线全部目标的销量 {p(t["cov_u"],0)}、销售额 {p(t["cov_s"],0)}</span></div>'
    return out
# ---- 结论文字 ----
F=[]
g=lambda l,c:res[(l,c)]
_by={}
for c in LINES['喷枪']:_by.setdefault(g("喷枪",c)["urank"][0],[]).append(INV[c])
F.append('喷枪销量：'+'；'.join(f'第 {k} 名：{"、".join(v)}' for k,v in sorted(_by.items()))+'。其中英国、意大利、西班牙的目标销量与 2026 年 TILSWALL 相近，是保持领先；德国和美国是靠增量追上去的。')
F.append(f'喷枪销售额：美国第 {g("喷枪","US")["grank"][0]}（目标 {fmtm(g("喷枪","US")["tg_usd"])}，份额 {p(g("喷枪","US")["gs"])}），英国第 {g("喷枪","UK")["grank"][0]}，意大利第 {g("喷枪","IT")["grank"][0]}、法国第 {g("喷枪","FR")["grank"][0]}、西班牙第 {g("喷枪","ES")["grank"][0]}；德国没有品牌销售额数据。美国销售额名次（第 {g("喷枪","US")["grank"][0]}）比销量名次（第 {g("喷枪","US")["urank"][0]}）靠前，是因为目标均价高于市场均价。')
us=g('喷枪','US')
usp26=usd_local("US",us["gtil"])/us["util"];usp27=us["tg_usd"]/us["tu"]
F.append(f'美国是最大的一块：喷枪目标销量 {fmtn(us["tu"])} 件，约为 2026 年 TILSWALL（{fmtn(us["util"])} 件）的 {us["tu"]/us["util"]:.1f} 倍；销售额目标约为 2026 年的 {usd_local("US",us["tg"])/usd_local("US",us["gtil"]):.1f} 倍，因为目标均价 ${usp27:,.0f} 是 2026 年 ${usp26:,.0f} 的 {usp27/usp26:.1f} 倍（美国喷枪大盘均价约 ${us["mg_usd"]/us["mu"]:,.0f}）。高价型号能否放量，是美国目标的关键。')
F.append(f'英国、意大利的销量目标只比 2026 年 TILSWALL 高 {(g("喷枪","UK")["tu"]/g("喷枪","UK")["util"]-1)*100:.0f}% 和 {(g("喷枪","IT")["tu"]/g("喷枪","IT")["utll"] if False else g("喷枪","IT")["tu"]/g("喷枪","IT")["util"]-1)*100:.0f}%，西班牙目标销量（{fmtn(g("喷枪","ES")["tu"])} 件）反而比 2026 年（{fmtn(g("喷枪","ES")["util"])} 件）低 {(1-g("喷枪","ES")["tu"]/g("喷枪","ES")["util"])*100:.0f}%。')
def rk1(r,k):
    x=r.get(k+'rank');return '无数据' if x is None else rktxt(x)
for _l in ('胶枪','测温枪'):
    _cs=LINES[_l]
    F.append(f'{_l}：销量名次 '+'、'.join(f'{INV[c]}{rk1(g(_l,c),"u")}（市占 {p(g(_l,c)["us"])}）' for c in _cs)+'；销售额名次 '+'、'.join(f'{INV[c]}{rk1(g(_l,c),"g")}（市占 {p(g(_l,c)["gs"])}）' for c in _cs)+'。')
    _t=[]
    for c in _cs:
        r=g(_l,c)
        if 'util' in r and 'gtil' in r:_t.append(f'{INV[c]}销量 {(r["tu"]/r["util"]-1)*100:+.0f}%、销售额 {(r["tg"]/r["gtil"]-1)*100:+.0f}%（大盘销量同比 {r["uyoy"]*100:+.0f}%）')
        else:_t.append(f'{INV[c]}：TILSWALL 未列入 2026 年榜单')
    F.append(f'{_l}目标相对 2026 年 TILSWALL：'+'；'.join(_t)+'。')
F.append('以上名次假设 2027 年大盘规模与 2026 年持平、竞争品牌销量也不变；实际上市场增长或竞争对手增长都会使名次下降。“市场±10%”两列给出了份额的敏感范围。')
fhtml=''.join(f'<li>{e(x)}</li>' for x in F)
bads=[]
page=f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><title>2027年目标 × 亚马逊大盘：市占与名次</title><style>
body{{margin:0;font-family:"PingFang SC","Microsoft YaHei",sans-serif;background:#f4f6f5;color:#1f2937}}
header{{background:#0d7849;color:#fff;padding:22px 32px}}header h1{{margin:0 0 6px;font-size:22px}}header div{{font-size:13px;opacity:.9}}
.banner{{background:linear-gradient(135deg,#0d7849,#16a34a);color:#fff;display:flex;gap:16px;padding:18px 32px;flex-wrap:wrap}}
.banner div{{flex:1;min-width:230px;background:rgba(255,255,255,.15);border-radius:8px;padding:12px 16px}}.banner b{{display:block;font-size:18px;margin:4px 0}}.banner span{{font-size:12px;opacity:.95}}
main{{padding:20px 32px}}section{{background:#fff;border-radius:8px;padding:16px 20px;margin-bottom:22px;box-shadow:0 1px 3px #0001;overflow-x:auto}}
h2{{margin:0 0 4px;color:#0d7849;font-size:18px}}h3{{margin:16px 0 6px;color:#065f46;font-size:15px}}.d{{margin:0 0 10px;color:#6b7280;font-size:13px}}
table{{border-collapse:collapse;width:100%;font-size:12.5px;margin-bottom:8px}}th,td{{padding:6px 7px;border-bottom:1px solid #e5e7eb;text-align:left;white-space:nowrap}}th{{background:#ecfdf5;color:#065f46}}
td.txt{{white-space:normal;min-width:220px;color:#4b5563}}.n{{text-align:right;font-variant-numeric:tabular-nums}}.neg{{color:#dc2626}}.up{{color:#16a34a}}
tr.t td{{font-weight:700;background:#f9fafb}}ul,ol{{line-height:1.9;font-size:13.5px}}.note{{font-size:12.5px;color:#4b5563;line-height:1.9}}
.pr{{position:fixed;right:16px;top:14px;background:#fff;color:#0d7849;border:0;border-radius:6px;padding:8px 14px;cursor:pointer;font-weight:700}}
@media print{{.pr{{display:none}}body{{background:#fff}}section{{box-shadow:none}}}}
</style></head><body><button class="pr" onclick="window.print()">打印/导出PDF</button>
<header><h1>2027年目标 × 亚马逊大盘：市占情况与能排第几</h1><div>数据来源：{SRC27}、亚马逊大盘.xlsx、2026年销售数据口径｜生成时间：{datetime.date.today()}｜金额统一为美元（汇率：1美元 = 6.7468元人民币；英镑 8.968、欧元 7.6935 元人民币）</div></header>
<div class="banner">{cards()}</div>
<main>
<section><h2>01 结论摘要</h2><p class="d">2027 年大盘规模按 2026 年全年估算值持平处理。</p><ul>{fhtml}</ul>
<h3>各品线各国家：2027 目标的市占与名次</h3>
<table><thead><tr>{TH(["品线","国家","销量市占","销量名次","2026销量名次（TILSWALL）","销售额市占","销售额名次","2026销售额名次（TILSWALL）"])}</tr></thead><tbody>{summary}</tbody></table></section>
<section><h2>02 喷枪</h2><p class="d">喷枪大盘有 6 国数据和品牌排名。名次 = 2027 年目标与 2026 年各竞品全年估算值比较（TILSWALL 是我方品牌，不作为竞品），只在大盘文件列出的品牌范围内排名。2026 名次是 TILSWALL 2026 年在列出品牌中的位置。</p>
<h3>销量</h3>{tabs["喷枪"][0][0]}<h3>销售额</h3>{tabs["喷枪"][1][0]}</section>
<section><h2>03 胶枪</h2><p class="d">胶枪大盘有美国、英国、德国三国，含品牌排名。目标里的日本（{fmtn(T[("胶枪","日本")][0])} 件）和澳洲（{fmtn(T[("胶枪","澳洲")][0])} 件）没有大盘数据，未计入。</p>
<h3>销量</h3>{tabs["胶枪"][0][0]}<h3>销售额</h3>{tabs["胶枪"][1][0]}</section>
<section><h2>04 测温枪</h2><p class="d">测温枪大盘有美国、英国、德国、法国四国，含品牌排名。目标里的加拿大、意大利、西班牙没有大盘数据，未计入。</p>
<h3>销量</h3>{tabs["测温枪"][0][0]}<h3>销售额</h3>{tabs["测温枪"][1][0]}</section>
<section><h2>05 喷枪：大盘文件里的 2027 份额设定与本次目标对照</h2><p class="d">大盘文件的喷枪表里有一组“2027年市占率”设定：美国 10%，其他五国 20%，乘以 2025 年全年大盘销量，再将合计乘以 1.05 得到喷枪总销量 {fmtn(sum(MK[("喷枪",c)]["u25"]*PLAN[c] for c in PLAN)*1.05)}。下表把它和第三版目标的喷枪销量对照。</p>
<table><thead><tr>{TH(["国家","2025大盘销量","设定份额","设定销量","第三版目标销量","目标 vs 设定","目标 ÷ 2025大盘"])}</tr></thead><tbody>{plan_rows}</tbody></table></section>
<section><h2>口径说明与数据问题</h2><div class="note">
1. <b>大盘规模</b>：取大盘文件里 2026 年 1–11 月实际值，12 月按 2025 年 12 月乘以“2026 年已有月份 ÷ 2025 年同月”的同比系数估算，得到 2026 年全年。喷枪英国 2026 年 11 月销量录为 1,221 件（其他月份 1 万多件，同月金额正常），判断为录入错误，按估算处理；测温枪美国、英国没有 11 月数据，也按估算处理。2027 年大盘按 2026 年全年持平，表中“市场±10%”给出份额的敏感范围。<br>
2. <b>金额币种</b>：大盘金额按当地货币处理（意大利 2026 年我方喷枪销售额折成欧元约 38 万，与大盘中 TILSWALL 的 GMS 38.07 万基本一致），目标销售额按各行汇率折成当地货币后再算份额，展示时统一换成美元。<br>
3. <b>品牌年化</b>：喷枪销量份额表的合计是 1–10 月，GMS 品牌表是 1–11 月，均按各自份额乘以 2026 年全年大盘估算各品牌全年值。两表对同一品牌的销量有差异时，优先用份额表。<br>
4. <b>名次含义</b>：只在大盘文件列出的品牌里排名（每国 5–11 个品牌），没有列出的品牌不参与比较，实际名次可能更靠后。名次还假设竞争对手 2027 年销量不变。<br>
5. <b>胶枪、测温枪品牌表</b>：表上只写“2026年市占率”，没有注明月份。这两个表各国“总计”行都是 1–10 月合计，测温枪美国、英国的月度数据也只到 10 月，所以按 1–10 月处理，用品牌份额折算全年；如果实际是别的周期，名次会有变化。榜单里空着或写“-”的数据按缺失处理。测温枪美国榜单里没有 TILSWALL，2026 名次记为“未列入榜单”。<br>
5-1. <b>品线对应</b>：目标的“喷枪”含 Pinto、Hornet 等全部喷枪型号；胶枪、测温枪按目标表的品线。螺丝批、配件及耗材没有大盘数据。<br>
5-2. <b>胶枪美国“总计”行</b>：销量总计 1,214,410 与月度数据 1–10 月合计 1,498,350 对不上（金额总计是对得上的），本报告用月度数据。<br>
6. <b>大盘文件内部的不一致</b>：2025 年喷枪“GMV 总表”里，英国、德国、意大利、西班牙、法国的金额约为月度数据合计的 3 倍，美国则基本一致（8363 万 vs 8240 万）。本报告统一使用月度数据，总表未采用，需要你确认口径。<br>
7. <b>2026 年我方实际</b>：报告中的“2026 TILSWALL”取自大盘品牌表，我方内部 2026 年销售数据的销量比它高约 6%–17%，两者统计口径不完全相同。</div></section>
</main></body></html>'''
open(OUTN+'.html','w',encoding='utf-8').write(page)
# ---------------- xlsx ----------------
def colname(i):
    s=''
    while True:
        s=chr(65+i%26)+s;i=i//26-1
        if i<0:break
    return s
def sheet(rows,widths,pcts=()):
    out=['<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><cols>']
    for i,w in enumerate(widths,1):out.append(f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>')
    out.append('</cols><sheetData>')
    for r,row in enumerate(rows,1):
        out.append(f'<row r="{r}">')
        for c,v in enumerate(row):
            if v is None or v=='':continue
            ref=f'{colname(c)}{r}'
            if isinstance(v,(int,float)):
                st=1+ (3 if c in pcts and r>1 else 1 if r>1 else 0) if False else (4 if c in pcts and r>1 else 2)
                out.append(f'<c r="{ref}" s="{st}"><v>{v}</v></c>')
            else:out.append(f'<c r="{ref}" t="inlineStr" s="{1 if r==1 else 0}"><is><t xml:space="preserve">{e(str(v))}</t></is></c>')
        out.append('</row>')
    out.append('</sheetData></worksheet>');return ''.join(out)
styles='''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><numFmts count="2"><numFmt numFmtId="164" formatCode="#,##0;[Red]-#,##0"/><numFmt numFmtId="165" formatCode="0.0%;[Red]-0.0%"/></numFmts><fonts count="2"><font><sz val="11"/><name val="Microsoft YaHei"/></font><font><b/><color rgb="FFFFFFFF"/><sz val="11"/><name val="Microsoft YaHei"/></font></fonts><fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF0D7849"/></patternFill></fill></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="5"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/><xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/><xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/><xf numFmtId="165" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/></cellXfs></styleSheet>'''
hdr=['品线','国家','2026大盘销量(全年估)','大盘销量同比','2027目标销量','销量市占','市场-10%时销量市占','市场+10%时销量市占','销量名次','2026 TILSWALL销量(全年估)','2026 TILSWALL销量份额','2026销量名次','2026大盘销售额(USD,全年估)','大盘销售额同比','2027目标销售额(USD)','销售额市占','市场-10%时','市场+10%时','销售额名次','2026 TILSWALL销售额(USD)','2026 TILSWALL销售额份额','2026销售额名次']
X=[hdr]
for l,cs in LINES.items():
    for c in cs:
        r=res[(l,c)]
        X.append([l,INV[c],round(r['mu']),r['uyoy'],round(r['tu']),r['us'],r['us_lo'],r['us_hi'],(rktxt(r['urank']) if r['urank'] else '无品牌数据'),round(r['util']) if 'util' in r else '',r.get('utilshare',''),('第%d名'%r['utilrank']) if 'utilrank' in r else '',round(r['mg_usd']),r['gyoy'],round(r['tg_usd']),r['gs'],r['gs_lo'],r['gs_hi'],(rktxt(r['grank']) if r['grank'] else '无品牌数据'),round(usd_local(c,r['gtil'])) if 'gtil' in r else '',r.get('gtilshare',''),('第%d名'%r['gtilrank']) if 'gtilrank' in r else ''])
for l in LINES:
    t=tot_line[l];X.append([l,'可比国家合计',round(t['mu']),'',round(t['tu']),t['us'],'','','','','','',round(t['mg']),'',round(t['tg']),t['gs'],'','','','','',''])
B=[['品线','国家','品牌','口径','2026销量(全年估)','2026销售额(USD,全年估)']]
for l,cs in LINES.items():
    for c in cs:
        for bb in sorted(BRL[(l,c)].values(),key=lambda x:-(x['units'] or 0)):
            B.append([l,INV[c],bb['name'],bb['usrc'] or '仅GMS',round(bb['units']) if bb['units'] is not None else '',round(usd_local(c,bb['gms'])) if bb['gms'] is not None else ''])
P=[['国家','2025大盘销量','设定份额','设定销量','第三版目标销量','目标vs设定','目标÷2025大盘']]
for c,sh in PLAN.items():
    base=MK[('喷枪',c)]['u25'];pu=base*sh;tu=res[('喷枪',c)]['tu'];P.append([INV[c],round(base),sh,round(pu),round(tu),tu/pu-1,tu/base])
N=[['说明']]+[[re.sub(r'<[^>]+>','',x.strip())] for x in __import__('re').split(r'<br>',page.split('口径说明与数据问题</h2><div class="note">')[1].split('</div>')[0]) if x.strip()]
sheets=[('市占汇总',sheet(X,[8,12]+[16]*20,pcts=(3,5,6,7,10,13,15,16,17,20))),('品牌年化估算',sheet(B,[8,10,16,18,18,22])),('表内设定对照',sheet(P,[10,14,10,14,16,12,14],pcts=(2,5,6))),('口径说明',sheet(N,[150]))]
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
for l,t in tot_line.items():print(l,{k:(round(v,4) if isinstance(v,float) else v) for k,v in t.items()})
