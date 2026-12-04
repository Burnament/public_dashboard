"""Present public exports from analytics and admin; never refit model regressions."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
from html import escape
import json
import math
from pathlib import Path
import argparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {'scores': 'https://burnament.github.io/analytics/scores/report.json',
           'transparency': 'https://burnament.github.io/administration-/transparency/transparency.json'}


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
    elif not isinstance(data.get('repositories'), list): raise ValueError('Missing transparency repository records')
    return data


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
    state = 'Current at retrieval' if info['state'] == 'fresh' else 'Cached / publication pending'
    return f'**Data status:** {state}. Last successful fetch: {stamp}.\n\n[Authoritative source]({info["source"]}) · [Snapshot provenance](data/provenance.json).\n'


def render_scores(report, info, docs):
    fmt = lambda v: '—' if v is None else f'{v:.4f}'
    lines = ['# The scaling leaderboard', '',
        'One shared geometric question, tested across different fire models.', '', banner(info), '',
        'All regressions pass through the origin: **log(P/P₀) = σ log(A/A₀)**, with',
        '**intercept exactly zero**. Analytics calculates the estimates; this page',
        'presents its exported record without refitting.', '',
        'The proximity rank orders distance from **½**. It is not an accuracy ranking.',
        '**⅔** remains a visible alternative. A result near ½ describes the tested',
        'configuration, not a universal law or proof of missing physics.', '']
    ranked = [r for r in report['models'] if r['status'] == 'ranked']
    if not ranked:
        lines += ['!!! info "Awaiting verified model runs"',
            '    There are no eligible ranked model results in this snapshot. The evaluation',
            '    engine and known-shape controls are ready; synthetic examples are not entered',
            '    as real model scores. Empty cells mean no estimate, never zero.', '']
    lines += ['| Rank | Model documentation | Exponent σ | Event interval | Distance to ½ | Distance to ⅔ | Status |',
              '| ---: | --- | ---: | --- | ---: | ---: | --- |']
    for r in sorted(report['models'], key=lambda x: (x['half_proximity_rank'] is None, x['half_proximity_rank'] or 0, x['name'])):
        ci = '—' if not r.get('sigma_ci') else ' to '.join(fmt(v) for v in r['sigma_ci'])
        lines.append(f"| {r['half_proximity_rank'] or '—'} | [{escape(r['name'])}]({r['website']}) | {fmt(r.get('sigma'))} | {ci} | {fmt(r.get('distance_half'))} | {fmt(r.get('distance_two_thirds'))} | {r['status']} |")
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


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--refresh', action='store_true')
    args = parser.parse_args(); print(json.dumps(refresh(online=args.refresh), indent=2))
