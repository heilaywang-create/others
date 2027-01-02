from rdm import sheets
S=sheets('亚马逊大盘.xlsx')
fl=lambda v:None if v in (None,'') else float(v)
def series(R,col,r0,r1):return [fl(R.get(r,{}).get(col)) for r in range(r0,r1+1)]
M={}   # M[(line,country)] = dict(g25,u25,g26,u26)  (12 list each)
R=S['2026年-喷枪']
gc={'US':'I','UK':'J','DE':'K','IT':'L','FR':'M','ES':'N'};uc={'US':'P','UK':'Q','DE':'R','IT':'S','FR':'T','ES':'U'}
for c in gc:
    M[('喷枪',c)]=dict(g26=series(R,gc[c],2,13),u26=series(R,uc[c],2,13),g25=series(R,gc[c],20,31),u25=series(R,uc[c],20,31))
for line,name,cols in (('胶枪','2026年-胶枪',{'US':('C','H','M','R'),'UK':('D','I','N','S'),'DE':('E','J','O','T')}),
                       ('测温枪','2026年-测温枪',{'US':('B','H','N','T'),'UK':('C','I','O','U'),'DE':('D','J','P','V'),'FR':('E','K','Q','W')})):
    R=S[name]
    for c,(g26,u26,g25,u25) in cols.items():
        M[(line,c)]=dict(g26=series(R,g26,2,13),u26=series(R,u26,2,13),g25=series(R,g25,2,13),u25=series(R,u25,2,13))
# known anomaly: UK spray Nov-2026 units = 1221 (others 10-33k)
M[('喷枪','UK')]['u26'][10]=None
def fy(d,k):
    """FY2026 estimate: sum of valid 2026 months + missing months = 2025 same month * (sum valid26 / sum 2025 same months)"""
    a=d[k+'26'];b=d[k+'25'].copy() if False else d[k.replace('26','25')]
