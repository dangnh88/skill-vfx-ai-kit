// Run after build.py. The standalone page uses the same renderer and clock as the kit.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const id = process.argv[2];
const root = __dirname;
const build = path.join(root, 'build');
const slug = id.replaceAll('_', '-');
const read = file => fs.readFileSync(path.join(build, file));
const uri = (type, bytes) => 'data:' + type + ';base64,' + bytes.toString('base64');

const settings = {
  meteorfall: {
    title:'Meteorfall', peak:1.80, breakup:2.28,
    samples:[0,.27,.55,.85,1.25,1.5,1.60,98/60,1.65,1.70,104/60,1.80,1.82,1.96,2.10,2.25,2.43,2.65,2.90]
  },
  astral_orrery: {
    title:'Astral Orrery', peak:1.90, breakup:2.43,
    samples:[0,.22,.48,.75,1,1.25,1.40,1.45,1.58,1.60,1.67,1.73,1.80,1.90,2.15,2.28,2.43,2.64,2.85,2.97]
  },
  crimson_lotus_eruption: {
    title:'Crimson Lotus Eruption', peak:1.95, breakup:2.37,
    samples:[0,.22,.45,.68,.90,1.20,1.45,1.50,1.58,1.65,1.73,1.80,1.88,1.95,2.20,2.37,2.55,2.76,2.90]
  },
  celestial_seal: {
    title:'Celestial Seal', peak:1.93,
    samples:[0,.25,.55,.78,1.15,1.30,1.50,1.60,101/60,1.75,1.93,2.20,2.43,2.65,2.88]
  },
  heavenly_sword_fan: {
    title:'Heavenly Sword Fan', peak:85/60,
    samples:[0,.27,.55,.80,.95,1.05,1.22,80/60,85/60,1.50,1.68,1.94]
  },
  tidebreaker_leviathan: {
    title:'Tidebreaker Leviathan', peak:1,
    samples:[0,.33,.72,.90,56/60,1,1.10,1.30,1.57,1.83]
  },
  ten_thousand_swords_return: {
    title:'Ten Thousand Swords Return', peak:59/60,
    samples:[0,.20,.35,.48,.60,.75,.90,.95,59/60,1.08,1.28,1.43]
  }
}[id];
assert(settings,'Pass an effect ID with preview settings');

function bundle() {
  const spec = JSON.parse(read('effects.json'));
  const effect = spec.effects[id];
  if(effect.sound)effect.sound=uri('audio/wav',fs.readFileSync(path.join(root,effect.sound)));
  const names = [...new Set([...effect.layers.map(l => l.image || l.particles),effect.stage,...(effect.assets||[])].filter(Boolean))];
  spec.effects = {[id]: effect};
  spec.textures = Object.fromEntries(names.map(n => [n, spec.textures[n]]));
  const images = Object.fromEntries(names.map(n => [n, uri('image/png', read('textures/'+n+'.png'))]));
  let html = fs.readFileSync(path.join(root, 'player.html'), 'utf8');
  if(id==='astral_orrery'||id==='meteorfall'){
    const renderer=fs.readFileSync(path.join(root,id,'render.mjs'),'utf8').replace('export function draw','function draw');
    html=html.replace(`import('./${id}/render.mjs')`,()=>`(()=>{\n${renderer}\nreturn {draw}})()`);
  }
  for (const [key, value] of [
    ["'build/effects.json'", JSON.stringify(uri('application/json', Buffer.from(JSON.stringify(spec))))],
    ["'build/textures/'+n+'.png'", '('+JSON.stringify(images)+')[n]'],
    ["'build/background.jpg'", JSON.stringify(uri('image/jpeg', read('background.jpg')))],
    ['<title>Skill VFX player</title>', '<title>'+settings.title+'</title>']
  ]) {
    assert.equal(html.split(key).length, 2, 'Check the player template for '+key);
    html = html.replace(key, () => value);
  }
  const output = path.join(build, slug+'.html');
  fs.writeFileSync(output, html);
  console.log(output);
  return html;
}

async function nativePage(html) {
  const vm = require('node:vm');
  const {createCanvas, Image} = require('@napi-rs/canvas');
  const canvas = createCanvas(960,540);
  const element = {append(){}, classList:{toggle(){}}};
  const context = vm.createContext({
    console, Math, Image, URLSearchParams, performance, fetch, window:{}, location:{search:'?t=0'},
    document:{
      getElementById: name => name==='c' ? canvas : element,
      createElement: tag => tag==='canvas' ? createCanvas(1,1) : {...element}
    }
  });
  vm.runInContext(html.split('<script>')[1].split('</script>')[0], context);
  for (let i=0; !context.window.ready && i<500; i++) await new Promise(r=>setTimeout(r,20));
  assert(context.window.ready, 'The offline player failed to load');
  return (fn,args) => vm.runInContext('('+fn+')('+JSON.stringify(args)+')',context);
}

async function capture(run,backend) {
  const out = path.join(root,id,'qa',backend);
  fs.mkdirSync(out,{recursive:true});
  const frame = (t,options={}) => run(([name,time,opt]) => window.renderAt(name,time,opt),
    [id,t,{bg:'floor',shake:false,...options}]);
  const save = (file,url) => fs.writeFileSync(file,Buffer.from(url.split(',')[1],'base64'));
  const {duration} = await run(name => ({duration:data.effects[name].duration}),id);
  const peakTime = settings.peak;
  const opening = await frame(0);
  const peak = await frame(peakTime);
  assert(opening!==peak,'The impact frame must differ from the opening');
  assert(peak!==await frame(peakTime,{caster:false}),'The caster toggle had no effect');
  assert(peak!==await frame(peakTime,{shake:true}),'The camera did not move');
  assert(opening===await frame(duration),'The effect left a visible trace');
  assert(await run(name => data.effects[name].layers.filter(l=>l.particles).every(l=>!l.state.all.length),id));
  assert(peak===await frame(peakTime),'Seeking back changed the impact');
  assert(opening===await frame(duration),'Seeking forward changed the ending');
  if(settings.breakup){
    const breakup=await frame(settings.breakup);
    await frame(duration);
    assert(breakup===await frame(settings.breakup),'Seeking changed the burning edges');
  }
  // Compare against the floor alone. The same stray sprite could be present at both endpoints.
  const empty=await run(name=>{
    const background=document.createElement('canvas');
    background.width=960;background.height=540;
    const stage=data.effects[name].stage;
    background.getContext('2d').drawImage(stage?tex[stage]:floor,-20,-20,1000,580);
    return background.toDataURL('image/png');
  },id);
  assert(empty===await frame(0,{caster:false}),'The opening differs from the bare floor');
  assert(empty===await frame(duration,{caster:false}),'The floor did not clear');
  for(const t of [...settings.samples,duration]){
    save(path.join(out,'floor-'+t.toFixed(2)+'.png'),await frame(t));
  }
  for(const bg of ['black','grass'])save(path.join(out,bg+'-'+peakTime.toFixed(2)+'.png'),await frame(peakTime,{bg}));
  console.log('Verified clean ending, particle expiry, reverse seeking, caster visibility and shake in '+backend);
  if(process.argv.includes('--movie')){
    const slow=process.argv.includes('--half-speed');
    const hd=process.argv.includes('--hd');
    const rate=slow?120:60;
    const dir=path.join(build,slug+(slow?'-slow':'')+(hd?'-hd':'')+'-frames');
    fs.mkdirSync(dir,{recursive:true});
    assert(!fs.readdirSync(dir).some(name=>name.endsWith('.png')), 'Move previous frames out of '+dir);
    if(hd)await run(()=>{canvas.width=1920;canvas.height=1080});
    for(let i=0;i<Math.round(duration*rate);i++)save(path.join(dir,String(i).padStart(3,'0')+'.png'),await frame(i/rate,{shake:true}));
  }
}

async function main(){
  const html=bundle();
  if(process.argv.includes('--browser')){
    const browser=await require('playwright').chromium.launch();
    try{
      const page=await browser.newPage();
      await page.goto('http://127.0.0.1:8000/player.html?fx='+id+'&t=0');
      await page.waitForFunction(()=>window.ready===true);
      await capture((fn,args)=>page.evaluate(fn,args),'browser');
    }finally{await browser.close()}
  }else if(process.argv.includes('--canvas')||process.argv.includes('--movie')){
    await capture(await nativePage(html),'canvas');
  }
}
main().catch(error=>{console.error(error);process.exitCode=1});
