import sys;sys.path.insert(0,'.')
from mkt import M,S
from rd import load
from collections import defaultdict
USD=6.7468
CC={'美国':'US','英国':'UK','德国':'DE','意大利':'IT','法国':'FR','西班牙':'ES'}
RATE={'US':6.7468,'UK':8.968,'DE':7.6935,'IT':7.6935,'FR':7.6935,'ES':7.6935}  # RMB per local unit (from target table)
# ---- market FY2026 estimate ----
def est(d,g):
    s26=list(d['g26' if g else 'u26']);s25=d['g25' if g else 'u25']
    val=[i for i in range(12) if s26[i] is not None and s25[i] is not None]
    k=sum(s26[i] for i in val)/sum(s25[i] for i in val)
    full=[s26[i] if s26[i] is not None else s25[i]*k for i in range(12)]
    return full,[i+1 for i in range(12) if s26[i] is None],k
MK={}
for key,d in M.items():
    gf,gm,gk=est(d,True);uf,um,uk=est(d,False)
    MK[key]=dict(g=gf,u=uf,gmiss=gm,umiss=um,gyoy=gk-1,uyoy=uk-1,g25=sum(d['g25']),u25=sum(d['u25']))
# ---- our 2027 target (第三版) by country x line, local currency ----
def targets(path):
    A=load(path);rv={v:k for k,v in A[1].items()};yl='27年' if '27年销量' in rv else '26年'
    T=defaultdict(lambda:[0.0,0.0,0.0])
    for r in sorted(A):
        x=A[r]
        if r<2 or not x.get(rv['国家']) or not x.get(rv['产品']):continue
        c=CC.get(x[rv['国家']]);
        q=float(x.get(rv[yl+'销量']) or 0);s=float(x.get(rv[yl+'销售额RMB']) or 0)
        key=(x[rv['产品品线']],x[rv['国家']])
        t=T[key];t[0]+=q;t[1]+=s;t[2]+=float(x.get(rv['汇率']) or 0)*q if '汇率' in rv else 0
    return T
if __name__=='__main__':
    T=targets('2027年目标第三版.xlsx')
    for k,v in sorted(T.items()):
        if v[0] or v[1]:print(k,round(v[0]),round(v[1]))
    A=load('2027年目标第三版.xlsx');rv={v:k for k,v in A[1].items()}
    from collections import Counter
    print(Counter((A[r].get(rv['国家']),A[r].get(rv['汇率'])) for r in A if r>1 and A[r].get(rv['国家'])))
