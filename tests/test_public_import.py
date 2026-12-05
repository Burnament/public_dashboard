import copy
import importlib.util
import json
from pathlib import Path
import shutil

import pytest

ROOT = Path(__file__).parents[1]
SPEC = importlib.util.spec_from_file_location('public_import', ROOT / 'automation/import_public.py')
pub = importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(pub)


@pytest.fixture
def target(tmp_path):
    (tmp_path / 'docs/assets').mkdir(parents=True)
    shutil.copytree(ROOT / 'docs/data', tmp_path / 'docs/data')
    return tmp_path


def test_offline_import_preserves_scores_and_shows_cache(target):
    before = json.loads((target / 'docs/data/scores.json').read_text())
    result = pub.refresh(target)
    assert result['scores']['state'] == 'cached'
    assert json.loads((target / 'docs/data/scores.json').read_text()) == before
    assert 'Cached / publication pending' in (target / 'docs/leaderboard.md').read_text()
    assert 'no eligible ranked' in (target / 'docs/leaderboard.md').read_text()


def test_refresh_and_visible_fallback(target, monkeypatch):
    def fake(url):
        kind = 'scores' if '/analytics/' in url else 'transparency'
        return json.loads((target / f'docs/data/{kind}.json').read_text())
    monkeypatch.setattr(pub, 'fetch', fake)
    result = pub.refresh(target, online=True)
    assert result['scores']['state'] == 'fresh' and result['scores']['fetched_at']
    def fail(url): raise OSError('upstream unavailable')
    monkeypatch.setattr(pub, 'fetch', fail)
    result = pub.refresh(target, online=True)
    assert result['scores']['state'] == 'cached'
    assert result['scores']['error'] == 'upstream unavailable'
    assert 'Cached / publication pending' in (target / 'docs/leaderboard.md').read_text()


@pytest.mark.parametrize('kind', ['schema', 'demo', 'intercept', 'models', 'rank', 'transparency'])
def test_invalid_upstreams(target, kind):
    data = json.loads((target / 'docs/data/scores.json').read_text())
    source = 'scores'
    if kind == 'schema': data['schema_version'] = 'no'
    elif kind == 'demo': data['mode'] = 'demo'
    elif kind == 'intercept': data['intercept'] = 2
    elif kind == 'models': data['models'] = None
    elif kind == 'rank': data['models'][0]['status'] = 'ranked'
    else: source = 'transparency'; data = dict(schema_version='1.0.0', repositories=None)
    with pytest.raises(ValueError): pub.valid(source, data)


def test_no_cached_data_fails_loudly(tmp_path):
    (tmp_path / 'docs').mkdir()
    with pytest.raises(ValueError, match='No usable'): pub.refresh(tmp_path)


def test_ranked_presentation_and_escaping(target):
    data = json.loads((target / 'docs/data/scores.json').read_text())
    row = data['models'][0]
    row.update(status='ranked', sigma=0.51, sigma_ci=[0.49, 0.53], half_proximity_rank=1,
               two_thirds_proximity_rank=2, distance_half=0.01, distance_two_thirds=0.1567)
    pub.valid('scores', data)
    info = dict(state='fresh', fetched_at='2026-12-04T20:00:00Z', source='https://example.invalid')
    pub.render_scores(data, info, target / 'docs')
    assert '0.5100' in (target / 'docs/leaderboard.md').read_text()
    snapshot = json.loads((target / 'docs/data/transparency.json').read_text())
    if snapshot['repositories'] and snapshot['repositories'][0]['entries']:
        snapshot['repositories'][0]['entries'][0]['prompt_summary'] = '<script>bad()</script>'
        pub.render_transparency(snapshot, info, target / 'docs')
        assert '<script>' not in (target / 'docs/transparency.md').read_text()


def test_separate_reference_boards_use_exported_order(target):
    data = json.loads((target / 'docs/data/scores.json').read_text())
    a, b = data['models'][:2]
    a.update(name='Half model', status='ranked', sigma=0.5, half_proximity_rank=1, two_thirds_proximity_rank=2)
    b.update(name='Thirds model', status='ranked', sigma=2/3, half_proximity_rank=2, two_thirds_proximity_rank=1)
    pub.render_scores(data, dict(state='cached', fetched_at=None, source='https://example.invalid'), target / 'docs')
    page = (target / 'docs/leaderboard.md').read_text()
    half, thirds = page.split('## Closest to ½')[1].split('## Closest to ⅔')
    assert half.index('Half model') < half.index('Thirds model')
    assert thirds.index('Thirds model') < thirds.index('Half model')
