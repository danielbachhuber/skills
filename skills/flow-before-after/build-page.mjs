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
const widths = flow.widths?.length ? flow.widths : [390]
const latestRound = Math.max(0, ...flow.sections.flatMap((s) => s.screens.map((sc) => sc.round ?? 0)))

const esc = (s = '') =>
	String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c])
// Captions allow `code` and **bold**, nothing else.
const inline = (s = '') =>
	esc(s)
		.replace(/`([^`]+)`/g, '<code>$1</code>')
		.replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>')
const slug = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')

const missing = []
const file = (base, w) => `${base}@${w}.png`
const check = (base) => {
	for (const w of widths) if (!existsSync(join(dir, file(base, w)))) missing.push(file(base, w))
}

// A side is a base name ("cart-after"), null for "didn't exist", or an object
// { base, label } / { none: "text", label }.
function side(value, label) {
	if (value == null || value === false) value = { none: label === 'Before' ? 'Didn’t exist before' : 'Removed' }
	if (typeof value === 'string') value = { base: value }
	const name = esc(value.label ?? label)
	if (value.none) return `<figure class="col"><figcaption>${name}</figcaption><div class="none">${esc(value.none)}</div></figure>`
	check(value.base)
	const src = file(value.base, widths[0])
	return `<figure class="col${label === 'Before' ? ' before' : ''}"><figcaption>${name}</figcaption><a href="${esc(src)}" data-base="${esc(value.base)}"><img data-base="${esc(value.base)}" src="${esc(src)}" loading="lazy" alt="${esc(value.base)}"></a></figure>`
}

function screen(sc) {
	const afters = Array.isArray(sc.after) ? sc.after : [sc.after]
	const isNew = latestRound > 0 && sc.round === latestRound
	const badge = isNew ? ` <span class="badge">Updated, round ${latestRound}</span>` : ''
	const id = slug(sc.id ?? sc.title)
	return `<section class="screen${isNew ? ' fresh' : ''}" id="${id}"><h3><a href="#${id}">${esc(sc.title)}</a>${badge}</h3>${sc.caption ? `<p class="cap">${inline(sc.caption)}</p>` : ''}<div class="pair">${side(sc.before, 'Before')}${afters.map((a, i) => side(a, afters.length > 1 ? `After ${String.fromCharCode(65 + i)}` : 'After')).join('')}</div></section>`
}

const nav = flow.sections.map((s, i) => `<a href="#${slug(s.title)}">${i + 1}. ${esc(s.title)}</a>`).join('')
const body = flow.sections
	.map(
		(s, i) =>
			`<h2 id="${slug(s.title)}">${i + 1}. ${esc(s.title)}</h2>${s.caption ? `<p class="cap">${inline(s.caption)}</p>` : ''}${s.screens.map(screen).join('')}`,
	)
	.join('\n')
const freshCount = flow.sections.flatMap((s) => s.screens).filter((sc) => latestRound > 0 && sc.round === latestRound).length
const buttons = widths.map((w, i) => `<button data-w="${w}"${i === 0 ? ' class="on"' : ''}>${w}</button>`).join('')

const html = `<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>${esc(flow.title)}</title>
<style>
body{font:15px/1.5 -apple-system,system-ui,sans-serif;margin:0;padding:24px 32px;color:#1f2a24;background:#f6f5f2;--w:${widths[0]}px}
h1{font-size:22px;margin:0 0 4px} h2{font-size:18px;margin:40px 0 4px;border-top:1px solid #ddd;padding-top:20px}
h3{font-size:15px;margin:24px 0 4px} h3 a{color:inherit;text-decoration:none} p.cap{margin:0 0 8px;color:#555;max-width:90ch}
nav{display:flex;flex-wrap:wrap;gap:4px 16px;margin:8px 0;font-size:14px}
.bar{position:sticky;top:0;background:#f6f5f2;padding:8px 0;z-index:1;display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.bar button{font:inherit;padding:3px 12px;border:1px solid #bbb;border-radius:6px;background:#fff;cursor:pointer} .bar button.on{background:#1f2a24;color:#fff;border-color:#1f2a24}
.pair{display:flex;gap:16px;align-items:flex-start;overflow-x:auto} figure.col{margin:0;flex:0 0 min(calc(var(--w) + 18px),calc((100vw - 96px) / var(--n,2)));background:#fff;border-radius:8px;padding:8px;box-sizing:border-box}
figcaption{font-size:13px;font-weight:600;color:#666;margin-bottom:6px} figure.before figcaption{color:#8a6d3b}
img{width:100%;height:auto;border:1px solid #e5e5e5;border-radius:4px;display:block}
.none{padding:40px 12px;text-align:center;color:#999;border:1px dashed #ccc;border-radius:4px}
.badge{font-size:12px;font-weight:600;background:#fde8c8;color:#7a4b00;border-radius:4px;padding:1px 6px;margin-left:6px}
body.only-fresh .screen:not(.fresh){display:none}
</style>
<h1>${esc(flow.title)}</h1>
${flow.caption ? `<p class="cap">${inline(flow.caption)}</p>` : ''}
<nav>${nav}</nav>
<div class="bar">Width: ${buttons}${freshCount ? `<label style="margin-left:12px"><input type="checkbox" id="fresh"> Only round ${latestRound} (${freshCount})</label>` : ''}</div>
${body}
<script>
document.querySelectorAll('.pair').forEach(p=>p.style.setProperty('--n',p.children.length))
document.querySelectorAll('.bar button').forEach(b=>b.onclick=()=>{document.body.style.setProperty('--w',b.dataset.w+'px');document.querySelectorAll('.bar button').forEach(x=>x.classList.toggle('on',x===b));document.querySelectorAll('[data-base]').forEach(e=>{const f=e.dataset.base+'@'+b.dataset.w+'.png';e.tagName==='A'?e.href=f:e.src=f})})
const f=document.getElementById('fresh');if(f)f.onchange=()=>document.body.classList.toggle('only-fresh',f.checked)
</script>
`

writeFileSync(join(dir, 'index.html'), html)
const screens = flow.sections.reduce((n, s) => n + s.screens.length, 0)
console.log(`Wrote ${join(dir, 'index.html')}: ${flow.sections.length} sections, ${screens} screens, widths ${widths.join(', ')}`)
if (missing.length) {
	console.log(`Missing ${missing.length} screenshot(s):`)
	for (const m of [...new Set(missing)]) console.log(`  ${m}`)
	process.exitCode = 2
}
