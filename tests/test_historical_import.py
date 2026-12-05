import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
SPEC = importlib.util.spec_from_file_location('historical_import', ROOT / 'automation/import_public.py')
pub = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pub)


def report():
    return dict(schema_version='1.0.0', mode='tournament', analysis='historical-exact-time-v1',
        models=[dict(name='<unsafe>|', status='complete', complete_events=3, expected_events=3,
            metrics=dict(mean_iou=1, mean_relative_area_error=0, area_skill_vs_persistence=None, developmental_area_error=0))],
        run_metrics=[{}])


def test_local_and_cached(tmp_path):
    (tmp_path / 'docs/data').mkdir(parents=True)
    source = tmp_path / 'input.json'; source.write_text(json.dumps(report()))
    assert pub.import_historical(tmp_path, local=source)['state'] == 'local-preview'
    assert pub.import_historical(tmp_path)['state'] == 'cached'
    page = (tmp_path / 'docs/benchmark.md').read_text()
    assert '&lt;unsafe&gt;&#124;' in page and '| 1.000 |' in page
    assert '<unsafe>' not in page


def test_online_and_unavailable(tmp_path, monkeypatch):
    (tmp_path / 'docs/data').mkdir(parents=True)
    def fail(url): raise OSError('offline')
    monkeypatch.setattr(pub, 'fetch', fail)
    assert pub.import_historical(tmp_path, online=True)['state'] == 'unavailable'
    assert 'awaiting evidence' in (tmp_path / 'docs/benchmark.md').read_text()
    monkeypatch.setattr(pub, 'fetch', lambda url: report())
    assert pub.import_historical(tmp_path, online=True)['state'] == 'fresh'
    monkeypatch.setattr(pub, 'fetch', fail)
    assert pub.import_historical(tmp_path, online=True)['state'] == 'cached'


@pytest.mark.parametrize('kind', ['schema', 'demo', 'analysis', 'models', 'status', 'metrics'])
def test_bad_exports(tmp_path, kind):
    (tmp_path / 'docs/data').mkdir(parents=True)
    data = report()
    if kind == 'schema': data['schema_version'] = '0'
    elif kind == 'demo': data['mode'] = 'demo'
    elif kind == 'analysis': data['analysis'] = 'other'
    elif kind == 'models': data['models'] = None
    elif kind == 'status': data['models'][0]['status'] = 'ranked'
    else: data['models'][0]['metrics'] = None
    source = tmp_path / 'input.json'; source.write_text(json.dumps(data))
    with pytest.raises(ValueError): pub.import_historical(tmp_path, local=source)


@pytest.mark.parametrize('svg', ['<bad', '<svg/>',
    '<svg xmlns="http://www.w3.org/2000/svg"><script/></svg>',
    '<svg xmlns="http://www.w3.org/2000/svg" onload="alert(1)"/>',
    '<svg xmlns="http://www.w3.org/2000/svg"><path fill="url(https://example.invalid)"/></svg>'])
def test_unsafe_scaling_figures(svg):
    with pytest.raises(ValueError): pub.safe_plot(svg)


def test_scaling_figure_is_imported_without_refit(tmp_path):
    (tmp_path / 'assets').mkdir()
    data = json.loads((ROOT / 'docs/data/scores.json').read_text())
    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><path d="M0 0 L10 10"/></svg>'
    data['loglog_svg'] = svg
    pub.valid('scores', data)
    pub.render_scores(data, dict(source='https://example.invalid', state='cached', fetched_at=None), tmp_path)
    assert (tmp_path / 'assets/scaling-loglog.svg').read_text() == svg
    assert 'same analytics snapshot' in (tmp_path / 'leaderboard.md').read_text()
