import zipfile,re,xml.etree.ElementTree as ET
ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
def load(p):
    z=zipfile.ZipFile(p)
    ss=[''.join(t.text or '' for t in si.iter('{%s}t'%ns['m'])) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',ns)]
    rows={}
    for c in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).iter('{%s}c'%ns['m']):
        v=c.find('m:v',ns)
        if v is None: continue
        val=ss[int(v.text)] if c.get('t')=='s' else v.text
        ref=c.get('r');col=re.match(r'[A-Z]+',ref).group();r=int(ref[len(col):])
        rows.setdefault(r,{})[col]=val
    return rows
if __name__=='__main__':
    R=load('am1.xlsx')
    for r in range(1,13):
        print(r,R.get(r))
