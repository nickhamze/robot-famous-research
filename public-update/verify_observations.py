"""Check the captured public article against its two records without any network requests."""
from pathlib import Path
import json,hashlib,re
root=Path(__file__).parent
def checked(name):
    record=json.loads((root/(name+'.json')).read_text())
    raw=(root/(name+'.html')).read_bytes()
    if record['status']!=200 or record['redirects_followed'] or hashlib.sha256(raw).hexdigest()!=record['article_sha256']:
        raise ValueError(name+' capture failed')
    if re.findall('<h[12].*?>(.*?)</h[12]>',raw.decode())!=record['headings']:
        raise ValueError(name+' heading mismatch')
    return record
a,b=map(checked,['before','after'])
if (a['url']!=b['url'] or a['headers']['x-spacefast-version']==b['headers']['x-spacefast-version']
    or a['article_sha256']==b['article_sha256'] or a['headings']==b['headings']):
    raise ValueError('Did not observe a changed article across versions at one address')
print('Verified two distinct article captures at',a['url'])
