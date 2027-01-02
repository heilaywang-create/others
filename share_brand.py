from share_calc import *
R=S['2026年-喷枪']
def num(v):
    if v is None:return None
    try:return float(v)
    except:
        import re
        m=re.match(r'[\d.]+',v)
        return float(m.group().rstrip('.')) if m and '不完整' in v else None
def cell(r,c):return R.get(r,{}).get(c)
def norm(n):
    n=n.upper().replace(' ','')
    return {'GGIKING':'GGKING','TILSWALL':'TILSWALL'}.get(n,n)
# GMS tables (Jan-Nov): (country, brand col, gms col, units col, rows)
GMS={'US':('A','B','C',range(3,13)),'UK':('D','E','F',range(3,13)),'IT':('A','B','C',range(16,26)),'ES':('D','E','F',range(16,26)),'FR':('A','C','B',range(29,38))}
UNT={'US':('O','P','Q','R',range(37,42)),'UK':('S','T','U','V',range(37,42)),'DE':('O','P','Q','R',range(45,50)),'IT':('S','T','U','V',range(45,50)),'FR':('O','P','Q','R',range(53,58)),'ES':('S','T','U','V',range(53,58))}
def sums(key,n,g):
    ser=MK[key]['g' if g else 'u'];return sum(ser[:n])
BR={}   # country -> {brand: dict(name,units_annual,gms_annual,src)}
for c in ('US','UK','DE','IT','FR','ES'):
    key=('喷枪',c);fu=sum(MK[key]['u']);fg=sum(MK[key]['g'])
    u10=sums(key,10,False);u11=sums(key,11,False);g11=sums(key,11,True)
    d={}
    if c in GMS:
        b,g,u,rows=GMS[c]
        for r in rows:
            n=cell(r,b)
            if not n:continue
            gv=num(cell(r,g));uv=num(cell(r,u))
            e=d.setdefault(norm(n),dict(name=n,units=None,gms=None,usrc='',gnote=''))
            if gv is not None:e['gms']=gv/g11*fg
            if '不完整' in str(cell(r,g)):e['gnote']='（原表标注数据不完整，按下限计）'
            if uv is not None:e['units']=uv/u11*fu;e['usrc']='GMS表(1-11月)'
    if c in UNT:
        b,sh,u,tot,rows=UNT[c]
        total=num(cell(rows[0],tot))
        for r in rows:
            n=cell(r,b);uv=num(cell(r,u))
            if not n or uv is None:continue
            e=d.setdefault(norm(n),dict(name=n,units=None,gms=None,usrc='',gnote=''))
            e['units']=uv/total*fu;e['usrc']='份额表(1-10月)'
    BR[c]=d
BRL={('喷枪',c):BR[c] for c in BR}
def _n(v):
    if v is None:return None
    try:return float(v)
    except:return None
def load_generic(line,sheetname,specs):
    """胶枪/测温枪：品牌表周期按1-10月处理(与各国总计行一致)，用份额折算全年"""
    Rg=S[sheetname]
    for c,(b,g,u,rows) in specs.items():
        key=(line,c);fu=sum(MK[key]['u']);fg=sum(MK[key]['g'])
        u10=sum(MK[key]['u'][:10]);g10=sum(MK[key]['g'][:10]);d={}
        for r in rows:
            n=Rg.get(r,{}).get(b)
            if not n:continue
            gv=_n(Rg[r].get(g));uv=_n(Rg[r].get(u))
            e=d.setdefault(norm(n),dict(name=n,units=None,gms=None,usrc='品牌表(1-10月)',gnote=''))
            if gv is not None:e['gms']=gv/g10*fg
            if uv is not None:e['units']=uv/u10*fu
        BRL[key]=d
load_generic('胶枪','2026年-胶枪',{'US':('B','C','D',range(31,44)),'UK':('E','F','G',range(31,41)),'DE':('H','I','J',range(31,40))})
load_generic('测温枪','2026年-测温枪',{'US':('A','B','C',range(19,33)),'UK':('E','F','G',range(19,33)),'DE':('I','J','K',range(20,28)),'FR':('M','N','O',range(20,29))})
def rank(bk,val,what,excl=None):
    L=sorted([(b[what],b['name']) for k,b in BRL[bk].items() if b[what] is not None and k!=excl],reverse=True)
    above=[x for x in L if x[0]>val];below=[x for x in L if x[0]<=val]
    r=len(above)+1
    return r,L,(above[-1] if above else None),(below[0] if below else None)
