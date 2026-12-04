#!/usr/bin/env node
// Build index.html for a flow's before and after screenshots from flow.json.
//
//   node build-page.mjs <dir>/flow.json
//
// Writes <dir>/index.html next to flow.json and prints any screenshot the
// manifest names that is missing on disk. Image paths are relative to <dir>.
// See SKILL.md for the manifest format.

import { readFileSync, writeFileSync, existsSync } from 'node:fs'
import { dirname, join } from 'node:path'

const manifestPath = process.argv[2]
if (!manifestPath) {
	console.error('usage: node build-page.mjs <dir>/flow.json')
	process.exit(1)
}
const dir = dirname(manifestPath)
const flow = JSON.parse(readFileSync(manifestPath, 'utf8'))
const pageWidths = flow.widths?.length ? flow.widths : [390]
const pattern = flow.pattern ?? '{base}@{w}.png'
const screens = flow.sections.flatMap((s) => s.screens)
const latestRound = Math.max(0, ...screens.map((sc) => sc.round ?? 0))

// How wide each device width is shown, before the page's size control scales
// it. Capped so a before and two or three variations fit on a laptop screen.
const display = (w) => flow.display?.[w] ?? (w <= 480 ? 280 : w <= 900 ? 360 : 520)

const esc = (s = '') =>
	String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c])
// Captions allow `code` and **bold**, nothing else.
const inline = (s = '') =>
	esc(s)
		.replace(/`([^`]+)`/g, '<code>$1</code>')
		.replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>')
const slug = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')
const file = (base, w) => pattern.replaceAll('{base}', base).replaceAll('{w}', String(w))

// Turn a screen's before/after into columns: [{ label, base } | { label, none }].
// before: "name" | null | { base, label } | { none, label }
// after:  the same, or an array of them for variations (After A, B, C...)
function columns(sc) {
	const norm = (v, fallback, missingText) => {
		if (v == null || v === false) return { label: fallback, none: missingText }
		if (typeof v === 'string') return { label: fallback, base: v }
		return { label: v.label ?? fallback, base: v.base, none: v.none }
	}
	const afters = Array.isArray(sc.after) ? sc.after : [sc.after]
	return [
		{ ...norm(sc.before, 'Before', 'Didn’t exist before'), before: true },
		...afters.map((a, i) => norm(a, afters.length > 1 ? `After ${String.fromCharCode(65 + i)}` : 'After', 'Removed')),
	]
}

const missing = []
const labels = new Set()

function figure(col, w) {
	labels.add(col.label)
	const head = `<figcaption>${esc(col.label)}</figcaption>`
	const cls = `col${col.before ? ' before' : ''}`
	const attrs = `class="${cls}" data-label="${esc(col.label)}" style="--dw:${display(w)}px"`
	if (col.none) return `<figure ${attrs}>${head}<div class="none">${esc(col.none)}</div></figure>`
	const src = file(col.base, w)
	if (!existsSync(join(dir, src))) {
		missing.push(src)
		return `<figure ${attrs}>${head}<div class="none miss">Not captured: ${esc(src)}</div></figure>`
	}
	return `<figure ${attrs}>${head}<a class="shot" href="${esc(src)}" target="_blank"><img src="${esc(src)}" loading="lazy" alt="${esc(col.label)} at ${w}"></a></figure>`
}

function screen(sc) {
	const id = slug(sc.id ?? sc.title)
	const fresh = latestRound > 0 && sc.round === latestRound
	const badge = fresh ? ` <span class="badge">Updated, round ${latestRound}</span>` : ''
	const widths = sc.widths ?? pageWidths
	const cols = columns(sc)
	const rows = widths
		.map((w) => `<div class="row" data-w="${w}"><div class="wlabel">${w}</div>${cols.map((c) => figure(c, w)).join('')}</div>`)
		.join('')
	return `<section class="screen${fresh ? ' fresh' : ''}" id="${id}"><h3><a href="#${id}">${esc(sc.title)}</a>${badge}</h3>${sc.caption ? `<p class="cap">${inline(sc.caption)}</p>` : ''}${rows}</section>`
}

const nav = flow.sections.map((s, i) => `<a href="#${slug(s.title)}">${i + 1}. ${esc(s.title)}</a>`).join('')
const body = flow.sections
	.map(
		(s, i) =>
			`<h2 id="${slug(s.title)}">${i + 1}. ${esc(s.title)}</h2>${s.caption ? `<p class="cap">${inline(s.caption)}</p>` : ''}${s.screens.map(screen).join('')}`,
	)
	.join('\n')
const freshCount = screens.filter((sc) => latestRound > 0 && sc.round === latestRound).length

const allWidths = [...new Set([...pageWidths, ...screens.flatMap((sc) => sc.widths ?? [])])].sort((a, b) => a - b)
const widthButtons = ['all', ...allWidths]
	.map((w, i) => `<button data-w="${w}"${i === 0 ? ' class="on"' : ''}>${w === 'all' ? 'All' : w}</button>`)
	.join('')
const sizeButtons = [['S', 0.75], ['M', 1], ['L', 1.4]]
	.map(([n, s]) => `<button data-s="${s}"${n === 'M' ? ' class="on"' : ''}>${n}</button>`)
	.join('')
const labelBoxes =
	labels.size > 2
		? `<span class="grp">Show: ${[...labels].map((l) => `<label><input type="checkbox" data-label="${esc(l)}" checked> ${esc(l)}</label>`).join(' ')}</span>`
		: ''

const html = `<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>${esc(flow.title)}</title>
<style>
body{font:15px/1.5 -apple-system,system-ui,sans-serif;margin:0;padding:24px 32px;color:#1f2a24;background:#f6f5f2;--s:1}
h1{font-size:22px;margin:0 0 4px} h2{font-size:18px;margin:40px 0 4px;border-top:1px solid #ddd;padding-top:20px}
h3{font-size:15px;margin:28px 0 4px} h3 a{color:inherit;text-decoration:none} p.cap{margin:0 0 8px;color:#555;max-width:90ch}
nav{display:flex;flex-wrap:wrap;gap:4px 16px;margin:8px 0;font-size:14px}
.bar{position:sticky;top:0;background:#f6f5f2;padding:8px 0;z-index:1;display:flex;gap:6px 18px;align-items:center;flex-wrap:wrap;font-size:14px;border-bottom:1px solid #e4e1da}
.grp{display:inline-flex;gap:4px;align-items:center} .grp label{margin-right:8px}
.bar button{font:inherit;padding:2px 10px;border:1px solid #bbb;border-radius:6px;background:#fff;cursor:pointer} .bar button.on{background:#1f2a24;color:#fff;border-color:#1f2a24}
.row{display:flex;gap:14px;align-items:flex-start;overflow-x:auto;padding-bottom:10px}
.wlabel{flex:0 0 40px;font-size:12px;color:#888;padding-top:26px;text-align:right}
figure.col{margin:0;flex:0 0 auto;width:calc(var(--dw) * var(--s));background:#fff;border-radius:8px;padding:8px}
figcaption{font-size:13px;font-weight:600;color:#666;margin-bottom:6px} figure.before figcaption{color:#8a6d3b}
a.shot{display:block;max-height:calc(var(--dw) * var(--s) * var(--tall,2.2));overflow-y:auto;border-radius:4px} img{width:100%;height:auto;border:1px solid #e5e5e5;border-radius:4px;display:block}
.none{padding:40px 12px;text-align:center;color:#999;border:1px dashed #ccc;border-radius:4px} .miss{color:#b3261e;border-color:#e3a39e;font-size:12px;word-break:break-all}
.badge{font-size:12px;font-weight:600;background:#fde8c8;color:#7a4b00;border-radius:4px;padding:1px 6px;margin-left:6px}
body.only-fresh .screen:not(.fresh){display:none}
</style>
<h1>${esc(flow.title)}</h1>
${flow.caption ? `<p class="cap">${inline(flow.caption)}</p>` : ''}
<nav>${nav}</nav>
<div class="bar"><span class="grp">Width: ${widthButtons}</span><span class="grp">Size: ${sizeButtons}</span>${labelBoxes}${freshCount ? `<label><input type="checkbox" id="fresh"> Only round ${latestRound} (${freshCount})</label>` : ''}</div>
${body}
<script>
const $$=s=>[...document.querySelectorAll(s)]
const pick=(sel,b)=>$$(sel).forEach(x=>x.classList.toggle('on',x===b))
$$('.bar button[data-w]').forEach(b=>b.onclick=()=>{pick('.bar button[data-w]',b);$$('.row').forEach(r=>r.hidden=b.dataset.w!=='all'&&r.dataset.w!==b.dataset.w)})
$$('.bar button[data-s]').forEach(b=>b.onclick=()=>{pick('.bar button[data-s]',b);document.body.style.setProperty('--s',b.dataset.s)})
$$('.bar input[data-label]').forEach(c=>c.onchange=()=>$$('figure[data-label]').forEach(f=>{if(f.dataset.label===c.dataset.label)f.hidden=!c.checked}))
const f=document.getElementById('fresh');if(f)f.onchange=()=>document.body.classList.toggle('only-fresh',f.checked)
</script>
`

writeFileSync(join(dir, 'index.html'), html)
console.log(
	`Wrote ${join(dir, 'index.html')}: ${flow.sections.length} sections, ${screens.length} screens, widths ${allWidths.join(', ')}, columns ${[...labels].join(', ')}`,
)
if (missing.length) {
	console.log(`Missing ${missing.length} screenshot(s):`)
	for (const m of [...new Set(missing)]) console.log(`  ${m}`)
	process.exitCode = 2
}
