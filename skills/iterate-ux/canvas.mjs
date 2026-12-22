#!/usr/bin/env node
// Lay out a flow as one tldraw canvas: today's flow in each lane's top row and
// each option in a row directly below it, aligned step by step. Steps are real
// screenshots, rough sketches, or an agent's tool calls. Arrows carry the tap or
// typing that leads to the next step. Findings sit as notes under the step
// they're about, stacked when a step has several, and each option's answers sit
// under its own steps. Writes a draw-tldraw-diagram spec, renders a PNG, an SVG,
// and a .tldr, and writes an HTML page that pans and zooms the SVG.
//
//   node canvas.mjs <flow.json> --out <dir>/<name>.png
//
// See SKILL.md ("The canvas file") for the format. Needs draw-tldraw-diagram
// beside this skill (or at ~/.claude/skills/draw-tldraw-diagram), network
// access for tldraw's fonts, and Google Chrome.
import { execFileSync } from 'node:child_process'
import { existsSync, readFileSync, writeFileSync } from 'node:fs'
import { homedir } from 'node:os'
import { basename, dirname, join, resolve } from 'node:path'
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
const SH = flow.screen?.h ?? 400 // sketch height
const GAP = flow.gap ?? 170 // room between screens for the arrow's label
const LABEL_W = 150 // the row's label ("Today", "Option A") at the left
const COL = SW + GAP
const NOTE_W = SW + GAP - 30
const CH = 8.6 // rough width of a character at size s in the sans font
const MARK = { changed: 'orange', added: 'green', removed: 'red' }

const shapes = []
const add = (s) => shapes.push(s)
const width = (text) => Math.max(...String(text).split('\n').map((l) => l.length)) * CH + 24
const lines = (text, w) => String(text).split('\n').reduce((n, l) => n + Math.max(1, Math.ceil((l.length * CH) / (w - 32))), 0)
const noteHeight = (text) => 26 * lines(text, NOTE_W) + 28
const expand = (p) => resolve(dirname(flowPath), p.replace(/^~(?=\/)/, homedir()))
let y = 0

add({ id: 'title', type: 'text', x: 0, y, text: flow.title, size: 'xl' })
y += 70
if (flow.subtitle) {
	add({ id: 'subtitle', type: 'text', x: 0, y, w: flow.subtitleWidth ?? 1100, text: flow.subtitle, size: 's', color: 'grey', font: 'sans' })
	y += 26 * lines(flow.subtitle, flow.subtitleWidth ?? 1100) + 30
}

// Findings about the whole flow, in a band across the top.
if (flow.band?.length) {
	add({ id: 'band-t', type: 'text', x: 0, y, text: flow.bandTitle ?? 'Across the whole flow', size: 'm' })
	y += 50
	const h = Math.max(...flow.band.map(noteHeight))
	flow.band.forEach((text, i) => add({ id: `band-${i}`, x: i * (NOTE_W + 20), y, w: NOTE_W, h, text, size: 's', font: 'sans', fill: 'solid', color: 'yellow', align: 'start', verticalAlign: 'start' }))
	y += h + 50
}

// A box with a label laid over it as its own text shape, so tldraw never
// grows the box or wraps the label to fit its padding.
function boxText(id, x, y, w, h, text, style = {}) {
	const { textColor, ...box } = style
	add({ id, x, y, w, h, fill: 'none', color: 'grey', overlapOk: true, ...box, text: '' })
	add({ id: `${id}-t`, type: 'text', x: x + 12, y: y + h / 2 - 13, text, size: 's', font: 'sans', color: textColor ?? 'black', overlapOk: true, opacity: box.opacity })
}

// A rough screen: a frame of rows, drawn top to bottom.
//   "# Title"          heading
//   "[Search…]"        a text field
//   "(All) (Dinners*)" chips, * picked
//   "Meals | Protein*" tabs, * picked
//   "= Done shopping"  a button
//   "■ dark band text" a dark band across the screen
//   "~ Produce"        a section heading
//   "- Bananas"        a row in a list
//   "> grey note"      small grey text
function sketch(id, x, y0, rows, opacity) {
	const o = opacity === undefined ? {} : { opacity }
	add({ id, x, y: y0, w: SW, h: SH, fill: 'none', dash: 'draw', color: 'black', overlapOk: true, ...o })
	let ry = y0 + 14
	const pad = 12
	const inner = SW - pad * 2
	rows.forEach((raw, i) => {
		const rid = `${id}-r${i}`
		const r = String(raw)
		if (r.startsWith('# ')) {
			add({ id: rid, type: 'text', x: x + pad, y: ry, w: inner, text: r.slice(2), size: 'm', overlapOk: true, ...o })
			ry += 40 * Math.ceil(((r.length - 2) * 15) / inner)
		} else if (r.startsWith('[')) {
			boxText(rid, x + pad, ry, inner, 40, r.slice(1, -1), { textColor: 'grey', ...o })
			ry += 50
		} else if (r.startsWith('(')) {
			let cx = x + pad
			for (const [j, m] of [...r.matchAll(/\(([^)]*)\)/g)].entries()) {
				const picked = m[1].includes('*')
				const label = m[1].replace('*', '')
				const w = Math.min(width(label) + 4, inner)
				if (cx + w > x + pad + inner) {
					cx = x + pad
					ry += 40
				}
				boxText(`${rid}-${j}`, cx, ry, w, 34, label, { geo: 'oval', fill: picked ? 'solid' : 'none', color: picked ? 'orange' : 'grey', ...o })
				cx += w + 6
			}
			ry += 40
		} else if (r.includes(' | ')) {
			let cx = x + pad
			for (const [j, t] of r.split(' | ').entries()) {
				const picked = t.endsWith('*')
				const label = picked ? t.slice(0, -1) : t
				const w = width(label) - 10
				add({ id: `${rid}-${j}`, type: 'text', x: cx, y: ry, text: label, size: 's', font: 'sans', color: picked ? 'orange' : 'grey', overlapOk: true, ...o })
				if (picked) add({ id: `${rid}-${j}-u`, type: 'line', x: cx, y: ry + 28, points: [[0, 0], [w - 10, 0]], color: 'orange', overlapOk: true, ...o })
				cx += w
			}
			ry += 40
		} else if (r.startsWith('= ')) {
			boxText(rid, x + pad, ry, inner, 40, r.slice(2), { fill: 'solid', color: 'orange', ...o })
			ry += 50
		} else if (r.startsWith('■ ')) {
			boxText(rid, x, ry - 6, SW, 44, r.slice(2), { fill: 'solid', color: 'green', ...o })
			ry += 48
		} else if (r.startsWith('~ ')) {
			add({ id: rid, type: 'text', x: x + pad, y: ry, text: r.slice(2), size: 's', font: 'sans', overlapOk: true, ...o })
			ry += 30
		} else if (r.startsWith('> ')) {
			add({ id: rid, type: 'text', x: x + pad, y: ry, w: inner, text: r.slice(2), size: 's', color: 'grey', font: 'sans', overlapOk: true, ...o })
			ry += 26 * lines(r.slice(2), inner)
		} else {
			add({ id: rid, type: 'text', x: x + pad + 6, y: ry, w: inner - 6, text: r.replace(/^- /, ''), size: 's', font: 'sans', overlapOk: true, ...o })
			add({ id: `${rid}-l`, type: 'line', x: x + pad, y: ry + 30, points: [[0, 0], [inner, 0]], color: 'grey', dash: 'solid', overlapOk: true, ...o })
			ry += 38
		}
	})
	if (ry > y0 + SH) console.error(`Screen "${id}" has more rows than fit; they run past its bottom edge.`)
	return SH
}

// The height of an image step at the lane's screen width, from its header.
function imageHeight(step) {
	if (step.crop) return (SW * step.crop.h) / step.crop.w
	const buf = readFileSync(expand(step.image))
	if (buf.readUInt32BE(0) === 0x89504e47) return (SW * buf.readUInt32BE(20)) / buf.readUInt32BE(16)
	return SH
}

// An agent's tool call: a box with the tool's name and what it returns, in the
// column of the screen that does the same job.
function tool(id, x, y0, step, opacity) {
	const body = step.tool.text ?? ''
	const nameH = 26 * Math.ceil((step.tool.name.length * 10.5) / (SW - 24))
	const h = 28 + nameH + 24 * lines(body, SW)
	add({ id, x, y: y0, w: SW, h, fill: 'semi', color: 'violet', dash: 'solid', overlapOk: true, opacity })
	add({ id: `${id}-n`, type: 'text', x: x + 12, y: y0 + 10, w: SW - 24, text: step.tool.name, size: 's', font: 'mono', overlapOk: true, opacity })
	if (body) add({ id: `${id}-b`, type: 'text', x: x + 12, y: y0 + 14 + nameH, w: SW - 24, text: body, size: 's', font: 'sans', color: 'grey', overlapOk: true, opacity })
	return h
}

// Steps an option leaves as they are can name today's step with "same", and
// are drawn faded, so what the option changes stands out.
const todayStep = new Map()
for (const lane of flow.lanes) for (const s of lane.today.steps) todayStep.set(s.id, s)

function drawStep(step, x, top, faded) {
	const opacity = faded ? 0.3 : undefined
	let sy = top
	if (step.caption) {
		add({ id: `${step.id}-cap`, type: 'text', x, y: top, w: SW, text: step.caption, size: 's', font: 'sans', color: 'grey', opacity })
		sy += 24 * lines(step.caption, SW) + 8
	}
	if (step.change === 'removed') {
		boxText(step.id, x, sy, SW, 120, `Removed:\n${step.what ?? ''}`, { dash: 'dashed', color: 'red', textColor: 'red' })
		return sy - top + 120
	}
	let h
	if (step.image) {
		h = imageHeight(step)
		add({ id: step.id, type: 'image', x, y: sy, w: SW, src: expand(step.image), crop: step.crop, alt: step.caption ?? '', opacity })
	} else if (step.tool) {
		h = tool(step.id, x, sy, step, opacity)
	} else {
		h = sketch(step.id, x, sy, step.sketch ?? [], opacity)
	}
	if (MARK[step.change]) {
		add({ id: `${step.id}-mark`, x: x - 8, y: sy - 8, w: SW + 16, h: h + 16, fill: 'none', dash: 'solid', size: 'l', color: MARK[step.change], overlapOk: true })
		add({ id: `${step.id}-markt`, type: 'text', x, y: sy + h + 12, text: step.change === 'added' ? 'Added' : 'Changed', size: 's', font: 'sans', color: MARK[step.change], overlapOk: true })
		h += 34
	}
	return sy - top + h
}

// One row: a label, its steps in their columns, arrows between them, and the
// notes for each step stacked under it.
function drawRow(row, label, top, notes) {
	add({ id: `${row.key}-label`, type: 'text', x: 0, y: top, w: LABEL_W - 20, text: label, size: 'm' })
	const labelH = 36 * Math.ceil((label.length * 15) / (LABEL_W - 20))
	if (row.counts) add({ id: `${row.key}-counts`, type: 'text', x: 0, y: top + labelH + 8, w: LABEL_W - 20, text: row.counts, size: 's', font: 'sans', color: 'blue' })
	const steps = row.steps.map((s, i) => {
		const visual = s.image || s.sketch || s.tool
		const { image, sketch: rows, tool: call, crop, ...rest } = todayStep.get(s.same) ?? {}
		const base = s.same ? { ...(visual ? rest : { ...rest, image, sketch: rows, tool: call, crop }), ...s, id: s.id ?? `${row.key}-${s.same}` } : s
		if (s.same && !todayStep.has(s.same)) throw new Error(`"same": "${s.same}" in ${label} names no step in today's rows`)
		return { ...base, col: s.col ?? i, faded: !!s.same && !s.change }
	})
	let tallest = 0
	for (const s of steps) tallest = Math.max(tallest, drawStep(s, LABEL_W + s.col * COL, top, s.faded))
	// Arrows join each step to the next one that isn't removed.
	const live = steps.filter((s) => s.change !== 'removed')
	for (let i = 1; i < live.length; i++) {
		if (live[i].tap) add({ from: live[i - 1].id, to: live[i].id, text: live[i].tap, size: 's', color: live[i].faded ? 'grey' : 'black' })
	}
	let y = top + Math.max(tallest, 120) + 24
	let notesH = 0
	for (const s of steps) {
		let ny = y
		for (const [ni, n] of notes.filter((n) => n.at === s.id).entries()) {
			const h = noteHeight(n.text)
			add({ id: `note-${s.id}-${ni}`, x: LABEL_W + s.col * COL, y: ny, w: NOTE_W, h, text: n.text, size: 's', font: 'sans', fill: 'solid', color: n.answer ? 'light-blue' : (n.color ?? 'yellow'), align: 'start', verticalAlign: 'start' })
			ny += h + 14
		}
		notesH = Math.max(notesH, ny - y)
	}
	return y + notesH + 40
}

const notes = [...(flow.notes ?? []), ...(flow.answers ?? []).map((a) => ({ ...a, answer: true }))]
for (const [li, lane] of flow.lanes.entries()) {
	add({ id: `lane${li}`, type: 'text', x: 0, y, text: lane.title, size: 'l' })
	y += 64
	y = drawRow({ ...lane.today, key: `lane${li}-today` }, 'Today', y, notes)
	for (const [oi, opt] of (lane.options ?? []).entries()) {
		add({ id: `lane${li}-sep${oi}`, type: 'line', x: 0, y: y - 20, points: [[0, 0], [LABEL_W + COL * Math.max(...[lane.today, ...lane.options].map((r) => r.steps.length)) - GAP, 0]], color: 'grey', dash: 'dotted' })
		y = drawRow({ ...opt, key: `lane${li}-o${oi}` }, opt.name, y, notes)
	}
	y += 30
}

// Counts: a table of rows (tasks or households) by columns (today, each option).
if (flow.counts) {
	const { columns, rows, title } = flow.counts
	if (title) {
		add({ id: 'counts-t', type: 'text', x: 0, y, text: title, size: 'l' })
		y += 56
	}
	const firstW = flow.counts.firstWidth ?? 330
	const colW = flow.counts.columnWidth ?? 300
	const rowH = flow.counts.rowHeight ?? 84
	const cell = (id, x, text, w, head) => add({ id, x, y, w, h: rowH, text, size: 's', font: 'sans', fill: head ? 'semi' : 'none', color: head ? 'grey' : 'black', align: 'start', overlapOk: true })
	cell('ch-0', 0, '', firstW, true)
	columns.forEach((c, i) => cell(`ch-${i + 1}`, firstW + i * colW, c, colW, true))
	y += rowH
	rows.forEach((r, ri) => {
		cell(`cr${ri}-0`, 0, r[0], firstW, false)
		r.slice(1).forEach((c, i) => cell(`cr${ri}-${i + 1}`, firstW + i * colW, c, colW, false))
		y += rowH
	})
}

const stem = out.replace(/\.png$/i, '')
const specPath = `${stem}.spec.json`
writeFileSync(specPath, JSON.stringify({ defaults: { font: 'draw', size: 'm', fill: 'none', color: 'black' }, shapes }, null, 1))
const renderer = [join(here, '..', 'draw-tldraw-diagram', 'render.mjs'), join(homedir(), '.claude/skills/draw-tldraw-diagram/render.mjs')].find(existsSync)
if (!renderer) throw new Error('draw-tldraw-diagram not found beside this skill or in ~/.claude/skills')
execFileSync('node', [renderer, specPath, '--out', out, '--svg', '--pixel-ratio', String(flow.pixelRatio ?? 1.5)], { stdio: 'inherit' })

// A page that pans and zooms the SVG, with links to the PNG and the .tldr.
const name = basename(stem)
const viewer = readFileSync(join(here, 'templates', 'viewer.html'), 'utf8')
	.replaceAll('<title-text>', flow.title.replace(/[<>&"]/g, ''))
	.replaceAll('<name>', name)
writeFileSync(`${stem}.html`, viewer)
console.log(`HTML: ${stem}.html`)
