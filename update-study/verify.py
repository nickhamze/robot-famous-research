#!/usr/bin/env python3
"""Verify this public capture bundle offline, using Python standard library only."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIELDS = ['type','utc','ms','start','duration_ms','status','url','redirected','marker','version','cache','age','etag','article_sha256','observed']

def main():
    events = json.loads((ROOT / 'events.json').read_text())
    assert [e['type'] for e in events] == ['browser-ready','before','promotion-start','promotion-ack','after','second','end'], 'Event order changed'
    assert all(a['ms'] <= b['ms'] and a['utc'] <= b['utc'] for a,b in zip(events,events[1:])), 'Timestamps are not ordered'
    by = {e['type']: e for e in events}
    visits = [by[x] for x in ('before','after','second')]
    assert len({e['url'] for e in visits}) == 1, 'URLs differ'
    for e in visits:
        raw = (ROOT / (e['type'] + '.html')).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == e['article_sha256'], 'Article digest mismatch: ' + e['type']
        assert e['status'] == 200 and e['redirected'] is False, 'Status/redirect check failed'
        assert e['start'] <= e['ms'], 'Negative request duration'
        # Capture marker used browser visibility; this independent check confirms saved text.
        assert ('Update check · Revision B' in raw.decode('utf-8')) == e['marker'], 'Saved marker mismatch'
    assert by['before']['article_sha256'] == by['after']['article_sha256'], 'Initial post-ack article changed'
    assert by['second']['article_sha256'] != by['before']['article_sha256'], 'Second article did not change'
    assert by['before']['version'] == by['after']['version'] != by['second']['version'], 'Version sequence changed'
    assert by['end']['observed'] is True, 'Capture did not finish successfully'
    with (ROOT / 'observations.csv').open(newline='') as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == FIELDS, 'CSV columns changed'
        rows = list(reader)
    assert len(rows) == len(events), 'CSV row count mismatch'
    for e,row in zip(events,rows):
        expected = dict(e)
        if 'start' in e: expected['duration_ms'] = e['ms'] - e['start']
        assert row == {k: str(expected[k]) if k in expected else '' for k in FIELDS}, 'CSV/event mismatch'
    print(json.dumps({'result':'PASS','article_hashes_verified':3,'events_verified':len(events),
      'promotion_command_elapsed_ms':by['promotion-ack']['ms']-by['promotion-start']['ms'],
      'old_article_observed_after_ack_ms':by['after']['ms']-by['promotion-ack']['ms'],
      'new_article_observed_after_ack_ms':by['second']['ms']-by['promotion-ack']['ms'],
      'visit_durations_ms':{e['type']:e['ms']-e['start'] for e in visits}},indent=2))

if __name__ == '__main__':
    main()
