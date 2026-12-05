/* Run with a Playwright page against the local review site. All routed scores are software fixtures. */
async (outer) => {
  const browser=outer.context().browser();const context=await browser.newContext();const page=await context.newPage();
  const base='http://127.0.0.1:8770/';const data={};
  for(const key of ['scores','historical','efficiency','extremes'])data[key]=await (await page.request.get(base+'data/'+key+'.json')).json();
  let phase=0,count=0;
  await page.route('https://burnament.github.io/analytics/scores/**',async route=>{
    count++;if(phase===2)return route.fulfill({status:503,body:'unavailable'});
    const key=route.request().url().endsWith('/report.json')?'scores':route.request().url().split('/').pop().replace('.json','');
    const value=JSON.parse(JSON.stringify(data[key]));
    if(phase===1&&key==='scores'){
      Object.assign(value.models[0],{name:'SOFTWARE TEST <img onerror=alert(1)>',status:'ranked',sigma:.51,half_proximity_rank:1,two_thirds_proximity_rank:2,distance_half:.01,distance_two_thirds:.1567});
      Object.assign(value.models[1],{name:'SOFTWARE TEST B',status:'ranked',sigma:2/3,half_proximity_rank:2,two_thirds_proximity_rank:1,distance_half:1/6,distance_two_thirds:0});
    }
    return route.fulfill({status:200,contentType:'application/json',body:JSON.stringify(value),headers:{'Access-Control-Allow-Origin':'*'}});
  });
  await page.clock.install();await page.goto(base);await page.waitForFunction(()=>document.querySelector('#feed-status')?.textContent.includes('auto-refresh on'));
  const initial=await page.locator('[data-results=scaling]').innerText();await page.getByRole('tab',{name:'Historical skill',exact:true}).focus();
  phase=1;await page.clock.fastForward(61000);await page.waitForFunction(()=>document.querySelector('#ranked-total')?.textContent==='2');
  const safe=await page.locator('[data-results=scaling] img').count()===0;const focused=await page.evaluate(()=>document.activeElement?.textContent==='Historical skill');
  await page.getByRole('tab',{name:'Scaling',exact:true}).click();const text=await page.locator('[data-results=scaling]').innerText();
  await page.getByRole('button',{name:'Pause',exact:true}).click();const before=count;await page.clock.fastForward(61000);const pauseStopped=count===before;
  phase=2;await page.getByRole('button',{name:'Resume',exact:true}).click();await page.waitForFunction(()=>document.querySelector('#update-status')?.textContent.includes('0/4'));
  const retained=await page.locator('[data-results=scaling]').innerText()===text;
  await page.emulateMedia({reducedMotion:'reduce'});await page.setViewportSize({width:390,height:844});
  const mobile=await page.evaluate(()=>({overflow:document.documentElement.scrollWidth>innerWidth,motion:getComputedStyle(document.querySelector('.contour-art img')).animationName}));
  const plainContext=await browser.newContext({javaScriptEnabled:false});const plain=await plainContext.newPage();await plain.goto(base);
  const noJS=await plain.locator('.competition-panel:visible').count();await plainContext.close();
  const result={initialEmpty:initial.includes('No ranked entries'),liveRankUpdate:text.includes('SOFTWARE TEST B'),safeTextRendering:safe,focusPreserved:focused,pauseStoppedRequests:pauseStopped,failureRetainedResults:retained,mobile,noJavaScriptVisiblePanels:noJS,fixtureOnly:true};
  await context.close();
  if(!result.initialEmpty||!result.liveRankUpdate||!safe||!focused||!pauseStopped||!retained||mobile.overflow||mobile.motion!=='none'||noJS!==4)throw Error(JSON.stringify(result));
  return result;
}
