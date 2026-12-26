#!/usr/bin/env python3
"""Verify the extracted public evidence bundle offline (Python 3 standard library)."""
from pathlib import Path
import hashlib,json,re
root=Path(__file__).resolve().parent
def check(ok,message):
    if not ok: raise SystemExit('FAIL: '+message)
def read(name): return json.loads((root/name).read_text())
expected={}
for line in (root/'SHA256SUMS').read_text().splitlines():
    digest,name=line.split('  ',1)
    check(name not in expected and not Path(name).is_absolute() and '..' not in Path(name).parts,'manifest path')
    expected[name]=digest
actual={str(p.relative_to(root)) for p in root.rglob('*') if p.is_file() and p.name!='SHA256SUMS'}
check(actual==set(expected),'exact file inventory')
for name,digest in expected.items():
    check(hashlib.sha256((root/name).read_bytes()).hexdigest()==digest,'hash '+name)
r=read('data/report.json'); c=read('data/case.json'); continuity=read('data/continuity.json')
check(len(r['providers'])==6,'six providers')
check(all(p['hosted_test_performed_for_report'] is False and all(v is None for v in p['measurements'].values()) for p in r['providers']),'unmeasured hosted runs')
assets=next(e['observations'] for e in r['local_evidence'] if e['type']=='controlled_local_browser')
check(len(assets)==5 and sum(a['works'] for a in assets)==2,'five asset cases / two working')
fallback=next(a for a in assets if a['id']=='missing-html-fallback')
check(not fallback['works'] and all(a['status']==200 and a['contentType']=='text/html' for a in fallback['asset_requests']),'HTML fallback evidence')
requests=c['stableUrlEvidence']
check(len(requests)==4 and len({x['url'] for x in requests})==1 and len({x['version'] for x in requests})==4 and all(x['status']==200 for x in requests),'stable URL records')
check(requests[0]['bytes']==3292 and requests[-1]['bytes']==3593 and requests[-1]['bytes']-requests[0]['bytes']==301,'response-byte arithmetic')
for obs in continuity['observations']:
    fragment=(root/('articles/v%s.html'%obs['release'])).read_bytes()
    check(hashlib.sha256(fragment).hexdigest()==obs['article_sha256'],'article digest')
    check(('<h1>'+obs['heading']+'</h1>').encode() in fragment and obs['http']==200,'heading and recorded status')
check((root/'articles/v72.html').read_bytes()==(root/'articles/v73.html').read_bytes(),'v72/v73 continuity')
check((root/'articles/v71.html').read_bytes()!=(root/'articles/v72.html').read_bytes(),'v71/v72 change')
print('PASS: file hashes, six provider records, five asset cases, stable-URL arithmetic and three article interiors. Historical HTTP claims are not independently verified.')
