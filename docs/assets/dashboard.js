/* Presentation only. Analytics owns every score, rank and scientific figure. */
(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const sources = {
    scores: 'https://burnament.github.io/analytics/scores/report.json',
    historical: 'https://burnament.github.io/analytics/scores/historical.json',
    efficiency: 'https://burnament.github.io/analytics/scores/efficiency.json',
    extremes: 'https://burnament.github.io/analytics/scores/extremes.json'
  };
  const analyses = {scores:'anchored-log-ols-through-origin',historical:'historical-exact-time-v1',efficiency:'efficiency-v1',extremes:'extremes-v1'};
  const finite = v => typeof v === 'number' && Number.isFinite(v);
  const fmt = v => finite(v) ? new Intl.NumberFormat('en', {maximumSignificantDigits:4}).format(v) : '—';
  const node = (tag,text,cls) => {const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;};
  function validate(kind,data) {
    if (!data || data.schema_version!=='1.0.0' || data.analysis!==analyses[kind]) throw Error('Unsupported analytics export');
    if (kind==='extremes') {if (!Array.isArray(data.boards?.largest)||!Array.isArray(data.boards?.fastest))throw Error('Missing capability boards');}
    else if(data.mode!=='tournament'||!Array.isArray(data.models))throw Error('Not tournament evidence');
    if(kind==='scores'&&data.intercept!==0)throw Error('Invalid scaling protocol');
    function check(value) {
      if(typeof value==='number'&&!Number.isFinite(value))throw Error('Nonfinite result');
      if(Array.isArray(value))value.forEach(check);
      else if(value&&typeof value==='object')Object.values(value).forEach(check);
    }
    check(data);return data;
  }
  function inertFigure(svg) {
    const parsed=new DOMParser().parseFromString(svg,'image/svg+xml');
    const root=parsed.documentElement;
    const tags=new Set(['svg','g','rect','path','text','polyline','title','desc']);
    const attrs=new Set(['viewBox','role','aria-labelledby','id','width','height','fill','font-family','font-size','d','stroke','stroke-width','stroke-dasharray','x','y','text-anchor','transform','points','opacity','xmlns']);
    if(root.localName!=='svg'||root.namespaceURI!=='http://www.w3.org/2000/svg'||parsed.querySelector('parsererror'))throw Error('Invalid figure');
    for(const el of [root,...root.querySelectorAll('*')]) {
      if(!tags.has(el.localName)||el.namespaceURI!==root.namespaceURI)throw Error('Unsafe figure');
      for(const a of el.attributes)if(!attrs.has(a.name)||a.value.toLowerCase().includes('url('))throw Error('Unsafe figure attribute');
    }
    return document.importNode(root,true);
  }
  function card(title,subtitle,rows,rank,value) {
    const section=node('section',undefined,'result-card');section.append(node('h3',title),node('p',subtitle,'metric-note'));
    const table=node('table');const head=node('thead');const tr=node('tr');
    for(const t of ['Rank','Model','Score']){const th=node('th',t);th.scope='col';tr.append(th);}head.append(tr);table.append(head);
    const body=node('tbody');
    const ranked=rows.filter(r=>Number.isInteger(r[rank])&&r[rank]>0&&finite(r[value])).sort((a,b)=>a[rank]-b[rank]||a.model_id.localeCompare(b.model_id));
    for(const r of ranked){const row=node('tr');const name=node('th',r.name);name.scope='row';row.append(node('td',r[rank]),name,node('td',fmt(r[value])));body.append(row);}
    if(!ranked.length){const row=node('tr'),cell=node('td',undefined,'waiting-cell');cell.colSpan=3;cell.append(node('span',undefined,'waiting-rule'),document.createTextNode('No ranked entries yet.'),node('small','Accepted results will appear here.'));row.append(cell);body.append(row);}
    table.append(body);section.append(table);return section;
  }
  function render(kind,data) {
    const key=kind==='scores'?'scaling':kind;const target=document.querySelector(`[data-results="${key}"]`);if(!target)return;
    const fragment=document.createDocumentFragment();
    if(kind==='scores'){
      fragment.append(card('Closest to ½','Distance to the smooth-shape reference ↓',data.models,'half_proximity_rank','distance_half'),card('Closest to ⅔','Distance to the alternative reference ↓',data.models,'two_thirds_proximity_rank','distance_two_thirds'));
      // Validate before changing anything, and never inject arbitrary upstream HTML.
      const figure=data.loglog_svg?inertFigure(data.loglog_svg):null;
      if(figure)byId('live-scaling-plot').replaceChildren(figure);
      byId('model-total').textContent=data.models.length;byId('ranked-total').textContent=data.models.filter(r=>r.status==='ranked').length;
    } else if(kind==='efficiency'){
      for(const [title,field,subtitle] of [['Less complexity','active_scalar_count','Effective scalar parameter count ↓'],['Less compute','cpu_seconds','Measured CPU seconds on matched hardware ↓'],['Less input data','staged_input_bytes','Staged input bytes ↓'],['More inference per compute','skill_per_cpu_hour','Persistence-relative skill per CPU-hour ↑']]){
        const rows=data.models.map(r=>({model_id:r.model_id,name:r.name,rank:r.ranks?.[field],value:r.metrics?.[field]}));fragment.append(card(title,subtitle,rows,'rank','value'));
      }
      if(Array.isArray(data.native_readiness)){
        byId('native-total').textContent=data.native_readiness.filter(r=>['native-smoke-verified','native-component-smoke-verified'].includes(r.status)).length;
        const field=byId('model-field');for(const a of field.querySelectorAll('a')){
          const id=new URL(a.href).pathname.split('/').filter(Boolean)[0];const r=data.native_readiness.find(r=>r.model_id===id);
          if(r)a.children[2].textContent=['native-smoke-verified','native-component-smoke-verified'].includes(r.status)?'Smoke verified':r.status==='deferred-licensed'?'Access deferred':'Setup pending';
        }
      }
    } else if(kind==='extremes'){
      fragment.append(card('Largest simulated fire','Newly burned area at a fixed horizon · m² ↑',data.boards.largest,'rank','value'),card('Fastest simulated expansion','Equivalent-radius growth · m/s ↑',data.boards.fastest,'rank','value'));
    } else {
      const section=node('section',undefined,'result-card wide');section.append(node('h3','Right place. Right time.'),node('p','Historical overlap and persistence-relative skill. No invented overall rank.','metric-note'));
      const table=node('table'),head=node('thead'),row=node('tr');for(const title of ['Model','Footprint IoU ↑','Skill vs persistence ↑']){const th=node('th',title);th.scope='col';row.append(th);}head.append(row);table.append(head);const body=node('tbody');
      const complete=data.models.filter(r=>r.status==='complete');for(const r of complete){const row=node('tr'),name=node('th',r.name);name.scope='row';row.append(name,node('td',fmt(r.metrics.mean_iou)),node('td',fmt(r.metrics.area_skill_vs_persistence)));body.append(row);}
      if(!complete.length){const row=node('tr'),cell=node('td','Awaiting complete historical entries.','waiting-cell');cell.colSpan=3;row.append(cell);body.append(row);}table.append(body);section.append(table);fragment.append(section);
    }
    target.replaceChildren(fragment);target.classList.remove('changed');requestAnimationFrame(()=>target.classList.add('changed'));
  }
  function activateFilter(){const input=byId('model-filter');if(!input||input.dataset.bound)return;input.dataset.bound='true';const cards=[...document.querySelectorAll('.model-card')];input.addEventListener('input',()=>{const q=input.value.trim().toLowerCase();cards.forEach(c=>c.hidden=!c.textContent.toLowerCase().includes(q));byId('model-count').textContent=`${cards.filter(c=>!c.hidden).length} of ${cards.length} models`;});}
  activateFilter();
  // Relative URLs derive from the loaded asset, so project/subpath hosting remains valid.
  const script=[...document.scripts].find(s=>s.src.includes('/assets/dashboard.js'));
  if(!byId('results')||!script)return;
  const base=new URL('../',script.src);
  const tabs=[...document.querySelectorAll('[data-tab]')];const nav=document.querySelector('.competition-tabs');nav.setAttribute('role','tablist');
  function choose(key,focus=false){for(const tab of tabs){const selected=tab.dataset.tab===key;tab.setAttribute('aria-selected',String(selected));tab.tabIndex=selected?0:-1;if(selected&&focus)tab.focus();}for(const panel of document.querySelectorAll('[data-panel]'))panel.hidden=panel.dataset.panel!==key;}
  tabs.forEach((tab,i)=>{tab.setAttribute('role','tab');tab.id='tab-'+tab.dataset.tab;tab.setAttribute('aria-controls','panel-'+tab.dataset.tab);const panel=byId('panel-'+tab.dataset.tab);panel.setAttribute('role','tabpanel');panel.setAttribute('aria-labelledby',tab.id);tab.addEventListener('click',event=>{event.preventDefault();choose(tab.dataset.tab);});tab.addEventListener('keydown',event=>{let next;if(event.key==='ArrowRight')next=(i+1)%tabs.length;if(event.key==='ArrowLeft')next=(i+tabs.length-1)%tabs.length;if(event.key==='Home')next=0;if(event.key==='End')next=tabs.length-1;if(next!==undefined){event.preventDefault();choose(tabs[next].dataset.tab,true);}});});
  choose('scaling');
  for(const a of document.querySelectorAll('.paper-navigation a'))if(new URL(a.href).pathname===location.pathname)a.setAttribute('aria-current','page');
  let paused=false,busy=false,timer=null,lastAttempt=0;const fingerprints={};
  const status=byId('update-status');const controls=document.querySelector('.update-controls');
  async function get(url){const controller=new AbortController();const timeout=setTimeout(()=>controller.abort(),8000);try{const r=await fetch(url,{cache:'no-cache',signal:controller.signal,credentials:'omit'});if(!r.ok)throw Error(`HTTP ${r.status}`);const text=await r.text();if(text.length>5000000)throw Error('Export exceeds display limit');return {data:JSON.parse(text),published:r.headers.get('last-modified')};}finally{clearTimeout(timeout);}}
  async function refresh(){if(paused||busy||document.hidden||Date.now()-lastAttempt<5000)return;busy=true;lastAttempt=Date.now();clearTimeout(timer);let successful=0,changes=0;
    const responses=await Promise.allSettled(Object.entries(sources).map(async([kind,url])=>({kind,url,...await get(url)})));
    for(const response of responses){if(response.status!=='fulfilled')continue;const {kind,url,data,published}=response.value;
      try{validate(kind,data);const signature=JSON.stringify(data);if(fingerprints[kind]!==signature){render(kind,data);fingerprints[kind]=signature;changes++;}const source=document.querySelector(`[data-source="${kind==='scores'?'scaling':kind}"]`);source.replaceChildren(document.createTextNode('Published analytics · '+(published?'source modified '+new Date(published).toLocaleString():'retrieved '+new Date().toLocaleTimeString())+' · '));const link=node('a','source data');link.href=url;source.append(link);successful++;}catch(error){/* Keep the last good rendered record. */}
    }
    const time=new Date().toLocaleTimeString();status.textContent=successful===4?`${changes?'Results refreshed':'No new results'} · checked ${time}`:`${successful}/4 feeds available · last good data retained · ${time}`;controls.classList.toggle('is-current',successful===4);byId('feed-status').textContent=successful===4?'Published analytics · auto-refresh on':'Publication incomplete · retained snapshot';busy=false;if(!paused&&!document.hidden)timer=setTimeout(refresh,60000);
  }
  byId('refresh-results').addEventListener('click',()=>{if(paused){status.textContent='Resume updates to refresh.';return;}refresh();});
  byId('pause-results').addEventListener('click',()=>{paused=!paused;byId('pause-results').textContent=paused?'Resume':'Pause';byId('pause-results').setAttribute('aria-pressed',String(paused));clearTimeout(timer);status.textContent=paused?'Automatic updates paused.':'Automatic updates resumed.';if(!paused){lastAttempt=0;refresh();}});
  document.addEventListener('visibilitychange',()=>{clearTimeout(timer);if(!document.hidden&&!paused){lastAttempt=0;refresh();}});
  window.addEventListener('offline',()=>{status.textContent='Offline · last good data retained.';});window.addEventListener('online',()=>{lastAttempt=0;refresh();});
  get(new URL('data/live.json',base)).then(({data})=>{for(const kind of Object.keys(sources)){validate(kind,data.data[kind]);fingerprints[kind]=JSON.stringify(data.data[kind]);}return refresh();}).catch(()=>refresh());
})();
