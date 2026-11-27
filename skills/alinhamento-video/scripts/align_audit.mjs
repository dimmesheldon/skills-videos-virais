#!/usr/bin/env node
// Auditoria de alinhamento para composições HyperFrames (vídeo vertical 1080x1920 por padrão).
// Mede a caixa REAL (tinta do texto, não a div) de cada texto/objeto visível em cada instante
// e aponta: fora do eixo central, bordas esquerdas quase-iguais (desalinhadas por poucos px),
// grupos lado a lado desalinhados verticalmente e elementos fora da área segura.
//
// Uso:
//   node align_audit.mjs <projeto-id|url> --at 1,3.5,6 [--axis 540] [--tol 6] [--json]
//   (o preview precisa estar rodando: npx hyperframes preview --background)
import { createRequire } from 'module';
import { readdirSync, existsSync } from 'fs';
import { homedir } from 'os';
import { join } from 'path';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
const target = args.find((a) => !a.startsWith('--') && args[args.indexOf(a) - 1]?.startsWith('--') !== true) || '';
const port = opt('port', '3003');
const url = target.startsWith('http') ? target : `http://127.0.0.1:${port}/api/projects/${target}/preview`;
const times = (opt('at', '1') || '1').split(',').map(Number);
const W = Number(opt('width', 1080)), H = Number(opt('height', 1920));
const AXIS = Number(opt('axis', W / 2));
const TOL = Number(opt('tol', 6));
const SAFE = { left: Number(opt('safe-left', 60)), right: Number(opt('safe-right', W - 60)), top: Number(opt('safe-top', 220)), bottom: Number(opt('safe-bottom', 1500)) };
const asJson = args.includes('--json');

function findPuppeteer() {
  const base = join(homedir(), '.npm/_npx');
  for (const d of existsSync(base) ? readdirSync(base) : []) {
    const p = join(base, d, 'node_modules/puppeteer-core');
    if (existsSync(p)) return createRequire(join(base, d, 'node_modules/'))('puppeteer-core');
  }
  throw new Error('puppeteer-core não encontrado (rode qualquer comando npx hyperframes antes).');
}
function findChrome() {
  if (process.env.CHROME) return process.env.CHROME;
  const base = join(homedir(), '.cache/hyperframes/chrome/chrome-headless-shell');
  for (const v of existsSync(base) ? readdirSync(base) : []) {
    for (const sub of readdirSync(join(base, v))) {
      const exe = join(base, v, sub, 'chrome-headless-shell');
      if (existsSync(exe)) return exe;
    }
  }
  throw new Error('chrome-headless-shell não encontrado; defina CHROME=/caminho/do/chrome');
}

const puppeteer = findPuppeteer();
const browser = await puppeteer.launch({ executablePath: findChrome(), args: ['--no-sandbox'] });
const page = await browser.newPage();
await page.setViewport({ width: W, height: H });
await page.goto(url, { waitUntil: 'networkidle0', timeout: 60000 });
await page.waitForFunction(() => window.__player && typeof window.__player.seek === 'function', { timeout: 30000 });
await new Promise((r) => setTimeout(r, 1500));

const report = [];
for (const t of times) {
  await page.evaluate(async (t) => {
    const pl = window.__player;
    if (pl.enableRenderMode) { try { pl.enableRenderMode(); } catch {} }
    if (pl.renderSeek) { await pl.renderSeek(t); } else { pl.seek(t); }
    if (window.__hfWaitForSeekCompletion) { try { await window.__hfWaitForSeekCompletion(); } catch {} }
  }, t);
  await new Promise((r) => setTimeout(r, 400));
  const items = await page.evaluate(() => {
    const vis = (el) => {
      let o = 1;
      for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
        const cs = getComputedStyle(e);
        if (cs.display === 'none' || cs.visibility === 'hidden') return 0;
        o *= parseFloat(cs.opacity || '1');
      }
      return o;
    };
    const name = (el) => el.id ? '#' + el.id : el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).join('.') : '');
    const out = [];
    // Blocos de texto: o menor elemento que contém texto direto; caixa = tinta do texto (Range)
    const seen = new Set();
    document.querySelectorAll('body *').forEach((el) => {
      if (['SCRIPT', 'STYLE', 'TEMPLATE'].includes(el.tagName)) return;
      const direct = [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
      if (!direct) return;
      // sobe até o bloco (display block/flex) para avaliar a linha inteira
      let blk = el;
      while (blk.parentElement && getComputedStyle(blk).display.startsWith('inline')) blk = blk.parentElement;
      if (seen.has(blk)) return; seen.add(blk);
      if (vis(blk) < 0.15) return;
      const r = document.createRange(); r.selectNodeContents(blk);
      const rects = [...r.getClientRects()].filter((q) => q.width > 1 && q.height > 1);
      if (!rects.length) return;
      const box = rects.reduce((a, q) => ({ l: Math.min(a.l, q.left), r: Math.max(a.r, q.right), t: Math.min(a.t, q.top), b: Math.max(a.b, q.bottom) }), { l: 1e9, r: -1e9, t: 1e9, b: -1e9 });
      const cs = getComputedStyle(blk);
      const bb = blk.getBoundingClientRect();
      out.push({ kind: 'texto', sel: name(blk), text: (blk.innerText || blk.textContent).trim().replace(/\s+/g, ' ').slice(0, 40), align: cs.textAlign, boxCx: (bb.left + bb.right) / 2, ...box });
    });
    // Objetos: imagens, vídeos emoldurados, cartões (fundo opaco ou borda) menores que a tela
    document.querySelectorAll('img, video, div').forEach((el) => {
      const rr = el.getBoundingClientRect();
      if (rr.width < 40 || rr.height < 40 || (rr.width > 1000 && rr.height > 1800)) return;
      const cs = getComputedStyle(el);
      const isObj = el.tagName !== 'DIV' || (cs.backgroundColor !== 'rgba(0, 0, 0, 0)' && !cs.backgroundColor.endsWith(', 0)')) || parseFloat(cs.borderTopWidth) > 0 || cs.borderRadius === '50%';
      if (!isObj || vis(el) < 0.15) return;
      if (el.closest('video') && el.tagName !== 'VIDEO') return;
      out.push({ kind: 'objeto', sel: name(el), text: '', align: '', l: rr.left, r: rr.right, t: rr.top, b: rr.bottom });
    });
    return out;
  });

  // descarta objetos que estão dentro de outro objeto medido com a mesma caixa (ex.: vídeo dentro da moldura)
  const issues = [];
  const cx = (i) => (i.l + i.r) / 2;
  for (const i of items) {
    i.cx = Math.round(cx(i)); i.w = Math.round(i.r - i.l);
    const d = i.cx - AXIS;
    // texto: centralizado E a caixa dele está no eixo (texto centralizado dentro de um selo/coluna lateral não conta)
    // objeto: só blocos grandes (>= 50% da largura) quase no eixo (cards, molduras)
    const centered = i.kind === 'texto' ? (i.align === 'center' && Math.abs(i.boxCx - AXIS) < 120) : (i.w >= W * 0.5 && Math.abs(d) < 120);
    if (centered && Math.abs(d) > TOL) issues.push({ t, tipo: 'fora do eixo', sel: i.sel, text: i.text, det: `centro x=${i.cx} (eixo ${AXIS}, desvio ${d > 0 ? '+' : ''}${d}px)` });
    if (i.l < SAFE.left - 1 || i.r > SAFE.right + 1 || i.t < SAFE.top - 1 || i.b > SAFE.bottom + 1) {
      if (i.kind === 'texto') issues.push({ t, tipo: 'fora da área segura', sel: i.sel, text: i.text, det: `caixa ${Math.round(i.l)}–${Math.round(i.r)} x ${Math.round(i.t)}–${Math.round(i.b)}` });
    }
  }
  // bordas esquerdas/direitas quase iguais (diferença 1..12px) = desalinhamento visível
  const overlap = (A, B) => !(A.r <= B.l || B.r <= A.l || A.b <= B.t || B.b <= A.t);
  const vgap = (A, B) => Math.max(0, Math.max(A.t, B.t) - Math.min(A.b, B.b));
  for (let a = 0; a < items.length; a++) for (let b = a + 1; b < items.length; b++) {
    const A = items[a], B = items[b];
    // só compara vizinhos empilhados (até 140px de distância vertical), que não se sobrepõem
    // e que pertencem ao mesmo tipo (texto×texto ou objeto×objeto)
    if (A.kind !== B.kind || overlap(A, B) || vgap(A, B) > 140) continue;
    for (const [edge, label] of [['l', 'esquerda'], ['r', 'direita']]) {
      const diff = Math.abs(A[edge] - B[edge]);
      // borda esquerda: só entre blocos alinhados à esquerda; borda direita: só entre alinhados à direita
      // (o final irregular de textos alinhados à esquerda é natural e não conta)
      const al = (X) => X.kind === 'objeto' ? 'obj' : (X.align === 'right' || X.align === 'end') ? 'right' : (X.align === 'center' ? 'center' : 'left');
      const want = edge === 'l' ? 'left' : 'right';
      const ok = (al(A) === want || al(A) === 'obj') && (al(B) === want || al(B) === 'obj');
      if (ok && diff >= 2 && diff <= 12)
        issues.push({ t, tipo: `borda ${label} quase igual`, sel: `${A.sel} × ${B.sel}`, text: `${A.text || A.kind} / ${B.text || B.kind}`, det: `${Math.round(A[edge])} vs ${Math.round(B[edge])} (${Math.round(diff)}px)` });
    }
    // centros quase iguais em x (2..12px) entre elementos empilhados
    const dc = Math.abs(A.cx - B.cx);
    const bothCentered = (A.kind === 'objeto' || A.align === 'center') && (B.kind === 'objeto' || B.align === 'center');
    if (bothCentered && dc > TOL && dc <= 12) issues.push({ t, tipo: 'centros quase iguais', sel: `${A.sel} × ${B.sel}`, text: `${A.text || A.kind} / ${B.text || B.kind}`, det: `${A.cx} vs ${B.cx} (${dc}px)` });
  }
  report.push({ t, items: items.map(({ kind, sel, text, l, r, t: top, b, cx, w }) => ({ kind, sel, text, l: Math.round(l), r: Math.round(r), top: Math.round(top), bottom: Math.round(b), cx, w })), issues });
}
await browser.close();

if (asJson) { console.log(JSON.stringify(report, null, 1)); process.exit(0); }
let total = 0;
for (const r of report) {
  console.log(`\n=== t=${r.t}s — eixo central x=${AXIS} ===`);
  for (const i of r.items) console.log(`  ${i.kind.padEnd(6)} ${i.sel.slice(0, 34).padEnd(34)} x ${String(i.l).padStart(4)}–${String(i.r).padEnd(4)} centro ${String(i.cx).padStart(4)}  y ${String(i.top).padStart(4)}–${String(i.bottom).padEnd(4)} ${i.text}`);
  if (r.issues.length) { console.log('  PROBLEMAS:'); for (const p of r.issues) console.log(`   ⚠ ${p.tipo}: ${p.sel} "${p.text}" → ${p.det}`); }
  total += r.issues.length;
}
console.log(`\n${total} problema(s) de alinhamento.`);
process.exit(total ? 1 : 0);
