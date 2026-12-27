#!/usr/bin/env python3
"""Public deployment acceptance checks. Python 3.10+, standard library only."""
import argparse
import datetime as dt
import hashlib
import ipaddress
import json
import socket
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

VERSION = '1.0.0'
HEADERS = ('content-type', 'cache-control', 'age', 'etag', 'last-modified', 'date',
           'expires', 'vary', 'x-cache', 'x-cache-status', 'cf-cache-status',
           'x-spacefast-version', 'x-vercel-cache', 'x-vercel-id', 'x-deployment-id', 'x-version', 'server')
MAX_BYTES = 4 * 1024 * 1024

class CheckError(Exception):
    pass

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def public_url(url):
    p = urllib.parse.urlsplit(url)
    if p.scheme != 'https' or not p.hostname or p.username or p.password or p.query or p.fragment:
        raise CheckError('Use a public HTTPS URL without credentials, query, or fragment.')
    if p.port not in (None, 443):
        raise CheckError('Only the standard HTTPS port is accepted.')
    try:
        addresses = socket.getaddrinfo(p.hostname, 443, type=socket.SOCK_STREAM)
    except OSError:
        raise CheckError('Hostname did not resolve.') from None
    if not addresses or any(not ipaddress.ip_address(a[4][0]).is_global for a in addresses):
        raise CheckError('Hostname must resolve only to public IP addresses.')
    return url

def capture(url, expected, status=200, timeout=20, local_test=False):
    if not expected.strip():
        raise CheckError('Expected text must be nonempty.')
    if not local_test:
        public_url(url)
    started = dt.datetime.now(dt.timezone.utc)
    # Disable environment proxies: never pass configured proxy credentials to a host.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    request = urllib.request.Request(url, headers={'User-Agent': 'deployment-acceptance/' + VERSION,
                                                  'Accept': 'text/html', 'Accept-Encoding': 'identity'})
    try:
        try:
            response = opener.open(request, timeout=timeout)
        except urllib.error.HTTPError as exc:
            response = exc
        with response:
            code = response.status
            if 300 <= code < 400:
                raise CheckError('Redirect rejected (HTTP %s).' % code)
            if code != status:
                raise CheckError('Expected HTTP %s; received %s.' % (status, code))
            if response.geturl() != url:
                raise CheckError('Response URL changed.')
            body = response.read(MAX_BYTES + 1)
            if len(body) > MAX_BYTES:
                raise CheckError('Response exceeded 4 MiB limit.')
            charset = response.headers.get_content_charset() or 'utf-8'
            try:
                text = body.decode(charset)
            except (UnicodeError, LookupError):
                raise CheckError('Response could not be decoded.') from None
            if expected not in text:
                raise CheckError('Expected text was absent.')
            headers = {k: response.headers[k] for k in HEADERS if k in response.headers}
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise CheckError('Request failed (%s).' % type(exc).__name__) from None
    return {'schema': 1, 'tool_version': VERSION, 'url': url, 'status': code,
            'expected_text': expected, 'sha256': hashlib.sha256(body).hexdigest(),
            'bytes': len(body), 'started_utc': started.isoformat(),
            'finished_utc': dt.datetime.now(dt.timezone.utc).isoformat(), 'headers': headers}

def compare(before, after):
    if before.get('schema') != 1:
        raise CheckError('Unsupported baseline schema.')
    if before.get('url') != after['url']:
        raise CheckError('Before and after must use the exact same URL.')
    if before.get('expected_text') == after['expected_text']:
        raise CheckError('Use distinct expected text for the two revisions.')
    if before.get('sha256') == after['sha256']:
        raise CheckError('Response body has not changed.')
    if before.get('finished_utc', '') >= after['started_utc']:
        raise CheckError('Baseline must predate the after check.')
    return {'result': 'PASS', 'before': before, 'after': after,
            'header_changes': {k: {'before': before.get('headers', {}).get(k), 'after': after['headers'].get(k)}
                               for k in HEADERS if before.get('headers', {}).get(k) != after['headers'].get(k)}}

def self_test():
    import http.server
    import threading
    import tempfile
    root = Path(__file__).parent / 'fixtures'
    class Handler(http.server.BaseHTTPRequestHandler):
        revision = 1
        def do_GET(self):
            if self.path == '/redirect':
                self.send_response(302); self.send_header('Location', '/'); self.end_headers(); return
            self.send_response(404 if self.path == '/missing' else 200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('X-Version', str(self.revision))
            self.end_headers()
            self.wfile.write((root / ('revision-%s' % self.revision) / 'index.html').read_bytes())
        def log_message(self, *args):
            pass
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
    url = 'http://127.0.0.1:%s/' % server.server_port
    checks = []
    def reject(label, fn):
        try: fn()
        except CheckError: checks.append(label); return
        raise AssertionError('Negative test did not fail: ' + label)
    try:
        before = capture(url, 'REVISION-ONE-79', local_test=True)
        Handler.revision = 2
        after = capture(url, 'REVISION-TWO-79', local_test=True)
        assert compare(before, after)['result'] == 'PASS'
        checks.append('two revisions at same URL')
        reject('missing expected text', lambda: capture(url, 'ABSENT', local_test=True))
        reject('wrong status', lambda: capture(url+'missing', 'REVISION-TWO-79', local_test=True))
        reject('redirect', lambda: capture(url+'redirect', 'REVISION-TWO-79', local_test=True))
        reject('changed URL', lambda: compare(before, dict(after, url=url+'other')))
        reject('unchanged body', lambda: compare(before, dict(after, sha256=before['sha256'])))
        reject('same expected marker', lambda: compare(before, dict(after, expected_text=before['expected_text'])))
        reject('HTTP live target', lambda: public_url(url))
        reject('private HTTPS target', lambda: public_url('https://127.0.0.1/'))
        reject('credential URL', lambda: public_url('https://user:password@example.com/'))
        reject('query URL', lambda: public_url('https://example.com/?token=example'))
        reject('empty expected text', lambda: capture(url, '', local_test=True))
        print(json.dumps({'result': 'PASS', 'checks': checks}, indent=2))
    finally:
        server.shutdown(); server.server_close(); thread.join()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('self-test', help='Offline local HTTP test; no public requests')
    for name in ('before', 'after'):
        p = sub.add_parser(name)
        p.add_argument('--url', required=True)
        p.add_argument('--expect', required=True, help='Public, nonsecret exact revision text')
        p.add_argument('--status', type=int, default=200)
        p.add_argument('--timeout', type=float, default=20)
        p.add_argument('--out', required=True, type=Path)
        if name == 'after': p.add_argument('--baseline', required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.command == 'self-test': self_test(); return 0
        if not 100 <= args.status <= 599 or not 0 < args.timeout <= 120:
            raise CheckError('Status must be 100–599 and timeout 0–120 seconds.')
        if args.out.exists(): raise CheckError('Output exists; choose a new evidence filename.')
        before = None
        if args.command == 'after':
            before = json.loads(args.baseline.read_text())
            if not isinstance(before, dict): raise CheckError('Baseline must be a JSON object.')
            if before.get('url') != args.url: raise CheckError('Before and after must use the exact same URL.')
        result = capture(args.url, args.expect, args.status, args.timeout)
        if before is not None: result = compare(before, result)
        with args.out.open('x') as f: json.dump(result, f, indent=2); f.write('\n')
        print('PASS: evidence written to %s' % args.out)
        return 0
    except (CheckError, ValueError, OSError) as exc:
        print('FAIL: %s' % exc, file=sys.stderr); return 1

if __name__ == '__main__':
    sys.exit(main())
