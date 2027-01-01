import csv,json,hashlib,math
from decimal import Decimal
from pathlib import Path
from collections import defaultdict,Counter
from fractions import Fraction
root=Path(__file__).resolve().parent
def signatur(v):
    d=[x-v[0] for x in v]
    g=math.gcd(*d)
    if not g:return ()
    if next(x for x in d if x)<0:g=-g
    return tuple(x//g for x in d)
def match(a,b):
    j=next(i for i,x in enumerate(a) if x!=a[0])
    m=Fraction(b[j]-b[0],a[j]-a[0])
    c=b[0]-m*a[0]
    assert all(m*x+c==y for x,y in zip(a,b))
    return str(m),str(c/10**18)
def scan(series,years=8):
    seen=defaultdict(list)
    found=[]
    total=0
    for (land,k),s in sorted(series.items()):
        for start in sorted(s):
            v=tuple(s.get(start+i) for i in range(years))
            if None in v or len(set(v))<6:continue
            total+=1
            for rev,w in [(False,v),(True,v[::-1])]:
                for l,f,y,u in seen.get(signatur(w),[]):
                    if (l,f)==(land,k) and start-y<years:continue
                    m,b=match(u,w)
                    found.append([l,f,y,land,k,start,rev,m,b])
            seen[signatur(v)].append((land,k,start,v))
    return total,found
def main():
    path=root/'owid_energy.csv'
    assert hashlib.sha256(path.read_bytes()).hexdigest()==json.loads((root/'versjon.json').read_text())['owid_energy.csv']
    series=defaultdict(dict)
    with path.open(encoding='utf8') as h:
        reader=csv.DictReader(h)
        fields=[k for k in reader.fieldnames if k.endswith(('_twh','_share_pct')) and 'electricity' in k]
        for row in reader:
            iso=row['iso_code']
            if len(iso)!=3 or not row['electricity_generation_twh']:continue
            for k in fields:
                if row[k]:
                    v=Decimal(row[k])*10**18
                    assert v==int(v)
                    series[iso,k][int(row['year'])]=int(v)
    total,found=scan(series)
    cross=[p for p in found if p[0]!=p[3]]
    rev=sum(p[6] for p in found)
    inv=sum(p[7].startswith('-') for p in found)
    # Separate tester med konstruerte kopier og avvik
    seed=(2,7,13,5,9,18,6,0)
    for m,b,revtest in [(1,0,False),(1,0,True),(-1,20,False),(396,2,True)]:
        v=[m*x+b for x in seed]
        if revtest:v.reverse()
        pair={('A','x'):dict(enumerate(seed)),('B','x'):dict(enumerate(v))}
        assert scan(pair)[1][0][6:8]==[revtest,str(m)]
        pair['B','x'][3]+=1
        assert not scan(pair)[1]
    same=[p for p in cross if p[1]==p[4]]
    long_n,long=scan(series,10)
    longer=[p for p in long if p[0]!=p[3] and p[1]==p[4]]
    for p in same:
        for j in range(8):
            a=series[p[0],p[1]][p[2]+j]
            b=series[p[3],p[4]][p[5]+(7-j if p[6] else j)]
            assert Fraction(p[7])*a+Fraction(p[8])*10**18==b
    out=dict(fields=fields,total=total,pairs=len(found),cross=len(cross),reversed=rev,inverted=inv,results=found,same=same,longer=longer,long_n=long_n)
    print('same',len(same),'long',long_n,len(longer),longer[:1])
    (root/'treff.json').write_text(json.dumps(out),encoding='utf8')
    print(total,len(found),len(cross),rev,inv,found[:1],cross[:2])
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Kontroll krever aktiv assert')
    main()

