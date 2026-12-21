#!/usr/bin/env node
// Lay out a flow as a tldraw canvas: one row (lane) per mode or path, each
// step a real screenshot or a rough sketch, arrows labelled with the tap or
// typing that leads to the next step, findings as notes under the step they're
// about, and a table of counts at the bottom. Writes a draw-tldraw-diagram spec
// and renders it to a PNG and a .tldr.
//
//   node canvas.mjs <flow.json> --out <dir>/<name>.png
//
// See SKILL.md ("The canvas file") for the format. Needs draw-tldraw-diagram
// beside this skill (or at ~/.claude/skills/draw-tldraw-diagram), network
// access for tldraw's fonts, and Google Chrome.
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
	console.error('Usage: node canvas.mjs <flow.json> --out <dir>/<name>.png')
	process.exit(1)
}
const flowPath = resolve(input)
const out = resolve(args[outIdx + 1])
const flow = JSON.parse(readFileSync(flowPath, 'utf8'))

const SW = flow.screen?.w ?? 200 // screen width
const SH = flow.screen?.h ?? 400 // screen height
const GAP = flow.gap ?? 170 // room between screens for the arrow's label
const NOTE_W = SW + GAP - 30
const CH = 8.6 // rough width of a character at size s in the sans font

const shapes = []
let y = 0
const add = (s) => shapes.push(s)
const width = (text) => Math.max(...String(text).split('\n').map((l) => l.length)) * CH + 24

add({ id: 'title', type: 'text', x: 0, y, text: flow.title, size: 'xl' })
y += 70
if (flow.subtitle) {
	add({ id: 'subtitle', type: 'text', x: 0, y, w: flow.subtitleWidth ?? 1100, text: flow.subtitle, size: 's', color: 'grey', font: 'sans' })
	y += 30 + 22 * Math.ceil(flow.subtitle.length / 140)
}

// A box with a label laid over it as its own text shape, so tldraw never
// grows the box or wraps the label to fit its padding.
function boxText(id, x, y, w, h, text, style = {}) {
	add({ id, x, y, w, h, fill: 'none', color: 'grey', overlapOk: true, ...style, text: '' })
	add({ id: `${id}-t`, type: 'text', x: x + 12, y: y + h / 2 - 13, text, size: 's', font: 'sans', color: style.textColor ?? 'black', overlapOk: true })
}

// A rough screen: a frame of rows, drawn top to bottom.
//   "# Title"          heading
//   "[Search…]"        a text field
//   "(All) (Dinners*)" chips, * picked
//   "Meals | Protein*" tabs, * picked
//   "= Done shopping"  a button
//   "~ Produce"        a section heading
//   "- Bananas"        a row in a list
//   "> grey note"      small grey text
//   "■ dark band text" a dark band across the screen
function sketch(id, x, y0, rows) {
	add({ id, x, y: y0, w: SW, h: SH, fill: 'none', dash: 'draw', color: 'black', overlapOk: true })
	let ry = y0 + 14
	const pad = 12
	const inner = SW - pad * 2
	rows.forEach((raw, i) => {
		const rid = `${id}-r${i}`
		const r = String(raw)
		if (r.startsWith('# ')) {
			add({ id: rid, type: 'text', x: x + pad, y: ry, w: inner, text: r.slice(2), size: 'm', overlapOk: true })
			ry += 40 * Math.ceil((r.length - 2) * 15 / inner)
		} else if (r.startsWith('[')) {
			boxText(rid, x + pad, ry, inner, 40, r.slice(1, -1), { textColor: 'grey' })
			ry += 50
		} else if (r.startsWith('(')) {
			let cx = x + pad
			for (const [j, m] of [...r.matchAll(/\(([^)]*)\)/g)].entries()) {
				const picked = m[1].includes('*')
				const label = m[1].replace('*', '')
				const w = Math.min(width(label) + 4, inner)
				if (cx + w > x + pad + inner) { cx = x + pad; ry += 40 }
				boxText(`${rid}-${j}`, cx, ry, w, 34, label, { geo: 'oval', fill: picked ? 'solid' : 'none', color: picked ? 'orange' : 'grey' })
				cx += w + 6
			}
			ry += 40
		} else if (r.includes(' | ')) {
			let cx = x + pad
			for (const [j, t] of r.split(' | ').entries()) {
				const picked = t.endsWith('*')
				const label = picked ? t.slice(0, -1) : t
				const w = width(label) - 10
				add({ id: `${rid}-${j}`, type: 'text', x: cx, y: ry, text: label, size: 's', color: picked ? 'orange' : 'grey', overlapOk: true })
				if (picked) add({ id: `${rid}-${j}-u`, type: 'line', x: cx, y: ry + 28, points: [[0, 0], [w - 10, 0]], color: 'orange', overlapOk: true })
				cx += w
			}
			ry += 40
		} else if (r.startsWith('= ')) {
			boxText(rid, x + pad, ry, inner, 40, r.slice(2), { fill: 'solid', color: 'orange' })
			ry += 50
		} else if (r.startsWith('■ ')) {
			boxText(rid, x, ry - 6, SW, 44, r.slice(2), { fill: 'solid', color: 'green' })
			ry += 48
		} else if (r.startsWith('~ ')) {
			add({ id: rid, type: 'text', x: x + pad, y: ry, text: r.slice(2), size: 's', font: 'sans', overlapOk: true })
			ry += 30
		} else if (r.startsWith('> ')) {
			add({ id: rid, type: 'text', x: x + pad, y: ry, w: inner, text: r.slice(2), size: 's', color: 'grey', font: 'sans', overlapOk: true })
			ry += 26 * Math.ceil(width(r) / inner)
		} else {
			const text = r.replace(/^- /, '')
			add({ id: rid, type: 'text', x: x + pad + 6, y: ry, w: inner - 6, text, size: 's', font: 'sans', overlapOk: true })
			add({ id: `${rid}-l`, type: 'line', x: x + pad, y: ry + 30, points: [[0, 0], [inner, 0]], color: 'grey', dash: 'solid', overlapOk: true })
			ry += 38
		}
	})
	if (ry > y0 + SH) console.error(`Screen "${id}" has more rows than fit; they run past its bottom edge.`)
}

for (const [li, lane] of flow.lanes.entries()) {
	add({ id: `lane${li}`, type: 'text', x: 0, y, text: lane.title, size: 'l' })
	if (lane.counts) add({ id: `lane${li}-c`, type: 'text', x: 0, y: y + 58, text: lane.counts, size: 's', color: 'blue', font: 'sans' })
	y += lane.counts ? 104 : 64
	const top = y
	let tallest = SH
	lane.steps.forEach((step, si) => {
		const x = si * (SW + GAP)
		if (step.caption) add({ id: `${step.id}-cap`, type: 'text', x, y: top, w: SW, text: step.caption, size: 's', font: 'sans', color: 'grey' })
		const sy = top + (step.caption ? 26 * Math.ceil(width(step.caption) / SW) + 6 : 0)
		if (step.image) {
			add({ id: step.id, type: 'image', x, y: sy, w: SW, src: resolve(dirname(flowPath), step.image.replace(/^~(?=\/)/, homedir())), crop: step.crop, alt: step.caption ?? '' })
			const file = resolve(dirname(flowPath), step.image.replace(/^~(?=\/)/, homedir()))
			const buf = readFileSync(file)
			const [iw, ih] = step.crop ? [step.crop.w, step.crop.h] : buf.readUInt32BE(0) === 0x89504e47 ? [buf.readUInt32BE(16), buf.readUInt32BE(20)] : [SW, SH]
			const h = (SW * ih) / iw
			tallest = Math.max(tallest, sy - top + h)
		} else {
			sketch(step.id, x, sy, step.sketch ?? [])
			tallest = Math.max(tallest, sy - top + SH)
		}
		if (si > 0 && step.tap) add({ from: lane.steps[si - 1].id, to: step.id, text: step.tap, size: 's', color: 'black' })
	})
	y = top + tallest + 30
	// Notes sit under the step they're about.
	const notes = (flow.notes ?? []).filter((n) => lane.steps.some((s) => s.id === n.at))
	let notesH = 0
	for (const [ni, n] of notes.entries()) {
		const si = lane.steps.findIndex((s) => s.id === n.at)
		const lines = Math.ceil((n.text.length * 9.6) / (NOTE_W - 40))
		const h = 28 * lines + 40
		add({ id: `note-${li}-${ni}`, x: si * (SW + GAP), y, w: NOTE_W, h, text: n.text, size: 's', font: 'sans', fill: 'solid', color: n.color ?? 'yellow', align: 'start', verticalAlign: 'start' })
		notesH = Math.max(notesH, h)
	}
	y += notesH + (notesH ? 60 : 30)
}

// Counts: a table of rows (tasks or households) by columns (today, option).
if (flow.counts) {
	const { columns, rows, title } = flow.counts
	if (title) { add({ id: 'counts-t', type: 'text', x: 0, y, text: title, size: 'l' }); y += 56 }
	const firstW = flow.counts.firstWidth ?? 330
	const colW = flow.counts.columnWidth ?? 300
	const rowH = flow.counts.rowHeight ?? 84
	const cell = (id, x, text, w, bold) => add({ id, x, y, w, h: rowH, text, size: 's', font: 'sans', fill: bold ? 'semi' : 'none', color: bold ? 'grey' : 'black', align: 'start', overlapOk: true })
	cell('ch-0', 0, '', firstW, true)
	columns.forEach((c, i) => cell(`ch-${i + 1}`, firstW + i * colW, c, colW, true))
	y += rowH
	rows.forEach((r, ri) => {
		cell(`cr${ri}-0`, 0, r[0], firstW, false)
		r.slice(1).forEach((c, i) => cell(`cr${ri}-${i + 1}`, firstW + i * colW, c, colW, false))
		y += rowH
	})
}

const specPath = out.replace(/\.png$/i, '') + '.spec.json'
writeFileSync(specPath, JSON.stringify({ defaults: { font: 'draw', size: 'm', fill: 'none', color: 'black' }, shapes }, null, 1))
const renderer = [join(here, '..', 'draw-tldraw-diagram', 'render.mjs'), join(homedir(), '.claude/skills/draw-tldraw-diagram/render.mjs')].find(existsSync)
if (!renderer) throw new Error('draw-tldraw-diagram not found beside this skill or in ~/.claude/skills')
execFileSync('node', [renderer, specPath, '--out', out, '--pixel-ratio', String(flow.pixelRatio ?? 1.5)], { stdio: 'inherit' })
