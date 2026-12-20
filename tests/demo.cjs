// Run with Node.js 18+ from any working directory. No browser or network required.
'use strict';
const assert=require('node:assert/strict');
const vm=require('node:vm');
const path=require('node:path');
const fs=require('node:fs');
const template=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
const data=JSON.parse(template.split('<script id="catalogData" type="application/json">')[1].split('</script>')[0]);

function env(input=data,disabled=false){
  const mock=id=>({
    id, value:'', textContent:'',innerHTML:'',events:{},hidden:false,open:false,options:[],
    add(o){this.options.push(o)},addEventListener(k,f){(this.events[k]??=[]).push(f)},
    setAttribute(k,v){this[k]=v},getAttribute(k){return this[k]},
    classList:{toggle(){}},showModal(){this.open=true},close(){this.open=false},
    focus(){},scrollIntoView(){},querySelector(){return null}
  });
  const doc=mock('document'),browser=mock('window'),els={},memory=new Map();
  for (const [,id] of template.split('<script>')[0].matchAll(/\bid="([\w-]+)"/g))els[id]=mock(id);
  els.catalogData.textContent=JSON.stringify(input);
  doc.getElementById=id=>els[id]||null;
  doc.activeElement={tagName:'BODY'};
  const location={hash:'',pathname:'/demo/index.html'};
  const exported={};
  const linkURL={createObjectURL(blob){exported.blob=blob;return 'blob:example'},revokeObjectURL(){}};
  doc.createElement=tag=>({click(){exported.name=this.download}});
  const localStorage={getItem:k=>memory.get(k),removeItem:k=>memory.delete(k),
    setItem:(k,v)=>{if(disabled)throw Error('disabled');memory.set(k,v)}};
  const ctx={document:doc,window:browser,Option:function(v){this.value=v},URLSearchParams,location,Blob,
    history:{replaceState:(_,a,h)=>location.hash=h},localStorage,setTimeout:()=>{},URL:linkURL,console};
  vm.createContext(ctx);
  const run=s=>vm.runInContext(s,ctx);
  for(const m of template.matchAll(/<script>([\s\S]*?)<\/script>/g))run(m[1]);
  const query=q=>Array.from(run('filtered(searchPlan('+JSON.stringify(q)+')).map(i=>i.id)')).sort();
  const click=(dataset,href='')=>{
    const el={dataset,getAttribute:()=>href};
    const event={target:{closest:s=>s.startsWith('a[')?(href?el:null):Object.keys(dataset).some(k=>s.includes('[data-'+k+']'))?el:null},
      preventDefault(){},stopImmediatePropagation(){}};
    for(const fn of doc.events.click)fn(event);
  };
  return {els,run,query,click,memory,exported};
}

async function test(){
  const {els,query,run,click,memory,exported}=env();
  const expected=(q,ids)=>assert.deepEqual(query(q),ids.map(n=>'sample-'+n).sort(),q);
  assert.equal(run('items.length'),11);
  assert.equal(run('numFigures'),18);
  assert.equal(run('byId.get("sample-1").files.length'),2);
  assert.equal(run('byId.get("sample-1").related.length'),2);
  assert.match(els.focus.innerHTML,/查看分析/);
  assert.match(els.results.innerHTML,/先看/);
  assert.match(els.results.innerHTML,/−2.28 rad/);
  expected('Lin PSST',[1]); expected('林明',[1,3,6]);
  expected('作者:Lin 期刊:PSST',[1]); expected('期刊:PoP',[2,4]);
  expected('主题:数值模拟',[4,7]);
  assert.equal(run('filtered()[0].id'),'sample-1');
  expected('Lin Fig. 2a',[1]);expected('4.17 μs',[2]);
  expected('Lin 图 2a',[1]); expected('Fig. 3B',[2]); expected('图 4b',[3,4]);
  expected('图 20',[]); expected('图2c',[]);expected('图 5',[4,8]);
  expected('7.85',[1]); expected('半高全宽',[6]); expected('空间混叠',[1,9]);
  expected('波间耦合',[4,5]); expected('相位主值',[1,10]);
  expected('第三组怎么变负了',[1]);expected('探针间距',[1,9,10]);
  expected('不存在的条目',[]);
  const images=[];
  for(const i of run('items')){
    for(const r of i.related)assert(run('byId.has('+JSON.stringify(r.id)+')'));
    run('detail('+JSON.stringify(i.id)+')');
    assert(els.detail.open);
    assert(!els.detailBody.innerHTML.includes('undefined'));
    assert(els.detailBody.innerHTML.includes(i.label));
    els.detail.close();
    if(!i.guide)continue;
    assert(i.guide.lead.includes(i.guide.highlight));
    assert.equal((run('card(byId.get('+JSON.stringify(i.id)+'))').match(/<span>先看<\/span>/g)||[]).length,1);
    for(const [j,f] of i.guide.figs.entries()){
      click({figure:String(j),record:i.id});
      assert(els.viewer.open);assert.equal(els.figTitle.textContent,f.focus);
      assert.equal(els.figRead.textContent,f.read);assert.equal(els.figLimit.textContent,f.caution);
      assert.match(els.figMeta.textContent,/示意图/);
      assert(!els.figActions.innerHTML.includes('#page='));
      for(const isThumb of [false,true]){
        const svg=run('chartSVG(viewing && byId.get(viewing.id).guide.figs[viewing.k].plot,'+isThumb+')');
        assert(!/NaN|Infinity|undefined|<script|https:/.test(svg));assert.match(svg,/<svg/);
        if(!isThumb){assert(svg.includes(f.plot.x)&&svg.includes(f.plot.y));assert(decodeURIComponent(els.fullFig.src).endsWith(svg))}
        images.push(svg);
      }
      els.zoom.onclick();assert.equal(els.zoom['aria-pressed'],'true');
      els.next.onclick();assert.equal(els.figTitle.textContent,i.guide.figs[(j+1)%i.guide.figs.length].focus);
      els.viewer.events.keydown[0]({key:'ArrowLeft',preventDefault(){}});
      assert.equal(els.figTitle.textContent,f.focus);
      els.figClose.onclick();assert(!els.viewer.open);
    }
  }
  assert.equal(images.length,36);
  const first=data.items[0].guide.figs[0];
  assert.equal(first.plot.lines[0].points[2][1],4);
  assert(Math.abs(first.plot.lines[1].points[2][1]-(4-2*Math.PI))<0.00001);
  click({figure:'0',record:'sample-1'});click({summary:'sample-10'});
  assert(!els.viewer.open);assert(els.detailBody.innerHTML.includes('−2.28 rad'));
  click({},run('byId.get("sample-1").href'));assert(els.detailBody.innerHTML.includes('图 2a'));
  els.detail.close();
  click({star:'sample-2'});run('selectView("favorites")');expected('',[2]);
  run('reset();selectTopic("t3")');expected('',[4]);run('state.q="Lin"');expected('Lin',[1,3,6]);
  run('reset();state.type="md"');expected('',[9]);run('reset()');
  click({focus:'sample-4'});assert(els.focus.innerHTML.includes('正在阅读'));
  assert(memory.size>0);assert.equal(run('store.focus'),'sample-4');
  els.exportButton.onclick();
  const payload=await exported.blob.text();
  assert.equal(exported.name,'文献阅读记录.json');
  assert.deepEqual(JSON.parse(payload).favorites,['sample-2']);
  assert(!payload.includes('paper-nav.assets')&&!payload.includes('相位差'));
  const fresh=env();
  await fresh.els.importFile.onchange({target:{files:[{text:async()=>payload}]}});
  assert.equal(fresh.run('store.focus'),'sample-4');
  assert.equal(fresh.run('store.favorites[0]'),'sample-2');
  assert(fresh.run('store.recent.length')>0);
  click({page:'2'});assert.equal(run('state.page'),2);run('reset()');
  assert(env(data,true).els.storageWarning.hidden===false);
  const personal={demo:false,generated:'2026-01-01',topics:{a:'示例'},quick:[],items:[
    {...data.items[0],group:'one',id:'single',path:'folder #1/paper 文献.pdf',topics:['a'],related:[],
      guide:{...data.items[0].guide,figs:[{n:2,part:'a',panels:'a',p:4,refPages:[3,4],small:'images/t.png',large:'images/a.png',
        title:'读数',focus:'<a>',read:'<&>',caution:'范围',basis:'原图',sect:'第 2 节'}]}}
  ]};
  const personalEnv=env(personal);
  personalEnv.click({figure:'0',record:'single'});
  assert.equal(personalEnv.els.fullFig.src,'images/a.png');
  assert.match(personalEnv.els.figActions.innerHTML,/folder%20%231\/paper%20%E6%96%87%E7%8C%AE\.pdf#page=4/);
  assert.match(personalEnv.els.figActions.innerHTML,/#page=3/);
  assert(personalEnv.els.prev.hidden&&personalEnv.els.next.hidden);
  assert.equal(personalEnv.els.figTitle.textContent,'<a>');
  assert.equal(personalEnv.run('relpath("https://example.org")'),'');
  assert.equal(env({...personal,items:[]}).els.empty.hidden,false);
  console.log('OK: 8 guides, 18 plots, 36 SVG variants, search, filters, dialogs, favorites, local PDF and empty library.');
}
if(require.main===module)test().catch(e=>{console.error(e);process.exitCode=1});
module.exports={env,data};
