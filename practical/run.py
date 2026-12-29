import csv,json,re,collections,os
from pathlib import Path
out=Path('practical/results');out.mkdir(exist_ok=True)
def read(f):return list(csv.DictReader(open(f)))
def index(f):return {x['ref']:x for x in read(f)}
urls=json.load(open('practical/links.json'))
urls['ERJ-2RKF1201X']='https://www.digikey.com/en/products/detail/panasonic-industry/ERJ-2RKF1201X/1746119'
urls.update({x['mpn']:x['url'] for x in read('budget/catalog.csv')})
def save(name,data):
 with open(out/(name+'.csv'),'w',newline='') as f:
  w=csv.DictWriter(f,data[0]);w.writeheader();w.writerows(data)
tt=index('full/positions.csv');review=index('levels/review.csv');guard=index('budget/tt/replay.csv');dis=index('budget/cold/disposition.csv')
new={'CL10A105KA8NNNC':'GRM188R61E105KA12D','CL21B106KOQNNNF':'GRM21BZ71C106KE15K','CC0402BRNPO9BN6R0':'GJM1555C1H6R0BB01D','RC0402FR-071K2L':'ERJ-2RKF1201X'}
extra={'C3':('GRM188R71H682KA01D','6.8 nF 0603. Confirm timing window with R16 and bias loss.'),'R16':('RC0603FR-071ML','1 Mohm 0603. Check leakage and time constant with C3.'),'C10':('','22 uF 0805 X5R requires 16 V and 10%. Listed alternate is 10 V and 20%. TDK C2012X5R1C226K125AC showed backorder.'),'R7':('','47k drawing conflicts with 46.4k original MPN. Resolve timing intent before selection.'),'J11':('','61300611121 is through-hole. PCB needs 6-way vertical SMT with pin 1 right.'),'J15':('','USB-C shell stakes, board cutout and contact coordinates need drawing overlay.'),'U3':('','Require 1.8 V, 600 mA class, EN pin 3, SOT-23-5. Verify dropout and output stability.'),'U4':('SN74CBTLV3257PWR','Verify bus switch select polarity, enable, resistance and timing.'),'U6':('','RP2040 QFN56. No confirmed pin, boot ROM and firmware compatible alternate.'),'X1':('ECS-2520SMV-200-FP-TR','20 MHz 2520. Verify enable pin, supply, jitter and logic levels.'),'Y1':('0132M4-12.000F08DTNLK','12 MHz 3225. Verify load including stray capacitance, ESR and startup.'),'C30':('GJM1555C1H6R0BB01D','6 pF ±0.1 pF. Check paired crystal load with C29 and Y1.')}
for r in ['U5','U7']: extra[r]=('GD25Q32ESIGR','32 Mbit SPI. Verify SOIC width, JEDEC ID, quad enable bit and firmware commands.')
cold={'100nF':('CC0805KRX7R9BB104','0805 50 V X7R 10%. Check minimum effective capacitance at operating bias.'),'1nF':('CC0805KRX7R9BB102','0805 50 V X7R 10%. Confirm tolerance and transient voltage.'),'10pF':('CC0805JRNPO9BN100','0805 C0G 5%. Verify load and parasitics.'),'74AHC1G14':('SN74AHC1G14DCKR','Check SC70 pad order and input thresholds.'),'74HC125':('SN74HC125DR','Confirm output enable polarity and input thresholds.'),'MCF5213-LQFP100':('MCF5213CAF80','Lifecycle warning. Confirm speed grade, flash image and availability.'),'MAX202':('MAX3232IDR','3.3 V net vs 4.5–5.5 V MAX202. Check fitted part, 16-pin map, pump capacitors and baud rate.'),'PCA82C251':('SN65HVD230DR','3.3 V net vs 4.5–5.5 V PCA82C251. Check Rs, Vref, standby, bus faults and availability.'),'LT1129_QPACK':('LT1129CQ-3.3#PBF','Verify tab and pin order, shutdown state, dropout, thermal limit and output ESR.'),'LED_RED':('LTST-C150KRKT','Red 1206. Verify polarity, forward voltage and brightness.'),'LED':('LTST-C150KRKT','Color unspecified. Red assumed. Confirm polarity, forward voltage and drive current.'),'XCR3256-TQ144':('','XCR3256XL-10TQ144C listed obsolete. Require bitstream, speed grade and I/O map.'),'SW_PUSH':('','Custom footprint. Need pad spacing, height and actuator travel.'),'SWITCH_INV':('','Verify pole map, actuator position and pad pitch.'),'BEAD':('','Missing impedance vs frequency, DCR and current rating.'),'10uH':('','1206 resistor footprint. Verify land pattern, saturation current and DCR.'),'BAT54':('','Two symbol pins vs three ANK pads. Resolve cathode, anode and unused lead.'),'DS1818':('','Missing reset threshold suffix. Confirm TO-92 pin order and reset delay.'),'3906':('','E1 B2 C3 symbol. Verify physical emitter and base locations on custom footprint.'),'8MHz':('','HC18 horizontal mount. Need load capacitance, ESR and clearance.'),'3,3':('','Confirm 3.3 ohm rail resistor power, inrush and lead spacing.'),'R':('','Resistance absent. Determine CAN termination and population option.'),'1N4004':('','DO-15 footprint. Check axial body, lead diameter, pitch and surge current.'),'FUSE':('','Missing hold current, interrupt rating, trip curve and pad dimensions.'),'JACK_2P':('','Need barrel dimensions, polarity and retention geometry.'),'CONN_2':('','Confirm terminal block wire gauge, current and 45 degree entry.'),'DB9':('','Confirm female connector flange, mounting offsets and shell pins.')}
rv={'4,7K':'4K7','4.7K':'4K7','4K7':'4K7','270':'270R','1K':'1K','20K':'20K','22':'22R','10K':'10K','1M':'1M','62':'62R'}
rows=[]
for b,name in [('tt','TinyTapeout'),('cold','ColdFire')]:
 a=json.load(open('budget/'+b+'/assembly.json'));ledger=index('budget/'+b+'/ledger.csv')
 for r,d in a.items():
  v,p,o=d['value'],d['package'],d['mpn'];m=re.fullmatch(r'PinHeader_(\d+)x(\d+)_P2.54mm_Vertical',p)
  origin='catalog';k='';s='REVIEW';src='';prior=''
  if b=='tt' and (r.startswith(('FID','JP','NT','MT','TP')) or r=='J4'):
   s='EXCLUDE';why='Count J16 and J18 separately instead of assembly parent.' if r=='J4' else 'Board feature or DNP'
  elif m:
   k='TSW-%d-07-G-%s'%(100+int(m[2]),'SD'[int(m[1])-1]);why='Verify post length, finish, mating clearance and fitted option.'
  elif b=='tt':
   if r in extra:k,why=extra[r]
   else:
    t=tt[r];why=review[r]['scope'];k=t['catalog_code'];origin='listed';src=t['source']
    if o in new:
     k=new[o];origin='catalog';src='';s='SCREEN'
     if r=='C29':why='6 pF ±0.1 pF. Check paired crystal load with C30 and Y1.'
     if r=='R15':why='1.2k 1%, 100 mW. Recheck LED current with final D1.'
    elif review[r]['tier']!='HOLD':
     s='SCREEN';prior=review[r]['tier']+' / '+guard[r]['guarded']
    if r in ['J16','J18']:why='Check 40-way header geometry against J4, placeholder pads are incomplete.'
    if r=='R19':why='Confirm GPIO drive and LED current limits.'
   if r=='C30':s='SCREEN'
  else:
   if v in rv or v=='0':
    k='RC0805FR-07'+rv[v]+'L' if v!='0' else 'RC0805JR-070RL';why='0805 1%, 125 mW. Confirm tolerance, dissipation and working voltage.' if v!='0' else 'Check jumper current and maximum link resistance.'
    if r in dis and dis[r]['result']=='HOLD':why=dis[r]['reasons'].replace('baseline outside assumed limits','Original value misses provisional '+dis[r]['role']+' limits. Verify budget').replace('connected supply discrepancy','Resolve 3.3 V transceiver supply mismatch')
   elif v.endswith('uF'):why='Missing voltage, ESR, ripple and polarity limits. Verify body and pad spacing.'
   else:k,why=cold[v]
  if s!='EXCLUDE':
   if not k:s='SEARCH'
   if ledger[r]['pcb_match']=='False':
    why='PCB and schematic pad/net sets differ. '+why
    if k:s='REVIEW'
  if k:src=src or urls[k];assert k!=o and src.startswith('http')
  rows.append(dict(board=name,ref=r,status=s,value=v,footprint=p,original=o,candidate=k,origin=origin if k else '',reason=why,prior_scope=prior,source=src,release='EXCLUDED' if s=='EXCLUDE' else 'BLOCKED'))
for name in ['TinyTapeout','ColdFire']:
 z=[x for x in rows if x['board']==name];save(name,z)
 print(name,collections.Counter((x['status'],x['origin']) for x in z),[x['ref'] for x in z if x['status']=='SEARCH'])
 print(collections.Counter((bool(x['original']),bool(x['candidate'])) for x in z if x['status']!='EXCLUDE'))
from bom_queue import group
save('Positions',rows)
g=group(rows)
save('Queue',g)
assert len(rows)==310 and len({(x['board'],x['ref']) for x in rows})==310 and sum(x['quantity'] for x in g)==292
print(len(g),'review groups')
