"""Present public exports from analytics and admin; never refit model regressions."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
from html import escape
import json
import math
from pathlib import Path
import argparse
import xml.etree.ElementTree as ET
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {'scores': 'https://burnament.github.io/analytics/scores/report.json',
           'transparency': 'https://burnament.github.io/administration-/transparency/transparency.json'}

HISTORICAL_SOURCE = 'https://burnament.github.io/analytics/scores/historical.json'


def import_historical(root=ROOT, online=False, local=None):
    """Import a separate scorecard; unavailable upstream never becomes zero skill."""
    docs = Path(root) / 'docs'
    path = docs / 'data/historical.json'
    provenance_path = docs / 'data/historical-provenance.json'
    previous = json.loads(provenance_path.read_text()) if provenance_path.exists() else {}
    value = json.loads(path.read_text()) if path.exists() else None
    info = dict(source=HISTORICAL_SOURCE, state='cached' if value else 'unavailable',
                fetched_at=previous.get('fetched_at'), error=None)
    def validate(data):
        json.dumps(data, allow_nan=False)
        if (data.get('schema_version') != '1.0.0' or data.get('mode') != 'tournament'
                or data.get('analysis') != 'historical-exact-time-v1' or not isinstance(data.get('models'), list)
                or not isinstance(data.get('run_metrics'), list)):
            raise ValueError('Invalid historical analytics export')
        for row in data['models']:
            if row['status'] not in ('complete', 'incomplete') or not isinstance(row['metrics'], dict):
                raise ValueError('Invalid historical model record')
            for key in ['mean_iou', 'mean_relative_area_error', 'area_skill_vs_persistence', 'developmental_area_error']:
                value = row['metrics'][key]
                if value is not None and (type(value) not in (int, float) or not math.isfinite(value)):
                    raise ValueError('Invalid historical metric')
            if (not isinstance(row['name'], str) or type(row['complete_events']) is not int
                    or type(row['expected_events']) is not int or not 0 <= row['complete_events'] <= row['expected_events']):
                raise ValueError('Invalid historical coverage')
        return data
    if local:
        value = validate(json.loads(Path(local).read_text()))
        info.update(state='local-preview', fetched_at=None)
    elif online:
        try:
            value = validate(fetch(HISTORICAL_SOURCE))
            info.update(state='fresh', fetched_at=datetime.now(timezone.utc).isoformat())
        except (OSError, ValueError, KeyError, TypeError) as exc:
            info['error'] = str(exc)
    if value is not None:
        validate(value)
        content = json.dumps(value, indent=2, allow_nan=False) + '\n'
        path.write_text(content)
        info['sha256'] = hashlib.sha256(content.encode()).hexdigest()
    provenance_path.write_text(json.dumps(info, indent=2) + '\n')
    render_historical(value, info, docs)
    return info


def render_historical(report, info, docs):
    lines = ['# Beyond the final perimeter', '',
        'Compare geometry, historical growth and developmental shape as separate capabilities.', '',
        '<div class="benchmark-cards" markdown="1">', '',
        '<div markdown="1">', '', '### 01 · Scaling', '',
        '**½ versus ⅔.** The primary benchmark tests perimeter against area in anchored log coordinates. '
        '[Explore scaling scores](leaderboard.md).', '',
        '</div>', '', '<div markdown="1">', '', '### 02 · Historical skill', '',
        '**Right place, right time.** Exact dated footprints test spatial overlap, burned area and growth against observations and persistence.', '',
        '</div>', '', '<div markdown="1">', '', '### 03 · Development', '',
        '**How growth unfolds.** A normalized cumulative-area diagnostic compares developmental allocation. Learned embedding tests remain planned.', '',
        '</div>', '', '</div>', '',
        f'**Historical data status:** {info["state"]}. '
        '[Source](https://burnament.github.io/analytics/scores/historical.json) · '
        '[Import provenance](data/historical-provenance.json).', '']
    if not report or not report['run_metrics']:
        lines += ['!!! info "Historical evaluation is awaiting evidence"',
                  '    No accepted historical model predictions are available in this snapshot. '
                  'Software controls are not model results.', '']
    lines += ['| Model | Complete events | IoU ↑ | Relative area error ↓ | Skill vs persistence ↑ | Development error ↓ | Status |',
              '| --- | ---: | ---: | ---: | ---: | ---: | --- |']
    fmt = lambda x: '—' if x is None else f'{x:.3f}'
    for row in (report or {}).get('models', []):
        m = row['metrics']
        name = escape(row['name']).replace('|', '&#124;')
        lines.append(f'| {name} | {row["complete_events"]}/{row["expected_events"]} | {fmt(m["mean_iou"])} | {fmt(m["mean_relative_area_error"])} | {fmt(m["area_skill_vs_persistence"])} | {fmt(m["developmental_area_error"])} | {row["status"]} |')
    lines += ['', '## What the numbers mean', '',
        'IoU is footprint intersection divided by union: 1 is exact overlap. Relative '
        'area error is zero for exact area. Positive persistence skill beats holding '
        'the observed cutoff footprint fixed; negative skill is worse. Undefined '
        'metrics stay blank. Event intervals and increment errors are in the '
        '[downloadable record](data/historical.json). Incomplete models are descriptive.', '',
        'Observed-weather hindcasts use retrospective forcing; forecast-weather runs '
        'still require an information-availability audit before operational claims. '
        'No temporal gaps are filled. Normalized development uses each fire’s final '
        'area and is retrospective, never a forecast input.', '',
        '## Improvement without a single winner', '',
        'Compare engine versions on identical events, inputs and observation rules. '
        'Scaling behavior, historical skill, coverage and computational cost answer '
        'different questions. There is no combined quality rank.', '',
        '[Benchmark design and research sources](https://burnament.github.io/analytics/benchmark/){ .md-button }',
        '[Data curation inventory](https://burnament.github.io/administration-/data-curation/){ .md-button }', '']
    (docs / 'benchmark.md').write_text('\n'.join(lines))


def fetch(url):
    with urlopen(Request(url, headers={'User-Agent': 'Burnament-public-dashboard/1.0'}), timeout=30) as r:
        return json.load(r)


def valid(kind, data):
    json.dumps(data, allow_nan=False)
    if data.get('schema_version') != '1.0.0': raise ValueError('Unknown upstream schema')
    if kind == 'scores':
        if data.get('mode') != 'tournament' or data.get('intercept') != 0 or data.get('analysis') != 'anchored-log-ols-through-origin':
            raise ValueError('Not an origin-constrained tournament score export')
        if not isinstance(data.get('models'), list): raise ValueError('Missing model score table')
        for row in data['models']:
            if row['status'] == 'ranked' and (not isinstance(row.get('sigma'), (int, float)) or row.get('half_proximity_rank') is None):
                raise ValueError('Ranked row lacks a score')
        if 'loglog_svg' in data:
            safe_plot(data['loglog_svg'])
    elif not isinstance(data.get('repositories'), list): raise ValueError('Missing transparency repository records')
    return data


def safe_plot(svg):
    """Allow only inert chart primitives from the same analytics JSON snapshot."""
    try:
        root = ET.fromstring(svg)
    except (ET.ParseError, TypeError) as exc:
        raise ValueError('Malformed analytics figure') from exc
    tags = {'svg', 'g', 'rect', 'path', 'text', 'polyline', 'title', 'desc'}
    attrs = {'viewBox', 'role', 'aria-labelledby', 'id', 'width', 'height', 'fill',
             'font-family', 'font-size', 'd', 'stroke', 'stroke-width', 'stroke-dasharray',
             'x', 'y', 'text-anchor', 'transform', 'points', 'opacity'}
    if root.tag != '{http://www.w3.org/2000/svg}svg':
        raise ValueError('Analytics figure must be SVG')
    for node in root.iter():
        if node.tag.removeprefix('{http://www.w3.org/2000/svg}') not in tags or not set(node.attrib) <= attrs:
            raise ValueError('Unsafe analytics figure element or attribute')
        if any('url(' in v.lower() for v in node.attrib.values()):
            raise ValueError('External references are not allowed in analytics figures')
    return svg


def refresh(root=ROOT, online=False):
    root = Path(root); docs = root / 'docs'; data_dir = docs / 'data'; data_dir.mkdir(exist_ok=True)
    provenance_path = data_dir / 'provenance.json'
    previous = json.loads(provenance_path.read_text()) if provenance_path.exists() else {}
    values, provenance = {}, {}
    for kind, url in SOURCES.items():
        path = data_dir / (kind + '.json')
        cached = json.loads(path.read_text()) if path.exists() else None
        info = dict(source=url, state='cached' if cached else 'unavailable', fetched_at=previous.get(kind, {}).get('fetched_at'), error=None)
        value = cached
        if online:
            try:
                value = valid(kind, fetch(url)); info.update(state='fresh', fetched_at=datetime.now(timezone.utc).isoformat())
            except (OSError, ValueError, KeyError, TypeError) as exc:
                info['error'] = str(exc)
        if value is None: raise ValueError('No usable upstream or bootstrap snapshot for ' + kind)
        valid(kind, value)
        content = json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n'
        info['sha256'] = hashlib.sha256(content.encode()).hexdigest()
        path.write_text(content)
        values[kind], provenance[kind] = value, info
    provenance_path.write_text(json.dumps(provenance, indent=2) + '\n')
    render_scores(values['scores'], provenance['scores'], docs)
    render_transparency(values['transparency'], provenance['transparency'], docs)
    return provenance


def banner(info):
    stamp = info['fetched_at'] or 'not yet fetched from the published source'
    state = ('Local preview / publication pending' if info['state'] == 'local-preview' else
             'Current at retrieval' if info['state'] == 'fresh' else 'Cached / publication pending')
    return f'**Data status:** {state}. Last successful fetch: {stamp}.\n\n[Authoritative source]({info["source"]}) · [Snapshot provenance](data/provenance.json).\n'


def render_scores(report, info, docs):
    fmt = lambda v: '—' if v is None else f'{v:.4f}'
    lines = ['# The scaling leaderboards', '',
        'One shared geometric question, tested across different fire models.', '', banner(info), '',
        'All regressions pass through the origin: **log(P/P₀) = σ log(A/A₀)**, with',
        '**intercept exactly zero**. Analytics calculates the estimates; this page',
        'presents its exported record without refitting.', '',
        'Separate boards rank closeness to **½** and **⅔**, with the smallest distance first.',
        'Both use the same exponent estimates and eligibility rules. These are proximity',
        'rankings, not accuracy rankings or proof of a universal exponent.', '']
    ranked = [r for r in report['models'] if r['status'] == 'ranked']
    if not ranked:
        lines += ['!!! info "Awaiting verified model runs"',
            '    There are no eligible ranked model results in this snapshot. The evaluation',
            '    engine and known-shape controls are ready; synthetic examples are not entered',
            '    as real model scores. Empty cells mean no estimate, never zero.', '']
    for label, rank, distance in [('½', 'half_proximity_rank', 'distance_half'),
                                   ('⅔', 'two_thirds_proximity_rank', 'distance_two_thirds')]:
        lines += [f'## Closest to {label}', '',
                  f'Ranked by **|σ − {label}|**.', '',
                  f'| Rank | Model documentation | Exponent σ | Event interval | Distance to {label} | Status |',
                  '| ---: | --- | ---: | --- | ---: | --- |']
        for r in sorted(report['models'], key=lambda x: (x.get(rank) is None, x.get(rank) or 0, x['name'])):
            ci = '—' if not r.get('sigma_ci') else ' to '.join(fmt(v) for v in r['sigma_ci'])
            name = escape(r['name']).replace('|', '&#124;')
            lines.append(f"| {r.get(rank) or '—'} | [{name}]({r['website']}) | {fmt(r.get('sigma'))} | {ci} | {fmt(r.get(distance))} | {r['status']} |")
        lines.append('')
    if report.get('loglog_svg'):
        (docs / 'assets/scaling-loglog.svg').write_text(safe_plot(report['loglog_svg']))
        lines += ['', '## Perimeter against area', '',
                  '![Anchored log-log trajectories with ½ and ⅔ reference slopes](assets/scaling-loglog.svg)', '',
                  'This figure comes from the same analytics snapshot as both tables. '
                  'An empty record shows reference lines only; no traces are invented.', '']
    lines += ['', '## Read the result, not just the rank', '',
        'Intervals resample whole independent events, preserving nested stochastic',
        'replicates. A model must complete the entire scheduled campaign to rank.',
        'Analytics also reports chronological conditional perimeter-prediction errors',
        'for free, ½ and ⅔ slopes, exclusions, anchors and paired comparisons.',
        'Interval overlap with a reference is not an equivalence test. These geometric',
        'scores do not establish forecast accuracy, fireline dynamics or metabolism.', '',
        '[Full scoring method](https://burnament.github.io/analytics/scoring/){ .md-button }',
        '[Technical evaluation record](https://burnament.github.io/analytics/leaderboard/){ .md-button }', '',
        '[Download this score snapshot](data/scores.json). [Explore all models](gallery.md).', '']
    (docs / 'leaderboard.md').write_text('\n'.join(lines))


def render_transparency(snapshot, info, docs):
    repos = snapshot['repositories']; entries = [(r, e) for r in repos for e in r['entries']]
    lines = ['# AI, in the open', '',
        'A dated account of where AI contributed, what changed, and what was checked.', '', banner(info), '',
        f'**{len(entries)} recorded activities** across **{len(repos)} repository records**.', '',
        ('This bundled preview reflects local working-tree files, not published GitHub activity.' if snapshot.get('source') == 'local-preview' else 'Source records were collected from public GitHub commits.'), '',
        'Administration extracts structured public prompt logs into this evolving record.',
        'Summaries are sanitized descriptions, not raw private transcripts. Logs begin at',
        'protocol adoption: gaps in earlier history mean unknown use. Model identity and',
        'resource consumption remain unknown when not recorded. Activity counts are not',
        'measurements of productivity, scientific validity or causal benefit.', '']
    for filename, svg in snapshot.get('charts', {}).items():
        if filename in ['categories.svg', 'activity.svg', 'validation.svg'] and svg.startswith('<svg') and '<script' not in svg:
            (docs / 'assets' / ('ai-' + filename)).write_text(svg)
            lines += [f'![Recorded AI activity: {filename.split(".")[0]}.](assets/ai-{filename})', '']
    lines += ['## Recorded uses and effects', '']
    if not entries: lines += ['No published activity records have been imported yet. This is not a claim of no AI use.', '']
    for r, e in sorted(entries, key=lambda pair: (pair[1]['timestamp'], pair[0]['repository']), reverse=True):
        clean = lambda value: escape(str(value)).replace('\n', ' ')
        lines += [f"### {clean(e['timestamp'])} · {clean(r['repository'])}", '',
                  f"**Request summary:** {clean(e['prompt_summary'])}", '',
                  f"**Recorded effect:** {clean(e['output_summary'])}", '',
                  f"**Validation:** {clean(e['validation']['status'])} · {clean(e['validation']['summary'])}", '',
                  f"**Agent:** {clean(e['agent'])} · **Model:** {clean(e['model'] or 'not recorded')} · **Human review:** {clean(e['human_review'])}.", '']
    lines += ['## Inspect the source record', '',
        '[Operational transparency statement](https://burnament.github.io/administration-/transparency/)', '',
        '[Download the imported records and source hashes](data/transparency.json) · [How agents contribute](agents.md).', '',
        'The source contains collection gaps, pinned Git commits, file hashes, validation',
        'claims and observed workflow states. Human review is tracked separately from',
        'automated checks. AI artwork is labeled illustrative and is not model evidence.', '']
    (docs / 'transparency.md').write_text('\n'.join(lines))


EFFICIENCY_SOURCE = 'https://burnament.github.io/analytics/scores/efficiency.json'


def import_efficiency(root=ROOT,online=False,local=None):
    docs=Path(root)/'docs';path=docs/'data/efficiency.json';provenance=docs/'data/efficiency-provenance.json'
    previous=json.loads(provenance.read_text()) if provenance.exists() else {}
    value=json.loads(path.read_text()) if path.exists() else None
    info=dict(source=EFFICIENCY_SOURCE,state='cached' if value else 'unavailable',fetched_at=previous.get('fetched_at'),error=None)
    def validate(data):
        json.dumps(data,allow_nan=False)
        if data.get('schema_version')!='1.0.0' or data.get('analysis')!='efficiency-v1' or data.get('mode')!='tournament' or not isinstance(data.get('models'),list):
            raise ValueError('Invalid efficiency export')
        for row in data['models']:
            if not isinstance(row['metrics'],dict) or not isinstance(row['ranks'],dict):raise ValueError('Missing efficiency metric/rank record')
        return data
    if local:value=validate(json.loads(Path(local).read_text()));info.update(state='local-preview',fetched_at=None)
    elif online:
        try:value=validate(fetch(EFFICIENCY_SOURCE));info.update(state='fresh',fetched_at=datetime.now(timezone.utc).isoformat())
        except (OSError,ValueError,KeyError,TypeError) as exc:info['error']=str(exc)
    if value is not None:
        validate(value);content=json.dumps(value,indent=2,allow_nan=False)+'\n';path.write_text(content)
        info['sha256']=hashlib.sha256(content.encode()).hexdigest()
    provenance.write_text(json.dumps(info,indent=2)+'\n')
    render_efficiency(value,info,docs)
    return info


def render_efficiency(report,info,docs):
    lines=['# Simple, fast and good', '',
        'A useful model earns its complexity. Compare predictive skill alongside the '
        'parameters, compute and input data needed for the same task.', '',
        f'**Data status:** {info["state"]}. [Analytics source]({EFFICIENCY_SOURCE}) · '
        '[Import provenance](data/efficiency-provenance.json).', '',
        'Separate boards reward smaller effective parameter inventories, faster measured '
        'execution and lower data requirements. These are configuration-level results; '
        'a familiar engine name does not imply a fixed cost.', '']
    rows=(report or {}).get('models',[])
    if not any(any(v is not None for v in row['ranks'].values()) for row in rows):
        lines += ['!!! info "Awaiting comparable, reviewed runs"',
            '    No eligible efficiency ranking is available. Missing counts, unmeasured '
            'costs and unavailable engines remain unknown. Native smoke tests do not enter '
            'the benchmark boards.', '']
    boards=[('Fewer active parameters','active_scalar_count','Effective scalar dimensions ↓'),
        ('Fewer calibrated or learned parameters','calibrated_scalar_count','Fitted scalar dimensions ↓'),
        ('Less compute','cpu_seconds','CPU seconds ↓'),('Faster turnaround','wall_seconds','Wall seconds ↓'),
        ('Fewer datasets','logical_dataset_count','Logical source/version count ↓'),
        ('Less staged input data','staged_input_bytes','Input bytes ↓'),
        ('Inference gained per compute','skill_per_cpu_hour','Persistence-relative skill per CPU-hour ↑'),
        ('Inference gained per data','skill_per_gib','Persistence-relative skill per staged-input GiB ↑')]
    fmt=lambda v:'—' if v is None else f'{v:.4g}'
    for title,field,label in boards:
        lines += [f'## {title}', '',f'| Rank | Model | {label} | Accepted accounting runs |','| ---: | --- | ---: | ---: |']
        visible=[r for r in rows if r['metrics'].get(field) is not None]
        if not visible:lines.append('| — | Awaiting reviewed runs | — | — |')
        for row in sorted(visible,key=lambda r:(r['ranks'].get(field) is None,r['ranks'].get(field) or 0,r['name'])):
            name=escape(row['name']).replace('|','&#124;')
            lines.append(f'| {row["ranks"].get(field) or "—"} | {name} | {fmt(row["metrics"].get(field))} | {row["valid_runs"]}/{row["expected_runs"]} |')
        lines.append('')
    lines += ['## The efficiency frontier', '',
        'A configuration is on the Pareto frontier when no evaluated alternative has '
        'at least as much historical skill with no more active parameters, CPU time and '
        'staged input bytes, and is strictly better on at least one dimension. This '
        'rewards simple, fast, accurate configurations without inventing one universal '
        'exchange rate between skill and cost.', '',
        '| Model | On the frontier? | Historical skill vs persistence |','| --- | --- | ---: |']
    for row in rows:
        flag='—' if row['pareto_efficient'] is None else 'Yes' if row['pareto_efficient'] else 'No'
        lines.append(f'| {escape(row["name"])} | {flag} | {fmt(row["metrics"].get("skill"))} |')
    native=(report or {}).get('native_readiness',[])
    if native:
        lines += ['', '## Native setup tracker — unranked', '',
            'These are different smoke workloads, not comparable benchmark entries. Declared '
            'parameter subsets do not establish total complexity.', '',
            '| Model | Setup | Smoke CPU seconds | Declared scalars | Logical input bundles |',
            '| --- | --- | ---: | ---: | ---: |']
        for row in native:
            measured=row.get('measurement') or {}
            lines.append(f'| {escape(row["model_id"])} | {escape(row["status"])} | {fmt(measured.get("cpu_seconds"))} | {fmt(measured.get("declared_scalar_count"))} | {fmt(measured.get("logical_dataset_count"))} |')
    lines += ['', '## Read the costs correctly', '',
        'Only complete matched event/replicate sets, reviewed inventories and compatible '
        'hardware receive ranks. Declared-only parameter lists cannot earn a simplicity '
        'rank. File tiles are grouped into logical datasets; staged input bytes are '
        'distinct from network bytes. Compute here is inference-only: preparation, '
        'calibration/training, GPU and remote-node costs require separate accounting.', '',
        'The ROI columns are **predictive skill yield**, not financial return. Skill '
        'is area-error improvement relative to persistence, so negative yields remain '
        'negative. Zero or unknown denominators stay undefined. Dollar yield is only '
        'available in the export when a real compute-dollar cost is recorded. A tiny '
        'idealized smoke case cannot be compared with a historical landscape run.', '',
        '[Full accounting policy](https://burnament.github.io/analytics/efficiency/){ .md-button }',
        '[Download all run costs, ranks and provenance](data/efficiency.json)', '']
    (docs/'efficiency.md').write_text('\n'.join(lines))


EXTREMES_SOURCE = 'https://burnament.github.io/analytics/scores/extremes.json'


def import_extremes(root=ROOT,online=False,local=None):
    docs=Path(root)/'docs';path=docs/'data/extremes.json';prov=docs/'data/extremes-provenance.json'
    previous=json.loads(prov.read_text()) if prov.exists() else {}
    value=json.loads(path.read_text()) if path.exists() else None
    info=dict(source=EXTREMES_SOURCE,state='cached' if value else 'unavailable',fetched_at=previous.get('fetched_at'),error=None)
    def validate(v):
        json.dumps(v,allow_nan=False)
        if v.get('schema_version')!='1.0.0' or v.get('analysis')!='extremes-v1' or set(v.get('boards',{}))!={'largest','fastest'}:raise ValueError('Invalid stress-test export')
        return v
    if local:value=validate(json.loads(Path(local).read_text()));info.update(state='local-preview',fetched_at=None)
    elif online:
        try:value=validate(fetch(EXTREMES_SOURCE));info.update(state='fresh',fetched_at=datetime.now(timezone.utc).isoformat())
        except (OSError,ValueError,KeyError,TypeError) as exc:info['error']=str(exc)
    if value is not None:
        validate(value);content=json.dumps(value,indent=2,allow_nan=False)+'\n';path.write_text(content);info['sha256']=hashlib.sha256(content.encode()).hexdigest()
    prov.write_text(json.dumps(info,indent=2)+'\n')
    lines=['# How far can the models go?', '',
        'Two independent simulation challenges: the largest newly burned footprint '
        'and the fastest bulk expansion. Scenarios may represent anywhere on Earth.', '',
        f'**Data status:** {info["state"]}. [Source]({EXTREMES_SOURCE}) · [Import provenance](data/extremes-provenance.json).', '',
        '!!! info "Simulation capability, separate from prediction"',
        '    An extreme simulated result can reflect scenario choice or model error. '
        'These boards do not establish real-world risk or historical accuracy. '
        'Fixed horizons, ignition caps, reviewed scenarios and equal search/compute '
        'budgets are required before ranking.', '']
    for board,title,units in [('largest','Largest simulated fire','Newly burned area (km²)'),('fastest','Fastest simulated expansion','Equivalent-radius growth (m/s)')]:
        lines += [f'## {title}', '',f'| Rank | Model | {units} | Candidate |','| ---: | --- | ---: | --- |']
        rows=[r for r in (value or {}).get('boards',{}).get(board,[]) if r['rank'] is not None]
        if not rows:lines.append('| — | Awaiting accepted runs and locked rules | — | — |')
        for r in sorted(rows,key=lambda r:(r['rank'],r['model_id'])):
            score=r['value']/1e6 if board=='largest' else r['value']
            clean=lambda x:escape(str(x)).replace('|','&#124;').replace('\n',' ')
            lines.append(f'| {r["rank"]} | {clean(r["name"])} | {score:.5g} | {clean(r["candidate_id"])} |')
        lines.append('')
    lines += ['## What counts as fastest?', '',
        'The score is the largest increase in equivalent burned radius, '
        '`sqrt(area / pi)`, over a fixed interval. It is a bulk expansion measure, '
        'not the fastest local head-fire velocity. Largest excludes the time-zero '
        'burned footprint and uses a common simulation horizon.', '',
        '[Measurement and budgets](https://burnament.github.io/analytics/extremes/){ .md-button }',
        '[Official rules](https://burnament.github.io/administration-/tournament-rules/){ .md-button }',
        '[Download scores and provenance](data/extremes.json)', '']
    (docs/'extremes.md').write_text('\n'.join(lines))
    return info


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--refresh', action='store_true')
    args = parser.parse_args(); print(json.dumps(refresh(online=args.refresh), indent=2))
    print(json.dumps(import_historical(online=args.refresh), indent=2))
    print(json.dumps(import_efficiency(online=args.refresh), indent=2))
    print(json.dumps(import_extremes(online=args.refresh), indent=2))
