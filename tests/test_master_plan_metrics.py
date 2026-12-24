import base64
import csv
import gzip
import json
import re
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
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
    html_path.chmod(0o664)

    assert sync_master_plan_metrics(csv_path, html_path) is True
    updated = json.loads(gzip.decompress(base64.b64decode(PAYLOAD.search(html_path.read_text()).group(2))))
    assert updated['metrics'][0]['today'] == 34.4
    assert updated['other'] == {'keep': 1}
    assert sync_master_plan_metrics(csv_path, html_path) is False
    assert html_path.stat().st_mode & 0o777 == 0o664


def test_missing_payload_is_an_error_for_caller(tmp_path):
    from metrics import sync_master_plan_metrics

    html_path = tmp_path / 'map.html'
    original = '<html><body>Нет встроенного блока</body></html>'
    html_path.write_text(original, encoding='utf-8')
    csv_path = tmp_path / 'metrics.csv'
    csv_path.write_text('indicator,today\nЖилая площадь,34.4\n', encoding='utf-8-sig')

    with pytest.raises(ValueError, match='нет блока payload'):
        sync_master_plan_metrics(csv_path, html_path)
    assert html_path.read_text(encoding='utf-8') == original


def test_main_warns_and_draws_chart_when_payload_is_missing(tmp_path, monkeypatch):
    import metrics

    monkeypatch.setattr(metrics, 'REP', tmp_path)
    monkeypatch.setattr(metrics, 'rows', lambda: [{
        'group': 'group', 'indicator': 'indicator', 'unit': 'unit',
        'today': 1, 's1': 2, 's2': 3, 'tool': 'tool', 'goal': 'goal',
        'fmt': '{:.0f}', 'src': 'source',
    }])
    monkeypatch.setattr(metrics, 'ser_section', lambda rows: [])
    monkeypatch.setattr(metrics, 'sync_master_plan_metrics', lambda: (_ for _ in ()).throw(ValueError('нет блока payload')))
    calls = []
    monkeypatch.setattr(metrics, 'chart', lambda df: calls.append(df))

    with pytest.warns(RuntimeWarning, match='нет блока payload'):
        metrics.main()
    assert len(calls) == 1
    assert (tmp_path / 'metrics_scenarios.csv').exists()
    assert (tmp_path / 'metrics_scenarios.md').exists()


def test_failed_write_preserves_existing_map(tmp_path, monkeypatch):
    from metrics import sync_master_plan_metrics

    packed = base64.b64encode(gzip.compress(b'{"metrics": []}', mtime=0)).decode()
    html_path = tmp_path / 'map.html'
    original = f'<script id="payload" type="application/octet-stream">{packed}</script>'
    html_path.write_text(original, encoding='utf-8')
    csv_path = tmp_path / 'metrics.csv'
    csv_path.write_text('indicator,today\nЖилая площадь,34.4\n', encoding='utf-8-sig')
    import metrics

    class FailingStream:
        name = str(tmp_path / 'broken.tmp')

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def write(self, data):
            raise OSError('disk full')

    monkeypatch.setattr(metrics.tempfile, 'NamedTemporaryFile', lambda **kwargs: FailingStream())
    with pytest.raises(OSError, match='disk full'):
        sync_master_plan_metrics(csv_path, html_path)
    assert html_path.read_text(encoding='utf-8') == original
    assert not list(tmp_path.glob('*.tmp'))


def test_concurrent_syncs_use_independent_temp_files(tmp_path, monkeypatch):
    from metrics import sync_master_plan_metrics

    packed = base64.b64encode(gzip.compress(b'{"metrics": []}', mtime=0)).decode()
    html_path = tmp_path / 'map.html'
    html_path.write_text(f'<script id="payload" type="application/octet-stream">{packed}</script>', encoding='utf-8')
    csv_path = tmp_path / 'metrics.csv'
    csv_path.write_text('indicator,today\nЖилая площадь,34.4\n', encoding='utf-8-sig')
    barrier = threading.Barrier(2)
    replace = Path.replace

    def synchronized_replace(self, target):
        barrier.wait(timeout=5)
        return replace(self, target)

    monkeypatch.setattr(Path, 'replace', synchronized_replace)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: sync_master_plan_metrics(csv_path, html_path), range(2)))
    assert results == [True, True]
