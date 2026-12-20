// Gráficas del green screen de Elias (PNG 1080×1920 con transparencia).
// Fuente de verdad del texto: ../green-screen-montaje.md
// Uso (desde la raíz del repo): node clientes/elias-engquist/green-screen/generar.js
// Para cambiar un texto: edítalo en GRAFICAS y vuelve a ejecutar.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const OUT = path.join(__dirname, 'graficas');
const RED = '#D62828';

// ---------- piezas ----------
const red = (t) => `<span class="r">${t}</span>`;
const arrowR = (w = 70) => `<svg class="arr" width="${w}" height="44" viewBox="0 0 70 44"><path d="M2 22H52M38 6L60 22L38 38" fill="none" stroke="${RED}" stroke-width="9" stroke-linecap="square"/></svg>`;
const arrowD = (h = 70) => `<svg class="arr" width="44" height="${h}" viewBox="0 0 44 70"><path d="M22 2V52M6 38L22 60L38 38" fill="none" stroke="${RED}" stroke-width="9" stroke-linecap="square"/></svg>`;
const title = (t, size = 150) => `<div class="title" style="font-size:${size}px">${t}</div>`;
const boxB = (t, size = 76, extra = '') => `<div class="box b" style="font-size:${size}px;${extra}">${t}</div>`;
const boxW = (t, size = 76, extra = '') => `<div class="box w" style="font-size:${size}px;${extra}">${t}</div>`;
const head = (n, t) => boxB(`${red(n)} · ${t}`, 84);
const chip = (t, size = 58, cls = 'w') => `<div class="box ${cls} chip" style="font-size:${size}px">${t}</div>`;
const row = (inner, gap = 22) => `<div class="row" style="gap:${gap}px">${inner}</div>`;
const col = (inner, gap = 26) => `<div class="col" style="gap:${gap}px">${inner}</div>`;
const sp = (h) => `<div style="height:${h}px"></div>`;

function cta(word, pre = 'COMENTA') {
  return `<div class="cta">${title(pre, 130)}${sp(18)}${boxW(`<span class="r">«${word}»</span>`, word.length > 10 ? 104 : 120, 'padding:22px 44px 18px')}</div>`;
}

function weekCard(a, b) {
  return `<div class="box b card">${a}<div class="cardarrow">${arrowD(66)}</div>${b}</div>`;
}

function reps(arr) {
  return row(arr.map((t, i) => chip(t, 54, i === arr.length - 1 ? 'w hl' : 'w')).join(arrowR(44)), 10);
}

// Línea de 12 meses: FUERZA (gris) / HIPERTROFIA (blanco), un bloque resaltado
function year(hl) {
  const blocks = ['FUERZA', 'HIPERTROFIA', 'FUERZA', 'HIPERTROFIA'];
  const ticks = Array.from({ length: 13 }, (_, i) => `<i style="left:${(i * 100) / 12}%"></i>`).join('');
  return `<div class="year">${blocks
    .map((b, i) => `<div class="blk ${b === 'FUERZA' ? 'g' : 'wt'} ${i === hl ? 'on' : 'off'}">${b}</div>`)
    .join('')}<div class="ticks">${ticks}</div></div>`;
}

function chart() {
  // Gráfica ilustrativa: plano 2 años -> + calorías -> sube. Sin números en el eje.
  return `<svg width="960" height="600" viewBox="0 0 960 600" class="chart">
    <rect x="0" y="0" width="960" height="600" fill="#0D0D0D" opacity="0.82"/>
    <path d="M70 40V530H930" fill="none" stroke="#8a8a8a" stroke-width="5"/>
    <path d="M70 450H520" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round"/>
    <path d="M520 450C620 440 700 330 760 240S860 120 880 105" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round"/>
    <path d="M852 96L900 88L884 134Z" fill="${RED}"/>
    <path d="M520 110V530" stroke="${RED}" stroke-width="6" stroke-dasharray="18 12"/>
    <text x="295" y="415" text-anchor="middle" class="svgt" font-size="64" fill="#fff">2 AÑOS</text>
    <rect x="300" y="38" width="440" height="88" fill="${RED}"/>
    <text x="520" y="105" text-anchor="middle" class="svgt" font-size="64" fill="#fff">+ CALORÍAS</text>
    <text x="920" y="580" text-anchor="end" font-family="Oswald" font-size="30" fill="#9a9a9a">ilustrativo</text>
  </svg>`;
}

function timeline2() {
  const item = (t, sub) => `<div class="tli">${boxW(t, 50, 'padding:12px 18px 8px')}${sub ? `<div class="sub">${sub}</div>` : '<div class="sub">&nbsp;</div>'}</div>`;
  return `<div class="row tl" style="gap:8px;align-items:flex-start">${item('FUERZA', 'básicos pesados')}${arrowR(44)}${item('HIPERTROFIA', 'más volumen')}${arrowR(44)}${item('FUERZA', '')}${arrowR(44)}<div class="tli">${boxB('…', 50, 'padding:12px 18px 8px')}<div class="sub">&nbsp;</div></div></div>`;
}

function twoBoxes(strike) {
  const b = (t, sub, s) => `<div class="box w big2">${s ? `<span class="strk">${t}</span>` : t}<div class="sub2">${sub}</div></div>`;
  return row(b('ESTÍMULO', 'sobrecarga', false) + b('RECURSOS', 'comida + descanso', strike), 36);
}

function stairs(label) {
  // Escalera de 12 peldaños (12 meses), sin números de peso
  const steps = Array.from({ length: 12 }, (_, i) => `<rect x="${60 + i * 72}" y="${470 - (i + 1) * 30}" width="72" height="${(i + 1) * 30}" fill="${i === 11 ? RED : '#fff'}" stroke="#0D0D0D" stroke-width="4"/>`).join('');
  return `<svg width="1000" height="560" viewBox="0 0 1000 560"><rect width="1000" height="560" fill="#0D0D0D" opacity=".82"/>${steps}
    <path d="M60 470H940" stroke="#8a8a8a" stroke-width="5"/>
    <text x="500" y="535" text-anchor="middle" class="svgt" font-size="54" fill="#fff">${label}</text></svg>`;
}

function logCard(head, rows) {
  const r = rows.map((t) => `<div class="lr"><span>${t}</span><span class="lh">___ kg × ___</span></div>`).join('');
  return `<div class="log"><div class="lt">${head}</div>${r}</div>`;
}

const tri = (a, b, c, size = 60) => col(chip(a, size) + chip(b, size) + chip(c, size), 18);
const flow = (a, b, c, s = 70) => row(boxW(a, s) + arrowR(50) + boxW(b, s) + arrowR(50) + boxW(c, s), 10);

// ---------- gráficas (texto = ../green-screen-montaje.md, frase a frase) ----------
const GRAFICAS = {
  // V1 · Carga progresiva · SOBRECARGA
  'V1-G1': col(title('¿LOS MISMOS<br>PESOS?', 170) + sp(20) + boxW(`${red('CERO')} MOTIVOS PARA CRECER`, 66)),
  'V1-G2': col(boxB('CARGA PROGRESIVA', 100) + sp(24) + tri('+ PESO', '+ REPETICIONES', 'MEJOR TÉCNICA', 70)),
  'V1-G3': col(boxB('DOBLE PROGRESIÓN', 100) + sp(10) + boxW(`RANGO ${red('6–10')}`, 76) + sp(20) + reps(['6', '7', '8', '9', '10']) + sp(10) + title('MISMO PESO', 90)),
  'V1-G4': col(row(chip('10') + chip('10') + chip('10') + `<span class="ok">✓</span>`, 16) + arrowD(80) + boxW(`${red('+')} PESO`, 100) + arrowD(80) + boxB('VUELVES A 6', 90)),
  'V1-G5': col(stairs('12 MESES') + sp(20) + boxW(`SALTOS PEQUEÑOS ${red('× 1 AÑO')}`, 66)),
  'V1-G6': col(boxB('APÚNTALO TODO', 110) + sp(24) + logCard('REGISTRO', ['SERIE 1', 'SERIE 2', 'SERIE 3'])),
  'V1-G7': col(title('RÉCORD DE<br>CURL ESTRICTO', 150) + sp(16) + boxW(red('FIBO'), 110)),
  'V1-G8': cta('SOBRECARGA'),

  // V2 · Bloques de fuerza y de músculo · PLAN
  'V2-G1': col(title('¿ESTANCADO?', 180) + sp(20) + boxW(`${red('+2 KG')}… DESDE HACE MESES`, 64)),
  'V2-G2': col(boxB('BLOQUE DE FUERZA', 100) + sp(20) + boxW('USAR EL MÚSCULO<br>QUE YA TIENES', 70, 'white-space:normal')),
  'V2-G3': col(boxB('BLOQUE DE MÚSCULO', 100) + sp(24) + tri('+ REPETICIONES', '+ ACCESORIOS', 'CERCA DEL FALLO', 70)),
  'V2-G4': col(flow('FUERZA', 'MÚSCULO', `FUERZA ${red('↑')}`) + sp(36) + boxB(`MÁS MÚSCULO HOY<br>= ${red('MÁS PESO MAÑANA')}`, 70, 'white-space:normal')),
  'V2-G5': col(title('FUERTE Y<br>CON FÍSICO', 170) + sp(16) + boxW(`NO TIENES QUE ${red('ELEGIR')}`, 72)),
  'V2-G6': cta('PLAN'),

  // V3 · Brazos · BRAZOS
  'V3-G1': col(title('BRAZOS', 220) + sp(10) + boxW(`MENOS SERIES, ${red('MEJORES SERIES')}`, 62)),
  'V3-G2': col(row(boxB('ANTES', 70) + boxW(`1 DÍA DE BRAZOS <span class="r">✗</span>`, 70), 0) + arrowD(80) + row(boxB('AHORA', 70) + boxW(`3 VECES POR SEMANA <span class="r">✓</span>`, 64), 0)),
  'V3-G3': col(chip(`${red('1')} · REPARTE EN 2–3 SESIONES`, 62) + chip(`${red('2')} · PRIMERO LO QUE PRIORIZAS`, 62) + chip(`${red('3')} · MENOS SERIES, ENTERAS`, 62), 22),
  'V3-G4': col(boxB('CADA SEMANA', 100) + sp(20) + row(boxW(`${red('+1')} REPETICIÓN`, 70) + title('O', 80) + boxW(`${red('+')} PESO`, 70), 22)),
  'V3-G5': col(title('RÉCORD DE<br>CURL ESTRICTO', 150) + sp(16) + boxW(red('FIBO'), 110)),
  'V3-G6': cta('BRAZOS'),

  // EN1 · Progressive overload · OVERLOAD
  'EN1-G1': col(title('SAME<br>WEIGHTS?', 180) + sp(20) + boxW(`${red('ZERO')} REASON TO GROW`, 70)),
  'EN1-G2': col(boxB('PROGRESSIVE OVERLOAD', 88) + sp(24) + tri('+ WEIGHT', '+ REPS', 'BETTER TECHNIQUE', 70)),
  'EN1-G3': col(boxB('DOUBLE PROGRESSION', 96) + sp(10) + boxW(`RANGE ${red('6–10')}`, 76) + sp(20) + reps(['6', '7', '8', '9', '10']) + sp(10) + title('SAME WEIGHT', 90)),
  'EN1-G4': col(row(chip('10') + chip('10') + chip('10') + `<span class="ok">✓</span>`, 16) + arrowD(80) + boxW(`${red('+')} WEIGHT`, 100) + arrowD(80) + boxB('BACK TO 6', 90)),
  'EN1-G5': col(stairs('12 MONTHS') + sp(20) + boxW(`SMALL JUMPS ${red('× 1 YEAR')}`, 70)),
  'EN1-G6': col(boxB('LOG EVERY SET', 110) + sp(24) + logCard('LOG', ['SET 1', 'SET 2', 'SET 3'])),
  'EN1-G7': col(title('STRICT CURL<br>RECORD', 160) + sp(16) + boxW(red('FIBO'), 110)),
  'EN1-G8': cta('OVERLOAD', 'COMMENT'),

  // EN2 · Strength and muscle blocks · PLAN
  'EN2-G1': col(title('STUCK?', 220) + sp(20) + boxW(`${red('+2 KG')}… FOR MONTHS`, 70)),
  'EN2-G2': col(boxB('STRENGTH BLOCK', 104) + sp(20) + boxW('USE THE MUSCLE<br>YOU HAVE', 72, 'white-space:normal')),
  'EN2-G3': col(boxB('MUSCLE BLOCK', 104) + sp(24) + tri('+ REPS', '+ ACCESSORIES', 'CLOSE TO FAILURE', 70)),
  'EN2-G4': col(flow('STRENGTH', 'MUSCLE', `STRENGTH ${red('↑')}`, 56) + sp(36) + boxB(`MORE MUSCLE TODAY<br>= ${red('MORE WEIGHT TOMORROW')}`, 64, 'white-space:normal')),
  'EN2-G5': col(title('STRONG AND A<br>CRAZY PHYSIQUE', 140) + sp(16) + boxW(`YOU DON'T HAVE TO ${red('CHOOSE')}`, 66)),
  'EN2-G6': cta('PLAN', 'COMMENT'),
};
const CTAS = new Set(['V1-G8', 'V2-G6', 'V3-G6', 'EN1-G8', 'EN2-G6']);

const CSS = `
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1920px;background:transparent;overflow:hidden}
body{font-family:Anton,'Bebas Neue',Impact,sans-serif;color:#fff;-webkit-font-smoothing:antialiased}
.zone{position:absolute;left:0;top:0;width:1080px;height:1150px;display:flex;align-items:center;justify-content:center;padding:170px 40px 40px}
.zone.mid{height:1150px;padding-top:420px}
.col{display:flex;flex-direction:column;align-items:center}
.row{display:flex;align-items:center;justify-content:center;flex-wrap:nowrap}
.r{color:${RED}}
.title{text-align:center;line-height:1.16;letter-spacing:.01em;text-shadow:0 4px 18px rgba(0,0,0,.75),0 2px 4px rgba(0,0,0,.9)}
.box{line-height:1.05;padding:18px 34px 14px;text-align:center;white-space:nowrap;box-shadow:0 10px 30px rgba(0,0,0,.45)}
.box.b{background:#0D0D0D;color:#fff;outline:4px solid #fff;outline-offset:-4px}
.box.w{background:#fff;color:#0D0D0D}
.chip{padding:14px 26px 10px}
.hl{outline:6px solid ${RED};outline-offset:-6px}
.arr{flex:none;filter:drop-shadow(0 2px 6px rgba(0,0,0,.6))}
.card{font-size:74px;padding:34px 50px 28px;display:flex;flex-direction:column;align-items:center;gap:6px}
.cardarrow{display:flex;justify-content:center;padding:4px 0}
.cta{display:flex;flex-direction:column;align-items:center}
.big2{font-size:84px;width:470px;padding:40px 10px 30px}
.sub2,.sub{font-family:Oswald,'Arial Narrow',sans-serif;font-weight:600;font-size:40px;line-height:1.1;margin-top:10px}
.sub{color:#fff;text-align:center;text-shadow:0 2px 8px rgba(0,0,0,.9)}
.sub2{color:#333}
.strk{position:relative;display:inline-block}
.strk:after{content:"";position:absolute;left:-18px;right:-18px;top:54%;height:14px;background:${RED};transform:rotate(-4deg)}
.ok{font-family:Arial,sans-serif;font-size:90px;color:${RED};text-shadow:0 2px 8px rgba(0,0,0,.9)}
.log{background:#fff;color:#0D0D0D;width:760px;padding:26px 40px;box-shadow:0 10px 30px rgba(0,0,0,.45)}
.lt{font-size:60px;border-bottom:5px solid #0D0D0D;padding-bottom:10px;margin-bottom:10px}
.lr{display:flex;justify-content:space-between;font-size:56px;padding:12px 0;border-bottom:2px solid #ccc}
.lh{font-family:Oswald,sans-serif;color:#777}
.tli{display:flex;flex-direction:column;align-items:center}
.svgt{font-family:Anton}
.year{position:relative;display:flex;width:1000px;height:190px;gap:0;background:#0D0D0D;padding:0}
.blk{flex:1;display:flex;align-items:center;justify-content:center;font-size:42px;border:3px solid #0D0D0D}
.blk.g{background:#8C8C8C;color:#0D0D0D}
.blk.wt{background:#fff;color:#0D0D0D}
.blk.off{opacity:1}
.blk.on{opacity:1;outline:10px solid ${RED};outline-offset:-2px;position:relative;z-index:2;font-size:46px}
.ticks{position:absolute;left:0;right:0;bottom:-30px;height:22px}
.ticks i{position:absolute;bottom:0;width:4px;height:22px;margin-left:-2px;background:#fff;box-shadow:0 1px 4px rgba(0,0,0,.8)}
`;

function page(id, inner) {
  const mid = CTAS.has(id);
  return `<!doctype html><html><head><meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Bebas+Neue&family=Oswald:wght@600&display=block" rel="stylesheet">
<style>${CSS}</style></head><body><div class="zone${mid ? ' mid' : ''}">${inner}</div></body></html>`;
}

async function sheet(browser, ids) {
  const cols = 6, tw = 270, th = 480;
  const cells = ids
    .map((id) => `<figure><div class="t"><img src="data:image/png;base64,${fs.readFileSync(path.join(OUT, id + '.png')).toString('base64')}"></div><figcaption>${id}</figcaption></figure>`)
    .join('');
  const html = `<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Anton&display=block" rel="stylesheet"><style>
  body{margin:0;background:#1a1a1a;font-family:Anton,sans-serif;color:#fff;padding:30px;width:${cols * (tw + 20) + 40}px}
  h1{font-size:40px;margin:0 0 20px;letter-spacing:.02em}
  .g{display:grid;grid-template-columns:repeat(${cols},${tw}px);gap:20px}
  figure{margin:0}.t{width:${tw}px;height:${th}px;background:#0D0D0D;position:relative;overflow:hidden;border:1px solid #333}
  .t:after{content:"";position:absolute;left:0;right:0;top:${(1150 / 1920) * th}px;border-top:2px dashed #555}
  img{width:${tw}px;height:${th}px;display:block;position:relative;z-index:1}
  figcaption{font-size:26px;margin-top:6px}</style></head><body><h1>ELIAS · GREEN SCREEN · GRÁFICAS (línea discontinua = y 1150, zona de Elias debajo)</h1><div class="g">${cells}</div></body></html>`;
  const p = await browser.newPage({ deviceScaleFactor: 1 });
  await p.setContent(html, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(__dirname, 'hoja-de-contacto.png'), fullPage: true });
  await p.close();
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  const report = [];
  for (const [id, inner] of Object.entries(GRAFICAS)) {
    const p = await ctx.newPage();
    await p.setContent(page(id, inner), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    // Control: nada fuera del lienzo ni por debajo de y=1150
    const bad = await p.evaluate(() => {
      const out = [];
      document.querySelectorAll('.zone *').forEach((el) => {
        const r = el.getBoundingClientRect();
        if (r.width && (r.left < 0 || r.right > 1080 || r.top < 0 || r.bottom > 1150)) out.push(`${el.className || el.tagName} ${Math.round(r.left)},${Math.round(r.top)}-${Math.round(r.right)},${Math.round(r.bottom)}`);
      });
      return out.slice(0, 3);
    });
    const anton = await p.evaluate(() => document.fonts.check('80px Anton'));
    if (bad.length || !anton) report.push(`${id}: ${anton ? '' : 'SIN ANTON '}${bad.join(' | ')}`);
    await p.screenshot({ path: path.join(OUT, id + '.png'), omitBackground: true });
    await p.close();
  }
  await sheet(browser, Object.keys(GRAFICAS));
  await browser.close();
  console.log(`${Object.keys(GRAFICAS).length} PNG en ${OUT}`);
  console.log(report.length ? 'AVISOS:\n' + report.join('\n') : 'Sin desbordes.');
})();
