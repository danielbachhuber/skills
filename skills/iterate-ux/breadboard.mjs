#!/usr/bin/env node
// Draw a breadboard with tldraw: a box per place, the elements it has to
// include listed inside it, and an arrow from each element that leads
// somewhere, labelled with the element. Writes a draw-tldraw-diagram spec and
// renders it to a PNG and an editable .tldr.
//
//   node breadboard.mjs <breadboard.json> --out <dir>/<name>.png
//
// {
//   "title": "Recipes today",
//   "places": [
//     { "id": "recipes", "name": "Recipes", "col": 0, "row": 0, "elements": [
//       { "text": "Search field", "to": "results" },
//       { "text": "Browse all categories", "to": "browse" },
//       { "text": "Tabs: Meals & dishes, Protein…" },
//       { "text": "Add (+)", "to": "add", "status": "dropped" } ] }
//   ]
// }
//
// `col` and `row` place each box on a grid; "layout": "columns" stacks each
// column instead. A `to` naming no place draws a dashed stub, named by `toName`.
// An element's `status` marks a
// change from today: "new" (green), "moved" (blue), or "dropped" (red, struck).
import { execFileSync } from 'node:child_process'
import { existsSync, readFileSync, writeFileSync } from 'node:fs'
import { homedir } from 'node:os'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const here = dirname(fileURLToPath(import.meta.url))
const args = process.argv.slice(2)
const outIdx = args.indexOf('--out')
const input = args.find((a, i) => !a.startsWith('--') && i !== outIdx + 1)
if (!input || outIdx < 0) {
	console.error('Usage: node breadboard.mjs <breadboard.json> --out <dir>/<name>.png')
	process.exit(1)
}
const out = resolve(args[outIdx + 1])
const bb = JSON.parse(readFileSync(resolve(input), 'utf8'))

const BW = bb.boxWidth ?? 280 // place width
const COL = BW + (bb.gap ?? 220) // room for arrow labels between columns
const LINE = 30
const shapes = []
const add = (s) => shapes.push(s)
const COLORS = { new: 'green', moved: 'blue', dropped: 'red' }

let top = 0
if (bb.title) {
	add({ id: 'title', type: 'text', x: 0, y: 0, text: bb.title, size: 'l' })
	top = 70
}
if (bb.subtitle) {
	add({ id: 'subtitle', type: 'text', x: 0, y: top, w: 900, text: bb.subtitle, size: 's', font: 'sans', color: 'grey' })
	top += 60
}
top += bb.topGap ?? 30 // room for an arrow bent up over the top row

// A destination that isn't a place in the file gets a stub box: a dashed
// place with only its name, in the next column, so one screen's breadboard
// doesn't need every other screen written out.
for (const p of [...bb.places]) {
	for (const e of p.elements) {
		if (e.to && !bb.places.some((q) => q.id === e.to)) {
			bb.places.push({ id: e.to, name: e.toName ?? e.to, elements: [], col: (p.col ?? 0) + 1, row: p.row ?? 0, stub: true })
		}
	}
}

// By default places sit in rows, each as tall as its tallest place. With
// "layout": "columns", each column stacks its places top to bottom instead,
// so destinations sit beside the screen that leads to them.
const destName = (e) => (e.to ? bb.places.find((q) => q.id === e.to)?.name ?? e.to : '')
const linesOf = (e) => Math.ceil(((e.text.length + 2 + (e.to ? destName(e).length + 4 : 0)) * 8.8) / (BW - 28))
const nameH = (p) => 40 * Math.ceil((p.name.length * 15) / (BW - 28))
const heightOf = (p) => 16 + nameH(p) + p.elements.reduce((n, e) => n + linesOf(e), 0) * LINE + 16
const rowH = {}
for (const p of bb.places) rowH[p.row ?? 0] = Math.max(rowH[p.row ?? 0] ?? 0, heightOf(p))
const rowY = (r) => top + Object.keys(rowH).filter((k) => k < r).reduce((sum, k) => sum + rowH[k] + 120, 0)
const stackY = new Map()
const placeY = (p) => {
	if (bb.layout !== 'columns') return rowY(p.row ?? 0)
	const col = p.col ?? 0
	const y = stackY.get(col) ?? top
	stackY.set(col, y + heightOf(p) + (bb.stackGap ?? 60))
	return y
}

const links = []
for (const p of bb.places) {
	const x = (p.col ?? 0) * COL
	const y = placeY(p)
	add({ id: p.id, x, y, w: BW, h: heightOf(p), fill: 'none', color: p.stub ? 'grey' : 'black', dash: p.stub ? 'dashed' : 'draw', overlapOk: true })
	add({ id: `${p.id}-name`, type: 'text', x: x + 14, y: y + 10, w: BW - 28, text: p.name, size: 'm', overlapOk: true })
	add({ id: `${p.id}-rule`, type: 'line', x: x + 14, y: y + 10 + nameH(p), points: [[0, 0], [BW - 28, 0]], color: 'black', overlapOk: true })
	let ey = y + 18 + nameH(p) - LINE
	let prevLines = 1
	p.elements.forEach((e, i) => {
		ey += prevLines * LINE
		prevLines = linesOf(e)
		const id = `${p.id}-e${i}`
		const mark = e.status === 'dropped' ? '✕ ' : e.status === 'new' ? '+ ' : ''
		add({ id, type: 'text', x: x + 14, y: ey, w: BW - 28, text: mark + e.text + (e.to ? `  → ${bb.places.find((q) => q.id === e.to)?.name ?? e.to}` : ''), size: 's', font: 'sans', color: COLORS[e.status] ?? 'black', overlapOk: true })
		if (e.to) {
			if (e.status !== 'dropped') links.push({ from: p.id, to: e.to, label: e.label ?? e.text, status: e.status })
		}
	})
}

// One arrow per pair of places, labelled with every element that leads
// there. A pair linked both ways gets two arrows bent apart.
const pairs = new Map()
for (const l of links) {
	const key = `${l.from}>${l.to}`
	if (!pairs.has(key)) pairs.set(key, { ...l, labels: [] })
	if (!pairs.get(key).labels.includes(l.label)) pairs.get(key).labels.push(l.label)
}
for (const [key, l] of pairs) {
	const both = pairs.has(`${l.to}>${l.from}`)
	add({
		id: `link-${key.replace('>', '-')}`,
		from: l.from,
		to: l.to,
		text: l.labels.join(', '),
		size: 's',
		font: 'sans',
		color: COLORS[l.status] ?? 'grey',
		bend: (bb.bends ?? {})[key] ?? (both ? 40 : 0),
	})
}

const specPath = out.replace(/\.png$/i, '') + '.spec.json'
writeFileSync(specPath, JSON.stringify({ defaults: { font: 'draw', size: 'm', fill: 'none', color: 'black' }, shapes }, null, 1))
const renderer = [join(here, '..', 'draw-tldraw-diagram', 'render.mjs'), join(homedir(), '.claude/skills/draw-tldraw-diagram/render.mjs')].find(existsSync)
if (!renderer) throw new Error('draw-tldraw-diagram not found beside this skill or in ~/.claude/skills')
execFileSync('node', [renderer, specPath, '--out', out, '--pixel-ratio', '1.5'], { stdio: 'inherit' })
