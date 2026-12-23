"""Run with Python 3.9+ in this directory. Optional argument: original outer ZIP."""
import csv, hashlib, io, sys, zipfile
from pathlib import Path
from decimal import Decimal as D
from itertools import product
from datetime import datetime

districts = dict(zip("jung seo dong yeongdo busanjin dongnae nam buk haeundae saha geumjeong gangseo yeonje suyeong sasang gijang".split(),
                     "중구 서구 동구 영도구 부산진구 동래구 남구 북구 해운대구 사하구 금정구 강서구 연제구 수영구 사상구 기장군".split()))
fields = {"visitors":"방문자 수", "spending":"지역 관광소비액(백만원)"}
def check(ok, msg):
    if not ok:
        raise ValueError(msg)
def write(name, rows):
    with open(name,'w',encoding='utf-8',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(rows)

def read(path):
    manifest=[['export','provider_csv','sha256_zip','sha256_csv']]
    values={}
    with zipfile.ZipFile(path) as outer:
        names=[n for n in outer.namelist() if n.endswith('.zip') and '__MACOSX' not in n]
        check(len(names)==128, 'Expected 128 ZIP exports')
        for d,y,k in product(districts,range(2022,2026),fields):
            name=f'direct_datalab/foreign_{k}/{d}_foreign_{k}_{y}.zip'
            check(names.count(name)==1,name)
            data=outer.read(name)
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                file,=z.namelist()
                date=datetime.strptime(file[:14],'%Y%m%d%H%M%S')
                check(date.strftime('%Y%m%d')=='20261109',file)
                check(('외국인 방문자수' if k=='visitors' else '외국인 관광소비') in file,file)
                raw=z.read(file)
            manifest.append([name,file,hashlib.sha256(data).hexdigest(),hashlib.sha256(raw).hexdigest()])
            rows=csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
            check(sorted(rows.fieldnames)==sorted(['지역','기준년월일',fields[k]]),file)
            for row in rows:
                ym=row['기준년월일']
                key=(d,ym,k)
                check(row['지역'].removeprefix('부산광역시 ')==districts[d],key)
                check(ym in {f'{y}{m:02}' for m in range(1,13)} and key not in values,key)
                val=D(row[fields[k]].replace(',',''))
                check(val.is_finite() and val>=0,key)
                values[key]=val
    check(len(values)==1536,'Incomplete series')
    return values,manifest

def main():
    a,manifest=read(sys.argv[1] if len(sys.argv)>1 else 'exports.zip')
    write('manifest.csv',manifest)
    check(Path('manifest.csv').read_bytes()==Path(__file__).with_name('expected_manifest.csv').read_bytes(), 'Export filenames or SHA-256 differ from archived snapshot')
    months=[f'{y}{m:02}' for y in range(2022,2026) for m in range(1,13)]
    pairs=[(d,m,a[d,m,'visitors'],a[d,m,'spending']) for d,m in product(districts,months)]
    equal=[(d,m) for d,m,v,s in pairs if v==s]
    print('Paired months:',len(pairs),'Numeric coincidences:',equal)
    rows=[['district','month','visitor_activity','spending_million_KRW']]+pairs
    write('monthly.csv',rows)
    summary=[['district','visitor_activity','spending_million_KRW','activity_pct','spending_pct','relative_shortfall']]
    total=[sum(r[i] for r in pairs) for i in (2,3)]
    for d in districts:
        v,s=[sum(r[i] for r in pairs if r[0]==d) for i in (2,3)]
        vp,sp=v*100/total[0],s*100/total[1]
        summary.append([d,v,s,f'{vp:.8f}',f'{sp:.8f}',f'{max(0,1-sp/vp):.8f}'])
        if d in ('haeundae','seo'):
            print(summary[-1])
    write('shares.csv',summary)
    print('Totals',total)
    check(not equal, 'Inspect equal values in different units')
    check(hashlib.sha256(Path('monthly.csv').read_bytes()).hexdigest()=='ff4e9063324e86eecbbfa417bf853ad2c6175da40825cb18612ac0eb91d4ded7','Monthly mismatch')
    check(hashlib.sha256(Path('shares.csv').read_bytes()).hexdigest()=='2c0cacbd3674e1176dd0bb32fbb08eeec6841e4aef51d794c78ed4a87e9a963c','Shares mismatch')
    if len(sys.argv)>2:
        for k,field in fields.items():
            path=Path(sys.argv[2])/f'foreign_{k}_panel_2022_2025.csv'
            with path.open(encoding='utf-8-sig',newline='') as f:
                rows=list(csv.DictReader(f))
            b={(r['district_slug'],r['기준년월일'],k):D(r[field]) for r in rows}
            check(len(rows)==768 and b=={i:v for i,v in a.items() if i[2]==k},str(path))
            print(k,'768 raw values match processed panel')
    print('PASS')
if __name__=='__main__':
    main()
