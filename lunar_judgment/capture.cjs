// Run from the repository root after build.py. See README.md for both backends.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const id = 'lunar_judgment';

// Runs inside player.html in both modes. Use its own renderer and particle clock.
function inspect(name) {
  const fx = data.effects[name];
  const check = (ok, msg) => { if (!ok) throw Error(msg); };
  const frame = (t, bg = 'floor', shake = false) => window.renderAt(name, t, {bg, shake});
  const images = {};
  for (const t of [0, .18, .33, .42, .50, .65, .90, 1.20]) {
    images['floor-' + t.toFixed(2)] = frame(t);
  }
  check(images['floor-0.00'] === images['floor-1.20'], 'Dirty final frame');
  const emitters = fx.layers.filter(l => l.particles);
  check(emitters.length === 3 && emitters.every(l => !l.state.all.length), 'Live particles');
  check(frame(.42) === images['floor-0.42'] && frame(1.2) === images['floor-1.20'], 'Seek mismatch');
  images['black-0.42'] = frame(.42, 'black');
  images['grass-0.42'] = frame(.42, 'grass');
  check(frame(.42, 'floor', true) !== images['floor-0.42'], 'Missing floor shake');
  check(frame(.42, 'black', true) === images['black-0.42'], 'Unexpected black shake');

  const arcs = fx.layers.filter(l => l.image === 'lunar_rune_arc');
  check(arcs.length === 8, 'Expected eight arcs');
  for (const l of fx.layers) {
    if (l.keys) {
      const [first, last] = [l.frames[0], l.frames.at(-1)];
      check(first.a === 0 && last.a === 0 && last.f / 60 + (l.delay || 0) <= fx.duration, l.image);
      const held = l.frames.filter(k => k.f === 24 || k.f === 27);
      check(held.length === 2 && ['x','y','r','sx','sy','a','tint'].every(k => held[0][k] === held[1][k]), 'Pose drift ' + l.image);
    } else {
      const e = l.emitter;
      check(e.emit > 0 && l.delay + e.emit + e.life + e.life_var <= 1.17, l.particles);
    }
  }
  for (const arc of arcs) {
    const a = arc.frames.find(k => k.f === 27), b = arc.frames.find(k => k.f === 30);
    check(b.a > 0 && b.r !== a.r && Math.hypot(b.x,b.y) > Math.hypot(a.x,a.y), 'Stationary rune');
  }
  const others = Object.keys(data.effects).filter(n => n !== name);
  for (const n of others) {
    const visible = [.2,.4,.65].some(p => {
      render(n, p * data.effects[n].duration, {bg:'black', shake:false});
      return ctx.getImageData(0,0,960,540).data.some((v,i) => i % 4 !== 3 && v > 10);
    });
    check(visible, 'Empty effect ' + n);
  }
  return {images, others};
}

async function nativeCanvas() {
  const {createCanvas, Image} = require('@napi-rs/canvas');
  const screen = createCanvas(960,540);
  const element = {append(){}, classList:{toggle(){}}};
  const context = vm.createContext({
    console, Image, URLSearchParams, performance, window:{}, location:{search:'?t=0'},
    document:{
      getElementById: n => n === 'c' ? screen : element,
      createElement: n => n === 'canvas' ? createCanvas(1,1) : {...element}
    },
    fetch: async file => ({ok:true, json:async () => JSON.parse(fs.readFileSync(file))})
  });
  const script = fs.readFileSync('player.html','utf8').split('<script>')[1].split('</script>')[0];
  vm.runInContext(script, context);
  for (let i=0; i<500 && !context.window.ready; i++) await new Promise(r => setTimeout(r,20));
  assert(context.window.ready, 'Player failed to load');
  return (fn, arg) => vm.runInContext('(' + fn + ')(' + JSON.stringify(arg) + ')', context);
}

async function main() {
  const native = process.argv.includes('--canvas');
  const out = path.resolve(__dirname, 'qa', native ? 'canvas' : 'browser');
  const save = (file, url) => fs.writeFileSync(file, Buffer.from(url.split(',')[1], 'base64'));
  let browser, run;
  try {
    if (native) {
      run = await nativeCanvas();
    } else {
      browser = await require('playwright').chromium.launch();
      const page = await browser.newPage();
      await page.goto('http://127.0.0.1:8000/player.html?fx=' + id + '&t=0');
      await page.waitForFunction(() => window.ready === true);
      run = (fn, arg) => page.evaluate(fn, arg);
    }
    const {images, others} = await run(inspect, id);
    fs.mkdirSync(out, {recursive:true});
    for (const [name,url] of Object.entries(images)) save(path.join(out,name+'.png'),url);
    console.log(native ? 'Native Canvas' : browser.version(), out, 'OK. Also rendered', others.join(', '));
    if (process.argv.includes('--movie')) {
      const dir = 'build/lunar-frames';
      fs.mkdirSync(dir, {recursive:true});
      for (let i=0; i<72; i++) {
        const url = await run(([n,t]) => window.renderAt(n,t,{bg:'floor',shake:true}), [id,i/60]);
        save(path.join(dir,String(i).padStart(3,'0')+'.png'),url);
      }
    }
  } finally {
    if (browser) await browser.close();
  }
}
main().catch(e => { console.error(e); process.exitCode = 1; });
