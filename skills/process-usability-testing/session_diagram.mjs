#!/usr/bin/env node
// Turn a session spec into a draw-tldraw-diagram spec: one row per screen, a stepped
// line moving between rows at each navigation, phase boxes along the top, numbered
// problem markers, stat callouts under the axis, and a numbered problem legend.
//
//   node session_diagram.mjs <session.json> > /tmp/<name>.json
//   node ~/.claude/skills/draw-tldraw-diagram/render.mjs /tmp/<name>.json --out <dir>/<name>.png
//
// Times are "m:ss" (or "h:mm:ss") from the start of the recording. Lanes are referred
// to by name.
//
// session.json:
//   {
//     "title": "<Person> plans the week ...: where they went and when",
//     "subtitle": "Blue: screens from PostHog $pageview. Grey dashed: seen only in the screencast. ...",
//     "end": "46:06",                         the recording's length
//     "lanes": [{"name": "Plan"}, {"name": "Calendar app", "muted": true}],
//     "trace": [{"t": "0:45", "lane": "Plan"}, ...],     navigations, in order; each holds until the next
//     "traceEnd": "44:21",                    optional: when the trace stops (default: end)
//     "extra": [[["0:20", "Calendar app"], ["0:45", "Calendar app"], ["0:45", "Plan"]]],
//                                             optional: grey dashed paths, points in order
//     "phases": [{"name": "Picking 4 meals", "from": "0:20", "to": "9:32", "color": "violet"}],
//     "markers": [{"n": 1, "t": "2:30", "lane": "Add to meal plan", "nudge": -34,
//                  "text": "One-line problem", "quote": "\"Verbatim\" (2:30)"}],
//                                             numbered 1, 2, 3 in time order; the script
//                                             stops with an error otherwise
//     "stats": [{"from": "9:32", "to": "22:54", "color": "orange", "text": "102 screens in 13 minutes ..."}],
//     "legendTitle": "Problems"               optional
//   }
//
// Colors are tldraw's: black, grey, light-violet, violet, blue, light-blue, yellow,
// orange, green, light-green, light-red, red.

import fs from "node:fs";

const spec = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const secs = s => String(s).split(":").map(Number).reduce((a, n) => a * 60 + n, 0);
const lanes = spec.lanes;
const laneIndex = name => {
  const i = lanes.findIndex(l => l.name === name);
  if (i < 0) throw new Error(`Unknown lane: ${name}`);
  return i;
};

const LX = 290, PX = 46, TOP = 210, LH = 60;   // label column, px per minute, chart top, lane height
const end = secs(spec.end);
const X = s => LX + (s / 60) * PX, Y = l => TOP + l * LH + LH / 2;
const W = X(Math.ceil(end / 60) * 60);
const shapes = [];

shapes.push({ id: "title", type: "text", x: 0, y: 0, w: W, size: "xl", text: spec.title, align: "start" });
if (spec.subtitle) shapes.push({ id: "sub", type: "text", x: 0, y: 60, w: W, size: "s", font: "sans", text: spec.subtitle, align: "start" });

lanes.forEach((lane, i) => {
  shapes.push({ id: `lane${i}`, type: "text", x: 0, y: Y(i) - 16, w: 270, size: "m", text: lane.name, align: "end", color: lane.muted ? "grey" : "black" });
  shapes.push({ id: `grid${i}`, type: "line", x: LX, y: Y(i), points: [[0, 0], [W - LX, 0]], dash: "dotted", color: "grey", size: "s", overlapOk: true });
});

const axisY = TOP + lanes.length * LH + 8;
for (let m = 0; m * 60 <= end; m += 5) {
  shapes.push({ id: `tick${m}`, type: "line", x: X(m * 60), y: TOP - 4, points: [[0, 0], [0, lanes.length * LH + 8]], dash: "dotted", color: "light-blue", size: "s", overlapOk: true });
  shapes.push({ id: `tl${m}`, type: "text", x: X(m * 60) - 30, y: axisY + 4, w: 60, size: "s", font: "sans", text: `${m}:00`, align: "middle" });
}

(spec.phases || []).forEach((p, i) => {
  const x = X(secs(p.from)) + 3, w = X(secs(p.to)) - x - 6;
  const narrow = w < 130;   // too narrow for its label inside: put the label above
  shapes.push({ id: `ph${i}`, x, y: TOP - 64, w, h: 56, text: narrow ? "" : p.name, color: p.color || "grey", fill: "semi", size: "s", font: "sans" });
  if (narrow) shapes.push({ id: `phl${i}`, type: "text", x: x - 40, y: TOP - 104, w: w + 80, text: p.name, size: "s", font: "sans", align: "middle" });
});

const path = pts => {
  const [ox, oy] = pts[0];
  return { x: ox, y: oy, points: pts.map(([x, y]) => [x - ox, y - oy]) };
};

const trace = spec.trace || [];
if (trace.length) {
  const stop = secs(spec.traceEnd || spec.end);
  const pts = [];
  trace.forEach((p, i) => {
    const t = secs(p.t), next = trace[i + 1] ? secs(trace[i + 1].t) : stop;
    pts.push([X(t), Y(laneIndex(p.lane))], [X(next), Y(laneIndex(p.lane))]);
  });
  shapes.push({ id: "trace", type: "line", ...path(pts), dash: "solid", color: "blue", size: "m", overlapOk: true });
}

(spec.extra || []).forEach((seg, i) => {
  const pts = seg.map(([t, lane]) => [X(secs(t)), Y(laneIndex(lane))]);
  shapes.push({ id: `extra${i}`, type: "line", ...path(pts), dash: "dashed", color: "grey", size: "m", overlapOk: true });
});

const markers = [...(spec.markers || [])].sort((a, b) => secs(a.t) - secs(b.t));
markers.forEach((m, i) => {
  if (m.n !== i + 1) throw new Error(`Marker at ${m.t} is numbered ${m.n}, but it is number ${i + 1} in time order.`);
});
markers.forEach(m => {
  shapes.push({ id: `m${m.n}`, geo: "ellipse", x: X(secs(m.t)) - 28 + (m.nudge || 0), y: Y(laneIndex(m.lane)) - 28, w: 56, h: 56, text: String(m.n), color: "red", fill: "solid", size: "s", font: "sans" });
});

const statY = axisY + 40;
const stats = spec.stats || [];
stats.forEach((s, i) => {
  const x = X(secs(s.from)), w = Math.max(X(secs(s.to)) - x, 260);
  shapes.push({ id: `stats${i}`, x, y: statY, w, h: 120, color: s.color || "grey", fill: "semi", size: "s", font: "sans", text: s.text });
});

if (markers.length) {
  const legY = stats.length ? statY + 140 : statY;
  shapes.push({ id: "legh", type: "text", x: 0, y: legY, w: 600, size: "l", text: spec.legendTitle || "Problems", align: "start" });
  const perCol = Math.ceil(markers.length / 2), colW = (W - 40) / 2;
  markers.forEach((m, i) => {
    const col = i < perCol ? 0 : 1, row = i % perCol;
    const x = col * (colW + 40), y = legY + 60 + row * 92;
    shapes.push({ id: `ln${m.n}`, geo: "ellipse", x, y, w: 56, h: 56, text: String(m.n), color: "red", fill: "solid", size: "s", font: "sans" });
    shapes.push({ id: `lt${m.n}`, type: "text", x: x + 72, y, w: colW - 84, size: "s", font: "sans", align: "start", color: "black", text: `${m.t}  ${m.text}${m.quote ? "\n" + m.quote : ""}` });
  });
}

process.stdout.write(JSON.stringify({ defaults: { font: "draw", size: "m", fill: "none", color: "grey" }, shapes }, null, 1) + "\n");
