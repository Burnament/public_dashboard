"""Build a crawlable results desk from cached authoritative exports; never score runs."""
from datetime import datetime,timezone
from html import escape
import importlib.util
import json
from pathlib import Path

KINDS={'scores':'anchored-log-ols-through-origin','historical':'historical-exact-time-v1','efficiency':'efficiency-v1','extremes':'extremes-v1'}
SOURCES={k:'https://burnament.github.io/analytics/scores/'+('report' if k=='scores' else k)+'.json' for k in KINDS}


def validate(kind,value):
    if value.get('schema_version')!='1.0.0' or value.get('analysis')!=KINDS[kind]:raise ValueError('Unknown public result schema')
    json.dumps(value,allow_nan=False)
    if kind!='extremes' and (value.get('mode')!='tournament' or not isinstance(value.get('models'),list)):raise ValueError('Not tournament results')
    if kind=='scores' and value.get('intercept')!=0:raise ValueError('Invalid scaling intercept')
    if kind=='extremes' and set(value.get('boards',{}))!={'largest','fastest'}:raise ValueError('Missing capability boards')
    return value


def snapshot(docs):
    docs=Path(docs);data={k:validate(k,json.loads((docs/f'data/{k}.json').read_text())) for k in KINDS}
    provenance={}
    general=json.loads((docs/'data/provenance.json').read_text())
    for k in KINDS:
        file=docs/f'data/{k}-provenance.json'
        provenance[k]=json.loads(file.read_text()) if file.exists() else general.get(k,{})
    return dict(schema_version='1.0.0',generated_at=datetime.now(timezone.utc).isoformat(),sources=SOURCES,provenance=provenance,data=data)


def rank_rows(rows,rank,value):
    return sorted((r for r in rows if type(r.get(rank)) is int and r[rank]>0 and type(r.get(value)) in (int,float)),key=lambda r:(r[rank],r['model_id']))


def board(title,subtitle,rows,rank,value,unit=''):
    visible=rank_rows(rows,rank,value)
    items=''.join(f'<tr><td>{r[rank]}</td><th scope="row">{escape(r["name"])}</th><td>{r[value]:.4g}{unit}</td></tr>' for r in visible)
    if not items:items='<tr><td colspan="3" class="waiting-cell"><span class="waiting-rule"></span>No ranked entries yet.<small>Accepted results will appear here.</small></td></tr>'
    return f'<section class="result-card"><h3>{title}</h3><p class="metric-note">{subtitle}</p><table><thead><tr><th scope="col">Rank</th><th scope="col">Model</th><th scope="col">Score</th></tr></thead><tbody>{items}</tbody></table></section>'


def panels(data):
    s=data['scores'];e=data['efficiency'];x=data['extremes'];h=data['historical']
    scaling=board('Closest to ½','Distance to the smooth-shape reference ↓',s['models'],'half_proximity_rank','distance_half')+board('Closest to ⅔','Distance to the alternative reference ↓',s['models'],'two_thirds_proximity_rank','distance_two_thirds')
    # Historical export has metrics but no official rank. Display supplied values, not a new leaderboard.
    historical='<section class="result-card wide"><h3>Right place. Right time.</h3><p class="metric-note">Historical overlap and persistence-relative skill. No invented overall rank.</p><table><thead><tr><th>Model</th><th>Footprint IoU ↑</th><th>Skill vs persistence ↑</th></tr></thead><tbody>'
    eligible=[r for r in h['models'] if r['status']=='complete']
    for r in eligible:
        fmt=lambda v:'—' if v is None else f'{v:.4g}'
        historical+=f'<tr><th scope="row">{escape(r["name"])}</th><td>{fmt(r["metrics"]["mean_iou"])}</td><td>{fmt(r["metrics"]["area_skill_vs_persistence"])}</td></tr>'
    if not eligible:historical+='<tr><td colspan="3" class="waiting-cell"><span class="waiting-rule"></span>Awaiting complete historical entries.<small>Observed sequences and predictions will be compared on the same task.</small></td></tr>'
    historical+='</tbody></table></section>'
    def efficiency(field):return [dict(model_id=r['model_id'],name=r['name'],rank=r['ranks'].get(field),value=r['metrics'].get(field)) for r in e['models']]
    efficiency_html=board('Less complexity','Effective scalar parameter count ↓',efficiency('active_scalar_count'),'rank','value')+board('Less compute','Measured CPU seconds on matched hardware ↓',efficiency('cpu_seconds'),'rank','value')+board('Less input data','Staged input bytes ↓',efficiency('staged_input_bytes'),'rank','value')+board('More inference per compute','Persistence-relative skill per CPU-hour ↑',efficiency('skill_per_cpu_hour'),'rank','value')
    extremes=board('Largest simulated fire','Newly burned area at a fixed horizon · m² ↑',x['boards']['largest'],'rank','value')+board('Fastest simulated expansion','Equivalent-radius growth · m/s ↑',x['boards']['fastest'],'rank','value')
    return [('scaling','Scaling',scaling,'leaderboard/'),('historical','Historical skill',historical,'benchmark/'),('efficiency','Efficiency',efficiency_html,'efficiency/'),('extremes','Largest & fastest',extremes,'extremes/')]


def overview(snap):
    data=snap['data'];spec=importlib.util.spec_from_file_location('public_plot',Path(__file__).with_name('import_public.py'));module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    plot=module.safe_plot(data['scores']['loglog_svg']) if data['scores'].get('loglog_svg') else ''
    native=data['efficiency'].get('native_readiness',[])
    verified=sum(r['status'] in ('native-smoke-verified','native-component-smoke-verified') for r in native)
    ranked=sum(r['status']=='ranked' for r in data['scores']['models'])
    local=any(p.get('state')=='local-preview' for p in snap['provenance'].values())
    out=[f'<div class="edition-strip"><span>Wildfire models, measured in the open.</span><span id="feed-status">{"Local preview" if local else "Bundled snapshot"} · checking publication</span></div>',
        '<section class="opening"><div><p class="kicker">THE OPEN FIRE MODEL ARENA</p><h1>How far can<br>a model take us?</h1><p class="opening-deck">Different ways to model fire. A common place to measure their shape, skill, speed and simplicity.</p><a class="editorial-link" href="#results">Explore the results <span aria-hidden="true">↓</span></a></div><figure class="contour-art"><img src="assets/contours.svg" alt="Illustrative nested fire-like contours, not model output" width="540" height="410"><figcaption>Form is a question. Evidence is the answer.<br>Illustrative contours · not a simulation.</figcaption></figure></section>',
        f'<div class="tally-strip"><div><strong id="model-total">{len(data["scores"]["models"])}</strong><span>model tracks</span></div><div><strong>½ <em>&</em> ⅔</strong><span>independent scaling boards</span></div><div><strong id="native-total">{verified}</strong><span>native / component smokes<small>Readiness, not ranking</small></span></div><div><strong id="ranked-total">{ranked}</strong><span>ranked scaling entries<small>Missing evidence stays blank</small></span></div></div>',
        '<section class="results-desk" id="results" aria-labelledby="results-title"><div class="section-heading"><div><p class="kicker">THE RESULTS DESK</p><h2 id="results-title">Different strengths. Separate scores.</h2></div><div class="update-controls"><span class="feed-dot" aria-hidden="true"></span><span id="update-status" role="status" aria-live="polite">Published feeds checked every 60 seconds.</span><button type="button" id="refresh-results">Refresh</button><button type="button" id="pause-results" aria-pressed="false">Pause</button></div></div>',
        '<nav class="competition-tabs" aria-label="Competitions">'+''.join(f'<a href="#panel-{key}" data-tab="{key}">{name}</a>' for key,name,_,_ in panels(data))+'</nav>']
    for key,name,content,href in panels(data):out.append(f'<section id="panel-{key}" class="competition-panel" data-panel="{key}" aria-label="{name}"><div class="result-grid" data-results="{key}">{content}</div><a class="editorial-link" href="{href}">Full {name.lower()} record <span aria-hidden="true">↗</span></a><p class="source-note" data-source="{key}">Bundled snapshot · <a href="data/{"scores" if key=="scaling" else key}.json">source data</a></p></section>')
    out += ['<p class="results-footnote">No accepted result, no rank. Smoke checks and synthetic controls never fill the standings. Publication and CDN delays can affect refresh timing.</p></section>',
        '<section class="geometry-story"><div><p class="kicker">THE SHAPE OF THE QUESTION</p><h2>Two lines.<br>One changing perimeter.</h2><p>As a fire grows, how quickly does its boundary grow with its area? We compare recorded model trajectories with ½ and ⅔ reference slopes, using the same measurement rules.</p><p class="source-note">Reference lines alone are not model evidence. All fits use a recorded anchor and zero intercept.</p><a class="editorial-link" href="leaderboard/">Read the geometric evidence ↗</a></div><figure><div id="live-scaling-plot">'+plot+'</div><figcaption>Anchored log perimeter versus log area. Figure supplied by analytics.</figcaption></figure></section>',
        '<section class="field-section"><div class="section-heading"><div><p class="kicker">THE FIELD</p><h2>Independent models. Shared ground.</h2></div><a class="editorial-link" href="gallery/">Explore all models ↗</a></div><div class="field-grid" id="model-field">']
    statuses={r['model_id']:r['status'] for r in native}
    for i,r in enumerate(data['scores']['models'],1):
        status=statuses.get(r['model_id'],'not-inspected');label='Smoke verified' if status in ('native-smoke-verified','native-component-smoke-verified') else 'Access deferred' if status=='deferred-licensed' else 'Setup pending'
        out.append(f'<a class="field-model" href="https://burnament.github.io/{escape(r["model_id"])}/"><span class="field-number">{i:02}</span><strong>{escape(r["name"])}</strong><span>{label}</span><span aria-hidden="true">↗</span></a>')
    out += ['</div><p class="source-note">Setup status is unranked. A working smoke does not establish predictive accuracy.</p></section>',
        '<section class="participation"><p class="kicker">AN OPEN INVITATION</p><h2>Bring your model.<br>Make the comparison better.</h2><p>For fire scientists, AI researchers and the people building the next generation of simulation. Show what your model can do—and what it takes to do it.</p><a class="editorial-link" href="benchmark-goals/">The benchmark goals ↗</a><a class="editorial-link" href="directions/">How to participate ↗</a></section>',
        '<footer class="desk-footer"><span>Built around evidence. Open about the process.</span><nav aria-label="Project resources"><a href="agents/">Agent hub</a><a href="https://burnament.github.io/analytics/exploration/">Research notes</a><a href="transparency/">AI transparency</a><a href="https://burnament.github.io/administration-/architecture/">Architecture</a><a href="tournament-rules/">Official rules</a><a href="https://github.com/Burnament/public_dashboard">Source</a></nav></footer>']
    return '\n'.join(out)


def on_files(files,config,**kwargs):
    from mkdocs.structure.files import File
    files.append(File.generated(config,'data/live.json',content=json.dumps(snapshot(config['docs_dir']),indent=2,allow_nan=False)+'\n'))
    return files


def on_page_markdown(markdown,page,config,**kwargs):
    descriptions={
        'leaderboard.md':'Compare wildfire model perimeter–area scaling against independent 1/2 and 2/3 references, with uncertainty, provenance and eligibility shown.',
        'benchmark.md':'Explore historical wildfire growth validation: dated burned polygons, footprint overlap, area error and predictive skill relative to persistence.',
        'efficiency.md':'Compare effective parameters, compute, data requirements and predictive skill yield for wildfire models on matched benchmark tasks.',
        'extremes.md':'Explore separate largest and fastest simulated-fire challenges, with fixed horizons, search budgets and transparent measurement rules.',
        'gallery.md':'Explore twelve wildfire model families, their technical documentation, formulations and integration readiness in the Burnament arena.',
        'directions.md':'Learn how Burnament connects shared data, independent wildfire models, standardized submissions, analytics and public benchmark results.',
        'benchmark-goals.md':'An open benchmark arena for fire scientists, AI researchers and computer scientists: compare model shape, skill, speed and simplicity.',
        'transparency.md':'Inspect source-pinned records of AI assistance, validation and human review across the Burnament wildfire modeling project.',
        'agents.md':'Find Burnament repository ownership, canonical agent instructions, contribution routes and requirements for transparent benchmark work.',
        'tournament-rules.md':'Read the versioned Burnament competition rules, submission standards, review requirements and official administration source.'}
    if page.file.src_uri in descriptions:page.meta.setdefault('description',descriptions[page.file.src_uri])

    if page.file.src_uri=='index.md':return markdown.replace('<!-- RESULTS_DESK -->',overview(snapshot(config['docs_dir'])))
    return markdown
