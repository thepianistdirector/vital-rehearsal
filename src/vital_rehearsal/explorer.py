"""Single-file offline reader for the two bounded atlas examples."""
import argparse
from html import escape
from importlib.resources import files
import json
from pathlib import Path


def render():
    from .atlas import call

    comparison = call('comparisons.inspect', {})
    capacity = call('capacity.compare', {})

    def proposals(case, prompt, rows):
        return [call('assistant.suggest', dict(prompt=prompt, case=case, select=[index]))
                ['proposal'] for index in range(len(rows))]

    data = {
        'math': comparison, 'grid': call('comparisons.challenge', {}), 'capacity': capacity,
        'proposals': {
            'derivative': proposals('derivative', 'check the derivative', comparison['rows']),
            'capacity': proposals('capacity', 'check refusals', capacity['cases']),
        },
    }
    notice = files('vital_rehearsal').joinpath('BENTAL_NOTICE.txt').read_text(encoding='utf-8')
    payload = json.dumps(data, allow_nan=False, separators=(',', ':')).replace('<', r'\u003c')
    return PAGE.replace('@NOTICE@', escape(notice)).replace('@DATA@', payload)


def command(argv):
    parser = argparse.ArgumentParser(prog='vital-rehearsal atlas explore')
    parser.add_argument('--output', required=True, type=Path, help='A fresh HTML file')
    args = parser.parse_args(argv)
    html = render()
    with args.output.open('x', encoding='utf-8') as stream:
        stream.write(html)
    return {'report': str(args.output), 'interpretation': 'OPEN'}


PAGE = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy"
      content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Vital Rehearsal · Offline atlas</title>
<style>
:root{--ink:#132e3b;--sea:#00685f;--muted:#48616a;--line:#c9d6d3;--accent:#af4625}
*{box-sizing:border-box}
body{background:#f6f6f0;color:var(--ink);margin:0;font:16px/1.48 system-ui,sans-serif;font-variant-numeric:tabular-nums}
main,header{max-width:1120px;margin:auto;padding:0 4%}
header,nav,.row{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
header{justify-content:space-between;padding-top:24px;padding-bottom:19px}
.brand{font:700 23px Georgia,serif;letter-spacing:-.7px}
.brand i{font-style:normal;color:var(--sea);margin-right:8px}
nav{border-block:1px solid var(--line);gap:20px}
nav button{background:none;color:var(--muted);border:0;border-radius:0;border-bottom:3px solid transparent;padding:14px 0}
nav button[aria-pressed=true]{color:var(--sea);border-bottom-color:var(--sea)}
button,select,a{font:600 14px system-ui;padding:10px 14px;border-radius:6px;border:1px solid var(--line);color:var(--ink);background:white;cursor:pointer}
button:hover,select:hover{background:#e2f0eb}
:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
h1{font:normal clamp(32px,4.3vw,53px)/1.09 Georgia,serif;letter-spacing:-1.4px;margin:9px 0}
h2{font:normal 24px/1.15 Georgia,serif;margin:0 0 15px}
p{margin:9px 0}
.kicker{font-size:11px;letter-spacing:1.6px;font-weight:750;text-transform:uppercase;color:var(--sea)}
.intro{margin:29px 0 23px}
small,.intro p,footer{color:var(--muted)}
.panel{padding:22px;background:white;border:1px solid var(--line);border-radius:12px;min-width:0}
.pair{display:grid;grid-template-columns:minmax(0,1.95fr) minmax(235px,1fr);gap:14px}
#reading{background:var(--ink);color:white;border:none}
#reading small{color:#b2dfd7}
#reading strong{font:normal clamp(32px,3.6vw,44px) Georgia,serif;color:#ffbd8e;display:block;margin-top:12px}
dl{margin-bottom:0}
dl div{display:flex;justify-content:space-between;border-top:1px solid #45626e;padding:10px 0;gap:6px}
dd{margin:0;font-weight:bold}
svg{width:100%;display:block;cursor:crosshair;touch-action:pan-y}
svg text{font:14px system-ui;fill:var(--muted)}
input[type=range]{accent-color:var(--sea);width:100%;cursor:pointer;margin:8px 0 12px}
.controls{display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px}
details{margin-top:12px;border-bottom:1px solid var(--line);padding:10px 0 16px}
summary{cursor:pointer;font-weight:650}
code,pre{font:14px/1.6 ui-monospace,monospace;overflow-wrap:anywhere;white-space:pre-wrap;display:block;color:#0b514e;background:#eef4f1;padding:12px;border-radius:6px;margin:12px 0}
.scroll{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:15px}
td,th{text-align:right;padding:12px 8px;border-bottom:1px solid var(--line)}
th:first-child{text-align:left}
tr.chosen,.toggle[aria-pressed=true]{background:#d6eee3;color:#065345}
#review{margin-top:24px}
a{display:inline-block;color:white;background:var(--sea);text-decoration:none}
#feedback{font-weight:650;color:var(--accent)}
footer{font-size:13px;overflow-wrap:anywhere;padding:24px 0 40px}
[hidden]{display:none!important}
@media(max-width:720px){
 .pair{grid-template-columns:1fr}
 .panel{padding:15px}
 nav{gap:12px}
 nav button{font-size:13px}
 svg text{font-size:20px}
 th,td{font-size:13px;padding:8px 4px}
 .kicker{font-size:10px}
}
</style>
</head>
<body>
<header><div class="brand"><i>∿</i>Vital Rehearsal</div><span class="kicker">Offline atlas</span></header>
<main>
<noscript>Enable local JavaScript to inspect the samples, or use the atlas CLI.</noscript>
<nav aria-label="Examples">
<button id="mathTab" aria-pressed="true">01 &nbsp; Pressure derivative</button>
<button id="queueTab" aria-pressed="false">02 &nbsp; Fictional capacity</button>
</nav>
<section id="math">
<div class="intro">
<span class="kicker">Ben-Tal 2006 &nbsp; / &nbsp; One CellML encoding</span>
<h1>Do the two slopes agree?</h1>
<p>Compare the encoded rate with the derivative of its own pressure equation. Qualified review is pending.</p>
</div>
<div class="pair">
<div class="panel">
<div class="controls"><b>Encoded − analytic</b><small>mmHg/s &nbsp; · &nbsp; 101 samples</small></div>
<svg id="plot" viewBox="0 0 560 210" role="img" aria-label="Signed rate difference over five seconds. Use the slider for individual values.">
<g id="axes"></g>
<polyline id="line" fill="none" stroke="#00685f" stroke-width="3.5"/>
<path id="cursor" stroke="#af4625" stroke-dasharray="4 4"/>
<circle id="point" r="7" fill="#af4625" stroke="white" stroke-width="2"/>
</svg>
<label for="position">Sample <b id="sample"></b> &nbsp;·&nbsp; <span id="time"></span></label>
<input type="range" id="position" min="0" max="100" value="0">
<div class="controls"><button id="start">First sample</button><button id="peak">Largest sampled gap</button></div>
</div>
<div class="panel" id="reading" aria-live="polite">
<small>Signed difference</small>
<strong id="difference"></strong>mmHg/s
<dl><div><dt>Encoded</dt><dd id="encoded"></dd></div>
<div><dt>Analytic</dt><dd id="analytic"></dd></div>
<div><dt>Pressure</dt><dd id="pressure"></dd></div></dl>
<small>Rates in mmHg/s · Pressure in mmHg</small>
</div>
</div>
<details open><summary>Trace the selected value</summary>
<p id="arithmetic"></p>
<p>The cosine terms cancel at every sample. At zero seconds the sine terms vanish, leaving −2.5 × E, or −6.25 mmHg/s.</p>
<code id="formula"></code>
<small id="context"></small>
</details>
<details><summary>Could the sample spacing explain the gap?</summary>
<p id="method"></p>
<div class="scroll"><table><thead><tr><th>Samples</th><th>Step (s)</th><th>Max analytic gap</th>
<th>Min encoded gap</th></tr></thead><tbody id="grids"></tbody></table></div>
<p>Absolute gaps in mmHg/s at 19 shared interior times. Compare the two columns across all three grids.</p>
<small id="limit"></small>
</details>
</section>
<section id="queue" hidden>
<div class="intro"><span class="kicker">Fictional capacity &nbsp; / &nbsp; Separate queue</span>
<h1>One more site or longer hours?</h1>
<p>Keep 24 staffed hours in both alternatives. Shift the same six arrivals to see which option serves more jobs.</p></div>
<div class="panel">
<div class="row"><button id="early" class="toggle" aria-pressed="true">All at hour 0</button>
<button id="late" class="toggle" aria-pressed="false">All at hour 8</button></div>
<div class="scroll"><table><thead><tr><th>Calendar</th><th>Staff h</th><th>Busy h</th><th>Served</th><th>Refused</th>
<th>Total wait (h)</th></tr></thead><tbody id="schedules"></tbody></table></div>
<p id="preferred" aria-live="polite"></p><small id="criterion"></small></div>
<p id="assumptions"></p><small id="fiction"></small>
</section>
<section class="panel" id="review">
<h2>Review this selection</h2>
<span class="kicker">Local assistant · Phrase matching</span>
<p id="advice"></p>
<p>Check the unit before downloading the suggested question. You can edit the proposal file before previewing it.</p>
<div class="row">
<label for="unit">Unit</label><select id="unit"><option>mmHg/s</option><option>mmHg</option><option>h</option><option>jobs</option><option>staff-hours</option></select>
<a id="save" download="suggestion.json">Save proposal</a><span id="feedback" role="status"></span>
</div>
<p>Export this selection in a fresh directory. Preview your downloaded file alongside the packet.</p>
<code id="commands"></code>
<small>Adjust the paths to your files. Saving a proposal leaves the evidence unchanged. Approval requires a separate CLI step.</small>
</section>
<footer>Educational mathematics only. No clinical use, personal records or real planning decisions.
<details><summary>Model attribution and source</summary><p>@NOTICE@</p><p id="source"></p></details></footer>
</main>
<script type="application/json" id="data">@DATA@</script>
<script>
"use strict";
const el = id => document.getElementById(id);
const {math, grid, capacity, proposals} = JSON.parse(el("data").textContent);
const put = (id, text) => { el(id).textContent = text; };
const pressed = (id, value) => el(id).setAttribute("aria-pressed", value);
const num = value => value.toFixed(6).replace("-", "−");
const x = i => 48 + 4.88*i;
const y = d => 16 + 50*(-d-5);
let current = "derivative", sample = 0, scenario = 0;

function setUnit() {
  const index = current === "derivative" ? sample : scenario;
  const proposal = proposals[current][index];
  const ok = proposal.unit === el("unit").value;
  put("feedback", ok ? "" : "Wrong unit. Choose " + proposal.unit + " for this selection.");
  el("save").hidden = !ok;
  el("save").removeAttribute("href");
  if (ok) {
    el("save").href = "data:application/json;charset=utf-8," +
        encodeURIComponent(JSON.stringify(proposal, null, 2));
  }
}

function review() {
  const index = current === "derivative" ? sample : scenario;
  const proposal = proposals[current][index];
  put("advice", proposal.note);
  const dir = current + "-" + index;
  const cli = ".venv/bin/python -I vital-rehearsal atlas ";
  put("commands", cli + "export --case " + current + " --select " + index + " --output " + dir +
      "\n" + cli + "review --packet " + dir + "/packet.json --proposal suggestion.json");
  setUnit();
}

function selectPoint(i) {
  sample = i;
  const row = math.rows[i];
  el("position").value = i;
  el("cursor").setAttribute("d", "M" + x(i) + " 12 v160");
  el("point").setAttribute("cx", x(i));
  el("point").setAttribute("cy", y(row.difference));
  put("sample", i + " / 100 (zero-based)");
  put("time", row.time_s.toFixed(2) + " s");
  for (const key of ["difference", "encoded", "analytic"]) put(key, num(row[key]));
  put("pressure", num(row.pressure_mmHg));
  put("arithmetic", "At " + row.time_s.toFixed(2) + " s, " + num(row.encoded) + " − (" +
      num(row.analytic) + ") ≈ " + num(row.difference) + " mmHg/s. Values rounded for display.");
  review();
}

function mark(tag, attributes, label="") {
  const item = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [key, value] of Object.entries(attributes)) item.setAttribute(key, value);
  item.textContent = label;
  el("axes").appendChild(item);
}
for (const d of [-5, -6, -7, -8]) {
  mark("path", {d:"M48 " + y(d) + " h488", stroke:"#ccd8d6"});
  mark("text", {x:10, y:y(d)+6}, d);
}
for (let t=0; t<=5; t++) mark("text", {x:x(t*20), y:198, "text-anchor":"middle"}, t+" s");
el("line").setAttribute("points", math.rows.map(r => x(r.index) + "," + y(r.difference)).join(" "));
el("plot").onclick = event => {
  const point = new DOMPoint(event.clientX, event.clientY);
  const px = point.matrixTransform(el("plot").getScreenCTM().inverse()).x;
  selectPoint(Math.max(0, Math.min(100, Math.round((px-48)/4.88))));
};
el("position").oninput = event => selectPoint(Number(event.target.value));
el("start").onclick = () => selectPoint(0);
el("peak").onclick = () => selectPoint(math.peak.index);
put("formula", "Encoded · " + math.trace.encoded +
    "\n−R·w²·V·cos(w·t)/2 − E·(2.5 − V·sin(w·t)/2)" +
    "\nAnalytic · differentiate " + math.trace.pressure + "\n" + math.trace.analytic +
    "\nSource constants · " + Object.entries(math.trace.constants).map(([k,v]) => k+"="+v).join(", "));
put("context", math.trace.limits + " " + math.scope.limitation);
put("method", grid.method);
put("limit", grid.limits);
put("source", "Source SHA-256 · " + math.source.source_sha256);
function addRow(id, name, values, chosen=false) {
  const tr = el(id).insertRow();
  const th = document.createElement("th");
  th.scope = "row";
  th.textContent = name;
  tr.appendChild(th);
  for (const v of values) tr.insertCell().textContent = v;
  if (chosen) tr.className = "chosen";
}
for (const level of grid.levels) {
  addRow("grids", level.samples, [level.step_s, num(level.max_analytic_gap), num(level.min_encoded_gap)]);
}
const calendars = {baseline:"Baseline · 2 × 8 h", extra_site:"Extra site · 3 × 8 h",
                   longer_hours:"Longer hours · 2 × 12 h"};
function selectDemand(i) {
  scenario = i;
  pressed("early", i===0);
  pressed("late", i===1);
  const row = capacity.cases[i];
  el("schedules").replaceChildren();
  for (const [key, label] of Object.entries(calendars)) {
    const s = row[key];
    addRow("schedules", label, [s.staff_hours, s.busy_hours, s.served, s.refused,
        s.served ? s.wait_total_h : "—"], row.preferred===key);
  }
  put("preferred", "First by this rule · " + (calendars[row.preferred] || "Tie"));
  review();
}
put("criterion", capacity.criterion + " A dash means no served jobs.");
put("assumptions", capacity.assumptions);
put("fiction", capacity.limitation);
el("early").onclick = () => selectDemand(0);
el("late").onclick = () => selectDemand(1);
function show(mathVisible) {
  current = mathVisible ? "derivative" : "capacity";
  el("math").hidden = !mathVisible;
  el("queue").hidden = mathVisible;
  pressed("mathTab", mathVisible);
  pressed("queueTab", !mathVisible);
  el("unit").value = proposals[current][mathVisible ? sample : scenario].unit;
  if (mathVisible) selectPoint(sample);
  else selectDemand(scenario);
}
el("mathTab").onclick = () => show(true);
el("queueTab").onclick = () => show(false);
el("unit").onchange = setUnit;
show(true);
</script>
</body></html>
'''
