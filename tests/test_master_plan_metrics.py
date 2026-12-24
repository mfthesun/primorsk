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
    with (ROOT / 'reports' / 'metrics_scenarios.csv').open(encoding='utf-8-sig', newline='') as stream:
        expected = list(csv.DictReader(stream))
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


def test_missing_payload_warns_without_stopping_metrics(tmp_path):
    from metrics import sync_master_plan_metrics

    html_path = tmp_path / 'map.html'
    original = '<html><body>Нет встроенного блока</body></html>'
    html_path.write_text(original, encoding='utf-8')
    csv_path = tmp_path / 'metrics.csv'
    csv_path.write_text('indicator,today\nЖилая площадь,34.4\n', encoding='utf-8-sig')

    with pytest.warns(RuntimeWarning, match='нет блока payload'):
        assert sync_master_plan_metrics(csv_path, html_path) is False
    assert html_path.read_text(encoding='utf-8') == original


def test_failed_write_preserves_existing_map(tmp_path, monkeypatch):
    from metrics import sync_master_plan_metrics

    packed = base64.b64encode(gzip.compress(b'{"metrics": []}', mtime=0)).decode()
    html_path = tmp_path / 'map.html'
    original = f'<script id="payload" type="application/octet-stream">{packed}</script>'
    html_path.write_text(original, encoding='utf-8')
    csv_path = tmp_path / 'metrics.csv'
    csv_path.write_text('indicator,today\nЖилая площадь,34.4\n', encoding='utf-8-sig')
    write_text = Path.write_text

    def fail_temp_write(self, *args, **kwargs):
        if self.name.endswith('.tmp'):
            raise OSError('disk full')
        return write_text(self, *args, **kwargs)

    monkeypatch.setattr(Path, 'write_text', fail_temp_write)
    with pytest.raises(OSError, match='disk full'):
        sync_master_plan_metrics(csv_path, html_path)
    assert html_path.read_text(encoding='utf-8') == original
