import csv,json,hashlib,sys
from decimal import Decimal as D
from pathlib import Path
from collections import defaultdict
if not __debug__: raise RuntimeError('Bruk standard Python')
base=Path(__file__).parent
files=['ssb.json','owid_energy.csv','owid_energy.codebook.csv','readme.md']
lock=base/'versjon.json'
hashes={f:hashlib.sha256((base/f).read_bytes()).hexdigest() for f in files}
if sys.argv[1:]==['--fest'] and not lock.exists():lock.write_text(json.dumps(hashes,indent=2))
assert hashes==json.loads(lock.read_text())
data=json.loads((base/'ssb.json').read_text())
assert data['id']==['ContentsCode','Tid']
idx,t=[data['dimension'][k]['category']['index'] for k in data['id']]
ssb={y:{k:data['value'][i*len(t)+j] for k,i in idx.items()} for y,j in t.items()}
rows=[]
with (base/'owid_energy.csv').open(encoding='utf8') as f:
 for x in csv.DictReader(f):
    if len(x['iso_code'])==3 and x['electricity_generation_twh']:
        rows.append(x)
assert len(set((x['iso_code'],x['year']) for x in rows))==len(rows)
fuels=['coal','gas','oil','fossil_fuels','hydro','solar','wind','nuclear','bioenergy','renewables','low_carbon','other_renewables_excluding_bioenergy']
rules=defaultdict(lambda:[0,0,0])
areas={}
nor=[]
with (base/'spor.jsonl').open('w',encoding='utf8') as trace:
 def check(key,kind,a,b,c,tol):
    z=rules[key]
    if None in (a,b,c):
        z[2]+=1
        return
    err=a+b-c if kind=='sum' else 100*a-b*c
    margin=D(tol)*(1 if kind=='sum' else b)
    bad=abs(err)>margin
    z[0]+=1
    z[1]+=bad
    area[1]+=1
    area[2]+=bad
    trace.write(json.dumps([iso,y,key,kind,str(a),str(b),str(c),tol,bad])+'\n')
 for x in rows:
    y=x['year']
    iso=x['iso_code']
    area=areas.setdefault(iso,[x['country'],0,0])
    def get(k):
        return D(x[k]) if x[k] else None
    def gen(f):return get(f+'_electricity_twh')
    p=get('electricity_generation_twh')
    check('Etterspørsel','sum',p,get('electricity_net_imports_twh'),get('electricity_demand_twh'),'.015')
    check('Produksjon','sum',gen('low_carbon'),gen('fossil_fuels'),p,'.015')
    check('Lavkarbon','sum',gen('nuclear'),gen('renewables'),gen('low_carbon'),'.015')
    if p>0:
        for fuel in fuels:
            check(fuel,'andel',gen(fuel),p,get(fuel+'_electricity_share_pct'),'.01')
    if iso=='NOR' and y in ssb and ssb[y]['ProdTotal']!=None:
        nor.append([int(y),ssb[y]['ProdTotal']/1000,float(p)])
 area=[None,0,0]
 iso='SSB'
 for y,x in ssb.items():
    rhs=None if None in (x['Bruttoforbruk'],x['Eksport']) else x['Bruttoforbruk']+x['Eksport']
    check('SSB brutto','sum',x['ProdTotal'],x['Import'],rhs,'2')
out=dict(rows=len(rows),years=[min(int(x['year']) for x in rows),max(int(x['year']) for x in rows)],areas=areas,rules=rules,nor=sorted(nor),hashes=hashes)
(base/'analyse.json').write_text(json.dumps(out,ensure_ascii=False),encoding='utf8')
print(len(rows),len(areas),out['years'],list(map(sum,zip(*rules.values()))),rules,nor[-3:])
