"""Portable conditional DC screen. No component names or reference numbers in the rules."""
from pathlib import Path
import math,json,csv,re,itertools,sys
from collections import defaultdict,Counter
BASE=Path(__file__).resolve().parent
P=json.loads((BASE/'policy.json').read_text())
CAT=list(csv.DictReader(open(BASE/'catalog.csv')))
def save(path,rows):
    if not rows:path.write_text('');return
    with open(path,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def val(s):
    s=re.sub(r'^(\d+),(\d{1,2})(?=[KkRrMm]?$)',r'\1.\2',s)
    s=s.upper().replace('Ω','').replace('OHMS','').replace('OHM','').split(' ')[0]
    m=re.fullmatch(r'(\d+(?:\.\d+)?)([KRM]?)(\d*)',s)
    if not m:return None
    return float(m[1]+('.'+m[3] if m[3] else ''))*{'R':1,'':1,'K':1e3,'M':1e6}[m[2]]
def rail(s):
    return {'+3.3V':3.3,'3.3V':3.3,'+3V3':3.3,'3V3':3.3,'+5V':5,'5V':5,'+1V8':1.8,'+1.8V':1.8,'GND':0}.get(s.upper())
def graph(a):
    nets=defaultdict(list)
    for r,b in a.items():
        for pin,(n,name) in b['pins'].items():nets[n].append((r,pin,name))
    return nets
def identify(a,g,r):
    b=a[r]; ends=[n for n,_ in b['pins'].values()]
    if len(ends)!=2 or len(set(ends))!=2:return None
    rails=[n for n in ends if rail(n)!=None]
    if len(rails)!=1:return None
    v=rail(rails[0]);sig=next(n for n in ends if n not in rails)
    links=[x for x in g[sig] if x[0]!=r]
    if not links or sig.startswith('unconnected-'):return None
    if len(links)==1:
        q,pin,fn=links[0];peer=a[q];names=peer['pins']
        if v==0 and re.match(r'CC[12](?:_|$)',fn.upper()) and ('USB' in str(peer).upper() or any('VBUS' in k for n,k in names.values())):return 'CC',3.3,sig
        if v and q.startswith(('D','LED')) and ('LED' in str(peer['package']).upper() or 'LED' in peer['value'].upper()) and fn.split('_')[0]=='A' and any(rail(n)==0 and k.split('_')[0]=='K' for n,k in names.values()):return 'LED',v,sig
        if v and q.startswith('SW') and len(names)>=4:return 'switch',v,sig
    # Only static pull hypotheses. Unknown drive modes and timing remain outside this model.
    if all(re.fullmatch(r'(U|IC|J|P|CN)\d+',q) or a[q]['package'].startswith(('PinHeader_','PinSocket_')) for q,_,_ in links) and any(q.startswith(('IC','U')) for q,_,_ in links):
        if any(re.search(r'(?:VCC|VDD|GND|VSS|VREF|^CC[12]|VBUS)',fn.upper()) for _,_,fn in links):return None
        if v or {rail(n) for q,_,_ in links if q.startswith(('U','IC')) for n,_ in a[q]['pins'].values() if rail(n)}=={3.3}:return 'pull',v or 3.3,sig
    return None
def bounds(role,v,reserve,p=P):
    f=p['reserve_fraction'] if reserve else 0
    v1,v2=v*(1-p['rail_error']),v*(1+p['rail_error'])
    if role=='LED':
        d1,d2=v1-p['led_V'][1],v2-p['led_V'][0]
        l,h=p['led_mA'];guard=f*(h-l)
        return 1000*d2/(h-guard),1000*d1/(l+guard),d1,d2
    if role=='CC':
        l,h=p['cc_ohm'];guard=(h-l)*f
        return l+guard,h-guard,0,v2
    return 1000*v2/(p[role+'_drive_mA']*(1-f)),p[role+'_drop_V']*(1-f)/p[role+'_leak_A'],0,v2
def check(role,v,x,tol,power,guard,p=P):
    if not all(math.isfinite(y) for y in (x,tol,power)) or x<=0 or not 0<=tol<.9 or power<=0:raise ValueError('invalid candidate')
    t=tol+(p['extra_resistance_fraction'] if guard else 0)
    lo=x*(1-t);hi=x*(1+t)
    l,h,d1,d2=bounds(role,v,guard,p)
    l=max(l,1000*d2*d2/(power*p['power_fraction']))
    # Independently recompute outputs and compare against the inverse interval.
    f=p['reserve_fraction'] if guard else 0
    checks={'power_mW':power*p['power_fraction']-1000*d2*d2/lo}
    if role=='LED':
        a,b=p['led_mA'];checks.update(min_mA=1000*d1/hi-a-f*(b-a),max_mA=b-f*(b-a)-1000*d2/lo)
    elif role=='CC':checks.update(low_ohm=lo-l,high_ohm=h-hi)
    else:checks.update(drive_mA=p[role+'_drive_mA']*(1-f)-1000*d2/lo,drop_V=p[role+'_drop_V']*(1-f)-hi*p[role+'_leak_A'])
    passed=all(z>=-1e-10 for z in checks.values())
    assert passed==(lo>=l-1e-8 and hi<=h+1e-8)
    return passed,dict(min_actual=lo,max_actual=hi,required_min=l,required_max=h,margin_ohm=min(lo-l,h-hi),margins=json.dumps({k:round(z,8) for k,z in checks.items()}))
def boot(a,g):
    pairs=[]
    for sw,b in a.items():
        if not sw.startswith('SW') or len(b['pins'])!=2:continue
        for top,low in itertools.permutations([n for n,_ in b['pins'].values()]):
            if not any('QSPI_SS' in fn for _,_,fn in g[top]):continue
            def find(n,v):return [q for q,_,_ in g[n] if re.fullmatch('R[0-9]+',q) and any(rail(m)==v for m,_ in a[q]['pins'].values())]
            u,d=find(top,3.3),find(low,0)
            if len(u)==len(d)==1:pairs.append((u[0],d[0]))
    return pairs
def run(folder):
    folder=Path(folder)
    a=json.loads((folder/'assembly.json').read_text());pads=json.loads((folder/'pads.json').read_text());g=graph(a)
    fit={r for r in a if r in pads and {(k,n)for k,x,y,n in pads[r]}=={(k,n) for k,(n,fn) in a[r]['pins'].items()} and len(pads[r])>0}
    rows=[];summary=[];pairs=boot(a,g)
    for r,b in a.items():
        case=re.search(r'R_(0402|0603|0805)_',b['package'])
        x=val(b['value']) if re.fullmatch(r'R[0-9]+',r) else None
        row=dict(ref=r,value=b['value'],original=b['mpn'],pcb_match=r in fit,role='unmodeled',net='',V='',baseline='unknown',raw=0,guarded=0,changed_value=0)
        summary.append(row)
        if not x or not case or r not in fit:continue
        if any(r in pair for pair in pairs):row['role']='boot pair';continue
        z=identify(a,g,r)
        if not z:continue
        role,v,sig=z;row.update(role=role,net=sig,V=v)
        pool=[c for c in CAT if c['case']==case[1]]
        if not pool:continue
        # Reference is a hypothetical 1% incumbent, never a claim about the fitted BOM.
        refpass=check(role,v,x,.01,min(float(c['mW']) for c in pool),True)[0]
        row['baseline']='trial OK' if refpass else 'reconcile'
        for c in pool:
            if b['mpn'] and b['mpn'].replace(' ','')==c['mpn']:continue
            y=float(c['ohm']);args=role,v,y,float(c['tolerance_pct'])/100,float(c['mW'])
            raw=check(*args,False)[0];ok,data=check(*args,True)
            assert not ok or raw
            rows.append(dict(ref=r,role=role,net=sig,V=v,original_ohm=x,candidate=c['mpn'],nominal_ohm=y,raw=raw,guarded=ok,baseline_ok=refpass,**data))
            row['raw']+=raw;row['guarded']+=ok;row['changed_value']+=bool(ok and x!=y)
    joint=[]
    for up,dn in pairs:
        if not {up,dn}<=fit:continue
        def candidates(r):
            return [c for c in CAT if 'R_'+c['case']+'_' in a[r]['package'] and c['mpn']!=a[r]['mpn']]
        for u,d in itertools.product(candidates(up),candidates(dn)):
            def evaluate(guard):
                def ends(c):
                    t=float(c['tolerance_pct'])/100+(P['extra_resistance_fraction'] if guard else 0)
                    return [float(c['ohm'])*(1+i*t) for i in (-1,1)]
                points=[]
                for v,ru,rd,weak,current,pressed in itertools.product([3.135,3.465],ends(u),ends(d),[0,50000,80000],[0,1e-5],[0,1]):
                    gu=1/ru+(1/weak if weak else 0);gd=pressed/(rd+.1)
                    pin=(v*gu-current)/(gu+gd)
                    res=P['boot_reserve'] if guard else 0
                    points.append((P['boot_low']-res)*v-pin if pressed else pin-(P['boot_high']+res)*v)
                # Bound current if the strap is driven high with the button closed, or low against the pull-up.
                for c in (u,d):
                    rmin=min(ends(c)); power=1000*3.465**2/rmin
                    points.append(.004*(.95 if guard else 1)*rmin-3.465)
                    points.append(math.sqrt(float(c["mW"])*.0005*rmin)-3.465)
                return min(points)
            joint.append(dict(upper=up,lower=dn,upper_code=u['mpn'],lower_code=d['mpn'],raw_margin_V=evaluate(False),guarded_margin_V=evaluate(True)))
    save(folder/'ledger.csv',summary);save(folder/'trials.csv',rows);save(folder/'joint.csv',joint)
    print(folder,len(a),len(fit),Counter(r['role'] for r in summary),len(rows),sum(r['raw'] for r in rows),sum(r['guarded'] for r in rows),len(joint))
if __name__=='__main__':run(sys.argv[1])
