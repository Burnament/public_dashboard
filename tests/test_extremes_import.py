import importlib.util
import json
from pathlib import Path
import pytest

ROOT=Path(__file__).parents[1]
spec=importlib.util.spec_from_file_location('public_extremes',ROOT/'automation/import_public.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)


def test_empty_and_ranked_boards(tmp_path):
    (tmp_path/'docs/data').mkdir(parents=True)
    value=dict(schema_version='1.0.0',analysis='extremes-v1',boards=dict(largest=[],fastest=[]))
    f=tmp_path/'scores.json';f.write_text(json.dumps(value));m.import_extremes(tmp_path,local=f)
    page=(tmp_path/'docs/extremes.md').read_text();assert page.count('Awaiting accepted runs')==2
    value['boards']['largest']=[dict(model_id='m',name='<script>|x',rank=1,value=2e6,candidate_id='c')]
    f.write_text(json.dumps(value));m.import_extremes(tmp_path,local=f)
    page=(tmp_path/'docs/extremes.md').read_text();assert '&lt;script&gt;&#124;x' in page and '| 2 | c |' in page
    info=m.import_extremes(tmp_path);assert info['state']=='cached'


def test_invalid_export_rejected(tmp_path):
    (tmp_path/'docs/data').mkdir(parents=True);f=tmp_path/'scores.json';f.write_text('{}')
    with pytest.raises(ValueError):m.import_extremes(tmp_path,local=f)
