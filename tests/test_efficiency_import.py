import importlib.util
import json
from pathlib import Path
import pytest
ROOT=Path(__file__).parents[1]
SPEC=importlib.util.spec_from_file_location('efficiency_public',ROOT/'automation/import_public.py')
p=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(p)


def report():
    return dict(schema_version='1.0.0',analysis='efficiency-v1',mode='tournament',models=[dict(name='<example>',model_id='a',valid_runs=6,expected_runs=6,metrics=dict(active_scalar_count=2,cpu_seconds=10,skill=.5,skill_per_cpu_hour=180),ranks=dict(active_scalar_count=1,cpu_seconds=1,skill_per_cpu_hour=1),pareto_efficient=True)])


def test_local_import_and_visible_cache(tmp_path):
    (tmp_path/'docs/data').mkdir(parents=True);f=tmp_path/'input.json';f.write_text(json.dumps(report()))
    assert p.import_efficiency(tmp_path,local=f)['state']=='local-preview'
    assert p.import_efficiency(tmp_path)['state']=='cached'
    text=(tmp_path/'docs/efficiency.md').read_text()
    assert '&lt;example&gt;' in text and '<example>' not in text
    assert '180' in text and 'Awaiting reviewed runs' in text


def test_online_and_failure_fallback(tmp_path,monkeypatch):
    (tmp_path/'docs/data').mkdir(parents=True)
    def fail(url):raise OSError('offline')
    monkeypatch.setattr(p,'fetch',fail)
    assert p.import_efficiency(tmp_path,online=True)['state']=='unavailable'
    monkeypatch.setattr(p,'fetch',lambda url:report())
    assert p.import_efficiency(tmp_path,online=True)['state']=='fresh'
    monkeypatch.setattr(p,'fetch',fail)
    assert p.import_efficiency(tmp_path,online=True)['state']=='cached'


@pytest.mark.parametrize('kind',['schema','demo','analysis','models','metrics'])
def test_invalid_export(tmp_path,kind):
    (tmp_path/'docs/data').mkdir(parents=True);r=report()
    if kind=='schema':r['schema_version']='0'
    elif kind=='demo':r['mode']='demo'
    elif kind=='analysis':r['analysis']='other'
    elif kind=='models':r['models']=None
    else:r['models'][0]['metrics']=None
    f=tmp_path/'input.json';f.write_text(json.dumps(r))
    with pytest.raises(ValueError):p.import_efficiency(tmp_path,local=f)
