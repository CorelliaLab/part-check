"""Reduce KiCad export and placement data to a portable benchmark fixture."""
import sys,json,xml.etree.ElementTree as ET
from pathlib import Path
x=ET.parse(sys.argv[1])
placements={} if len(sys.argv)<3 else {a[0]:a[2] for line in Path(sys.argv[2]).read_text().splitlines() if (a:=line.split()) and a[0][0]!='#' and len(a)==7}
parts={};labels={}
for c in x.findall('.//comp'):
    ref=c.get('ref')
    def field(k):return c.findtext("fields/field[@name='%s']"%k,'')
    parts[ref]=dict(value=c.findtext('value'),mpn=field('MPN'),package=c.findtext('footprint','').split(':')[-1],placement=placements.get(ref),pins={})
    if field('MPN_ALT'):labels[ref]=field('MPN_ALT').strip()
for net in x.findall('.//net'):
    for node in net:
        parts[node.get('ref')]['pins'][node.get('pin')]=[net.get('name'),node.get('pinfunction','')]
for name,data in [('assembly',parts),('listed',labels)]:
    Path(name+'.json').write_text(json.dumps(data,indent=1))
print(len(parts),len(labels),sum(p['placement'] is not None for p in parts.values()))
