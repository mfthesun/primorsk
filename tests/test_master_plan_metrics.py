import base64
import csv
import gzip
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
PAYLOAD = re.compile(r'(<script id="payload" type="application/octet-stream">)(.*?)(</script>)', re.S)


def payload_metrics(html):
    match = PAYLOAD.search(html)
    assert match
    return json.loads(gzip.decompress(base64.b64decode(match.group(2).strip())))['metrics']


def test_embedded_metrics_match_current_csv():
    html = (ROOT / 'reports' / 'master_plan_new.html').read_text(encoding='utf-8')
    expected = list(csv.DictReader((ROOT / 'reports' / 'metrics_scenarios.csv').open(encoding='utf-8-sig')))
    actual = payload_metrics(html)
    assert len(actual) == len(expected)
    for got, want in zip(actual, expected):
        for key, value in want.items():
            if key in ('today', 's1', 's2'):
                assert got[key] == pytest.approx(float(value)) if value else got[key] is None
            else:
                assert got[key] == value


def test_sync_master_plan_metrics_is_repeatable(tmp_path):
    from metrics import sync_master_plan_metrics

    old = gzip.compress(json.dumps({'metrics': [{'indicator': 'old', 'today': 1}], 'other': {'keep': 1}}).encode(), mtime=0)
    html_path = tmp_path / 'map.html'
    html_path.write_text(PAYLOAD.sub(lambda m: m.group(1) + base64.b64encode(old).decode() + m.group(3), '<script id="payload" type="application/octet-stream"></script>'))
    csv_path = tmp_path / 'metrics.csv'
    csv_path.write_text('indicator,today\nЖилая площадь,34.4\n', encoding='utf-8-sig')

    assert sync_master_plan_metrics(csv_path, html_path) is True
    updated = json.loads(gzip.decompress(base64.b64decode(PAYLOAD.search(html_path.read_text()).group(2))))
    assert updated['metrics'][0]['today'] == 34.4
    assert updated['other'] == {'keep': 1}
    assert sync_master_plan_metrics(csv_path, html_path) is False
