import copy
import importlib.util
import json
from pathlib import Path
import pytest

ROOT=Path(__file__).parents[1]
spec=importlib.util.spec_from_file_location('site_hooks',ROOT/'automation/site_hooks.py');site=importlib.util.module_from_spec(spec);spec.loader.exec_module(site)


def test_crawlable_overview_preserves_unknowns_and_separate_boards():
    snap=site.snapshot(ROOT/'docs');html=site.overview(snap)
    assert 'Closest to ½' in html and 'Closest to ⅔' in html
    assert 'No ranked entries yet.' in html and 'data-panel="historical"' in html
    assert html.count('class="field-model"')==len(snap['data']['scores']['models'])
    assert 'Readiness, not ranking' in html and 'native / component smokes' in html


def test_ranked_results_escaped_and_upstream_ranks_preserved():
    rows=[dict(model_id='a',name='<img onerror=alert(1)>',rank=2,value=.2),dict(model_id='b',name='Second engine',rank=1,value=.1)]
    html=site.board('Title','Metric',rows,'rank','value')
    assert '<img' not in html and '&lt;img' in html
    assert html.index('Second engine')<html.index('&lt;img')
    rows[0]['value']=None
    assert '&lt;img' not in site.board('Title','Metric',rows,'rank','value')


@pytest.mark.parametrize('bad',['schema','analysis','mode','intercept','nan'])
def test_bad_export_rejected(bad):
    data=copy.deepcopy(site.snapshot(ROOT/'docs')['data']['scores'])
    if bad=='schema':data['schema_version']='unknown'
    elif bad=='analysis':data['analysis']='different'
    elif bad=='mode':data['mode']='demo'
    elif bad=='intercept':data['intercept']=1
    else:data['models'][0]['sigma']=float('nan')
    with pytest.raises(ValueError):site.validate('scores',data)


def test_malformed_figure_not_rendered():
    snap=site.snapshot(ROOT/'docs');snap['data']['scores']['loglog_svg']='<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>'
    with pytest.raises(ValueError):site.overview(snap)
