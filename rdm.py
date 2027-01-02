import zipfile,re,xml.etree.ElementTree as ET
ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
def sheets(p):
    z=zipfile.ZipFile(p)
    ss=[''.join(t.text or '' for t in si.iter(ns+'t')) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(ns+'si')]
    wb=z.read('xl/workbook.xml').decode();rels=z.read('xl/_rels/workbook.xml.rels').decode()
    rid={m.group(1):m.group(2) for m in re.finditer(r'<Relationship Id="([^"]+)"[^>]*Target="([^"]+)"',rels)}
    rid.update({m.group(2):m.group(1) for m in re.finditer(r'<Relationship [^>]*Target="([^"]+)"[^>]*Id="([^"]+)"',rels)})
    out={}
    for m in re.finditer(r'<sheet name="([^"]*)"[^>]*r:id="([^"]+)"',wb):
        rows={}
        for c in ET.fromstring(z.read('xl/'+rid[m.group(2)])).iter(ns+'c'):
            v=c.find(ns+'v')
            if v is None:
                t=c.find(ns+'is')
                if t is None:continue
                val=''.join(x.text or '' for x in t.iter(ns+'t'))
            else: val=ss[int(v.text)] if c.get('t')=='s' else v.text
            ref=c.get('r');col=re.match(r'[A-Z]+',ref).group();rows.setdefault(int(ref[len(col):]),{})[col]=val
        out[m.group(1)]=rows
    return out
