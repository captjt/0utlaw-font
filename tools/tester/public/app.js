// Outlaw Type Foundry — Live Type-Tester & Bezier Inspector UI

const state = {
  families: [],
  activeFamily: null,
  inspectData: null,
  selectedGlyph: "zero",
  inspWeight: 400,
  cacheBust: Date.now(),
};

const $ = (sel) => document.querySelector(sel);

// ---- Tabs ----
document.querySelectorAll(".tab").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((b) => {
      b.classList.remove("active");
      b.setAttribute("aria-selected", "false");
    });
    document.querySelectorAll(".panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    btn.setAttribute("aria-selected", "true");
    $(`#tab-${btn.dataset.tab}`).classList.add("active");
  });
});

// ---- Dynamic Font Loading ----
async function registerFace(familyAlias, manifest) {
  const wAxis = (manifest.axes || []).find((a) => a.tag === "wght");
  const wRange = wAxis ? `${wAxis.minimum} ${wAxis.maximum}` : "400 900";
  const url = `/build/${manifest.variable.woff2}?t=${state.cacheBust}`;
  const face = new FontFace(familyAlias, `url(${url}) format("woff2")`, {
    weight: wRange,
    style: "normal",
  });
  await face.load();
  for (const existing of [...document.fonts]) {
    if (existing.family === familyAlias) {
      document.fonts.delete(existing);
    }
  }
  document.fonts.add(face);
}

async function loadFontFace(manifest) {
  await registerFace("Outlaw Active", manifest);
  const disp = state.families.find((f) => f.slug === "display");
  const mono = state.families.find((f) => f.slug === "mono");
  const sans = state.families.find((f) => f.slug === "sans");
  if (disp) await registerFace("Outlaw Display Pair", disp);
  if (mono) await registerFace("Outlaw Mono Pair", mono);
  if (sans) await registerFace("Outlaw Sans Pair", sans);
}

async function loadFamily(slug) {
  const manifest = state.families.find((f) => f.slug === slug) || state.families[0];
  if (!manifest) return;
  state.activeFamily = manifest;
  state.cacheBust = Date.now();

  const wAxis = (manifest.axes || []).find((a) => a.tag === "wght") || { minimum: 400, maximum: 900 };
  $("#ctl-wght").min = String(wAxis.minimum);
  $("#ctl-wght").max = String(wAxis.maximum);
  if (Number($("#ctl-wght").value) > wAxis.maximum) $("#ctl-wght").value = String(wAxis.maximum);
  $("#ctl-insp-wght").min = String(wAxis.minimum);
  $("#ctl-insp-wght").max = String(wAxis.maximum);
  if (state.inspWeight > wAxis.maximum) {
    state.inspWeight = wAxis.maximum;
    $("#ctl-insp-wght").value = String(wAxis.maximum);
  }

  $("#family-title").textContent = manifest.name;
  $("#family-meta").textContent = `v${manifest.version} · ${manifest.glyphCount} glyphs · wght ${wAxis.minimum}–${wAxis.maximum}${manifest.isMono ? " · 600u mono" : ""} · ${manifest.builtAt}`;

  await loadFontFace(manifest);

  const inspectResp = await fetch(`/build/${manifest.slug}/ufo-inspect.json?t=${state.cacheBust}`);
  state.inspectData = await inspectResp.json();

  if (manifest.isMono && $("#tester-editable").textContent === "0utlaw.xyz — Outlaw Holler") {
    $("#tester-editable").textContent = "fn holler(x: i32) -> Result<0utlaw, Err> {\n  if x != 0 && x >= 100 && x <= 300 { Holler::ok(x) => true }\n}";
    $("#ctl-size").value = "34";
    $("#ctl-surface").value = "ink";
    $("#tester-stage").className = "tester-stage surface-ink";
  }

  applyTesterStyles();
  renderGlyphPicker();
  renderBezierInspector();
  renderProofs(manifest.slug);
}

async function boot() {
  const resp = await fetch(`/api/families?t=${Date.now()}`);
  const data = await resp.json();
  state.families = data.families || [];

  const select = $("#family-select");
  select.innerHTML = "";
  for (const fam of state.families) {
    const opt = document.createElement("option");
    opt.value = fam.slug;
    opt.textContent = fam.name;
    select.appendChild(opt);
  }

  if (state.families.length > 0) {
    const initial = state.families.some((f) => f.slug === data.defaultFamily)
      ? data.defaultFamily
      : state.families[0].slug;
    select.value = initial;
    await loadFamily(initial);
  } else {
    $("#family-meta").textContent = "No compiled fonts yet — run `make build`";
  }
}

$("#family-select").addEventListener("change", (e) => loadFamily(e.target.value));
$("#reload-btn").addEventListener("click", () => {
  if (state.activeFamily) loadFamily(state.activeFamily.slug);
});

// ---- Live Reload via SSE ----
function connectEvents() {
  try {
    const es = new EventSource("/api/events");
    es.addEventListener("reload", () => {
      if (state.activeFamily) loadFamily(state.activeFamily.slug);
    });
  } catch {
    // Graceful no-op if SSE is proxied/disabled
  }
}

// ---- Type Tester Controls ----
function applyTesterStyles() {
  const wght = $("#ctl-wght").value;
  const size = $("#ctl-size").value;
  const track = $("#ctl-track").value;
  const lh = $("#ctl-lh").value;
  const kern = $("#ctl-kern").checked;
  const calt = $("#ctl-calt").checked;
  const ss01 = $("#ctl-ss01").checked;
  const ss02 = $("#ctl-ss02").checked;
  const caseF = $("#ctl-case").checked;

  $("#val-wght").textContent = wght;
  $("#val-size").textContent = `${size}px`;
  $("#val-track").textContent = `${Number(track).toFixed(3)}em`;
  $("#val-lh").textContent = Number(lh).toFixed(2);

  const features = [
    `"kern" ${kern ? 1 : 0}`,
    `"calt" ${calt ? 1 : 0}`,
    `"ss01" ${ss01 ? 1 : 0}`,
    `"ss02" ${ss02 ? 1 : 0}`,
    `"case" ${caseF ? 1 : 0}`,
  ].join(", ");
  const el = $("#tester-editable");
  el.style.fontWeight = wght;
  el.style.fontSize = `${size}px`;
  el.style.letterSpacing = `${track}em`;
  el.style.lineHeight = lh;
  el.style.fontFeatureSettings = features;

  renderWaterfall(wght, features, track);
}

["ctl-wght", "ctl-size", "ctl-track", "ctl-lh", "ctl-kern", "ctl-calt", "ctl-ss01", "ctl-ss02", "ctl-case"].forEach((id) => {
  $(`#${id}`).addEventListener("input", applyTesterStyles);
  $(`#${id}`).addEventListener("change", applyTesterStyles);
});

$("#ctl-surface").addEventListener("change", (e) => {
  const stage = $("#tester-stage");
  stage.className = `tester-stage surface-${e.target.value}`;
});

document.querySelectorAll(".preset-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    $("#tester-editable").textContent = btn.dataset.text;
    applyTesterStyles();
  });
});

function renderWaterfall(wght = $("#ctl-wght").value, features = '"kern" 1', track = $("#ctl-track").value) {
  const container = $("#waterfall-list");
  const sample = ($("#tester-editable").textContent || "0utlaw.xyz — Outlaw Holler").split("\n")[0].slice(0, 72);
  const sizes = [84, 60, 44, 32, 24, 18];
  container.innerHTML = "";
  for (const sz of sizes) {
    const row = document.createElement("div");
    row.className = "waterfall-row";
    const lbl = document.createElement("span");
    lbl.className = "wf-size";
    lbl.textContent = `${sz}px`;
    const txt = document.createElement("div");
    txt.className = "outlaw-display";
    txt.textContent = sample;
    txt.style.fontSize = `${sz}px`;
    txt.style.fontWeight = wght;
    txt.style.fontFeatureSettings = features;
    txt.style.letterSpacing = `${track}em`;
    txt.style.lineHeight = "1.12";
    row.append(lbl, txt);
    container.appendChild(row);
  }
}

// ---- Bezier & Metrics Glyph Inspector ----
function renderGlyphPicker() {
  const data = state.inspectData;
  if (!data) return;
  const master = data.masters[0];
  const q = ($("#glyph-filter").value || "").trim().toLowerCase();
  const grid = $("#glyph-grid");
  grid.innerHTML = "";

  for (const name of data.glyphOrder) {
    const g = master.glyphs[name];
    if (!g) continue;
    const LIGA_GLYPH_LABELS = {
      "zero.plain": "0",
      "zero.slash": "0",
      "zero.dot": "0",
      "hyphen_greater.liga": "->",
      "less_hyphen.liga": "<-",
      "equal_greater.liga": "=>",
      "exclam_equal.liga": "!=",
      "equal_equal.liga": "==",
      "less_equal.liga": "<=",
      "greater_equal.liga": ">=",
      "colon_colon.liga": "::",
      "amp_amp.liga": "&&",
      "bar_bar.liga": "||",
      "period_period.liga": "..",
      "slash_slash.liga": "//",
      "equal_equal_equal.liga": "===",
      "exclam_equal_equal.liga": "!==",
      "less_hyphen_greater.liga": "<->",
      "period_period_period.liga": "...",
    };
    if (name.endsWith(".spacer")) continue;
    const ch = g.unicode ? String.fromCodePoint(g.unicode) : LIGA_GLYPH_LABELS[name] || "□";
    if (q && !name.toLowerCase().includes(q) && !ch.toLowerCase().includes(q)) continue;

    const btn = document.createElement("button");
    btn.className = `glyph-tile${name === state.selectedGlyph ? " active" : ""}`;
    const spanChar = document.createElement("span");
    spanChar.className = `glyph-char${name === "zero.plain" ? " ss01" : ""}`;
    if (name === "zero.dot") spanChar.style.fontFeatureSettings = '"ss02" 1';
    if (name.endsWith(".liga")) spanChar.style.fontFeatureSettings = '"calt" 1';
    spanChar.textContent = ch === " " ? "␣" : ch;
    const spanLbl = document.createElement("span");
    spanLbl.className = "glyph-lbl";
    spanLbl.textContent = name;
    btn.append(spanChar, spanLbl);
    btn.addEventListener("click", () => {
      state.selectedGlyph = name;
      renderGlyphPicker();
      renderBezierInspector();
    });
    grid.appendChild(btn);
  }
}

$("#glyph-filter").addEventListener("input", renderGlyphPicker);

function lerp(a, b, t) {
  return a + (b - a) * t;
}

function interpolateGlyph(name, weightVal) {
  const masters = [...state.inspectData.masters].sort(
    (a, b) => (a.location.Weight ?? 400) - (b.location.Weight ?? 400)
  );
  if (masters.length === 1) return { glyph: masters[0].glyphs[name], metrics: masters[0].metrics };

  // Find bracketing master pair for exact piecewise interpolation (supports 2, 3, or N masters)
  let m0 = masters[0];
  let m1 = masters[masters.length - 1];
  for (let i = 0; i < masters.length - 1; i++) {
    const wa = masters[i].location.Weight ?? 400;
    const wb = masters[i + 1].location.Weight ?? 900;
    if (weightVal >= wa && weightVal <= wb) {
      m0 = masters[i];
      m1 = masters[i + 1];
      break;
    }
  }
  const w0 = m0.location.Weight ?? 400;
  const w1 = m1.location.Weight ?? 900;
  const t = Math.max(0, Math.min(1, (weightVal - w0) / (w1 - w0 || 1)));
  const g0 = m0.glyphs[name];
  const g1 = m1.glyphs[name];
  if (!g0 || !g1) return { glyph: g0 || g1, metrics: m0.metrics };

  const contours = g0.contours.map((c0, ci) => {
    const c1 = g1.contours[ci] || c0;
    return c0.map((p0, pi) => {
      const p1 = c1[pi] || p0;
      return {
        x: lerp(p0.x, p1.x, t),
        y: lerp(p0.y, p1.y, t),
        type: p0.type,
        smooth: p0.smooth,
      };
    });
  });

  return {
    metrics: m0.metrics,
    glyph: {
      width: Math.round(lerp(g0.width, g1.width, t)),
      unicode: g0.unicode,
      contours,
    },
  };
}

function contourToSvgPath(pts) {
  if (!pts.length) return "";
  // UFO contours store points in order where a curve segment's off-curve handles
  // precede the on-curve endpoint. Rotate so the contour starts on an on-curve point.
  const firstOn = pts.findIndex((p) => p.type !== null);
  if (firstOn < 0) return "";
  const ordered = [...pts.slice(firstOn), ...pts.slice(0, firstOn)];

  // Flip Y for SVG coordinate space (font Y-up -> SVG Y-down)
  const fy = (y) => -y;
  let d = `M ${ordered[0].x.toFixed(1)} ${fy(ordered[0].y).toFixed(1)}`;
  const n = ordered.length;
  let i = 1;
  while (i <= n) {
    const cur = ordered[i % n];
    if (cur.type === "line" || cur.type === "move") {
      d += ` L ${cur.x.toFixed(1)} ${fy(cur.y).toFixed(1)}`;
      i += 1;
    } else if (cur.type === null) {
      const h1 = cur;
      const h2 = ordered[(i + 1) % n];
      const end = ordered[(i + 2) % n];
      d += ` C ${h1.x.toFixed(1)} ${fy(h1.y).toFixed(1)}, ${h2.x.toFixed(1)} ${fy(h2.y).toFixed(1)}, ${end.x.toFixed(1)} ${fy(end.y).toFixed(1)}`;
      i += 3;
    } else {
      d += ` L ${cur.x.toFixed(1)} ${fy(cur.y).toFixed(1)}`;
      i += 1;
    }
  }
  return `${d} Z`;
}

function renderBezierInspector() {
  if (!state.inspectData) return;
  const name = state.selectedGlyph;
  const { glyph, metrics } = interpolateGlyph(name, state.inspWeight);
  if (!glyph) return;

  const uniText = glyph.unicode != null ? `U+${glyph.unicode.toString(16).toUpperCase().padStart(4, "0")}` : "unencoded alt";
  $("#insp-name").textContent = name;
  $("#insp-meta").textContent = `${uniText} · advance ${glyph.width} · wght=${state.inspWeight}`;
  $("#val-insp-wght").textContent = state.inspWeight;

  const showFill = $("#insp-fill").checked;
  const showNodes = $("#insp-nodes").checked;
  const showMetrics = $("#insp-metrics").checked;

  const pad = 160;
  const vbX = -pad;
  const vbW = Math.max(glyph.width + pad * 2, 920);
  const vbY = -(metrics.ascender + 150);
  const vbH = metrics.ascender - metrics.descender + 280;

  const svg = $("#bezier-svg");
  svg.setAttribute("viewBox", `${vbX} ${vbY} ${vbW} ${vbH}`);

  let markup = "";

  if (showMetrics) {
    const guides = [
      { y: metrics.ascender, label: `asc ${metrics.ascender}`, color: "#b6a584" },
      { y: metrics.capHeight, label: `cap ${metrics.capHeight}`, color: "#c84a06" },
      { y: metrics.xHeight, label: `x-h ${metrics.xHeight}`, color: "#2f4a32" },
      { y: 0, label: "base 0", color: "#23190f" },
      { y: metrics.descender, label: `desc ${metrics.descender}`, color: "#b6a584" },
    ];
    for (const g of guides) {
      markup += `<line x1="${vbX}" y1="${-g.y}" x2="${vbX + vbW}" y2="${-g.y}" stroke="${g.color}" stroke-width="1.8" stroke-dasharray="${g.y === 0 ? "" : "8 6"}" opacity="0.65" />`;
      markup += `<text x="${vbX + 14}" y="${-g.y - 8}" fill="${g.color}" font-family="ui-monospace,monospace" font-size="22">${g.label}</text>`;
    }
    // Left and right advance width guides
    markup += `<line x1="0" y1="${vbY}" x2="0" y2="${vbY + vbH}" stroke="#2b3a44" stroke-width="2" stroke-dasharray="6 6" opacity="0.6" />`;
    markup += `<line x1="${glyph.width}" y1="${vbY}" x2="${glyph.width}" y2="${vbY + vbH}" stroke="#2b3a44" stroke-width="2" stroke-dasharray="6 6" opacity="0.6" />`;
    markup += `<text x="${glyph.width + 10}" y="${-metrics.ascender + 22}" fill="#2b3a44" font-family="ui-monospace,monospace" font-size="22">adv ${glyph.width}</text>`;
  }

  const fullPath = glyph.contours.map(contourToSvgPath).join(" ");
  if (fullPath) {
    markup += `<path d="${fullPath}" fill="${showFill ? "rgba(35, 25, 15, 0.88)" : "none"}" fill-rule="nonzero" stroke="#ff6a13" stroke-width="${showFill ? 2.5 : 4}" />`;
  }

  let totalPts = 0;
  let minX = Infinity;
  let maxX = -Infinity;

  if (showNodes) {
    for (const pts of glyph.contours) {
      totalPts += pts.length;
      const n = pts.length;
      for (let i = 0; i < n; i++) {
        const p = pts[i];
        minX = Math.min(minX, p.x);
        maxX = Math.max(maxX, p.x);
        if (p.type === null) {
          // Draw handle vector to nearest on-curve neighbor
          const prev = pts[(i - 1 + n) % n];
          const next = pts[(i + 1) % n];
          const anchor = prev.type !== null ? prev : next.type !== null ? next : null;
          if (anchor) {
            markup += `<line x1="${anchor.x}" y1="${-anchor.y}" x2="${p.x}" y2="${-p.y}" stroke="#2b3a44" stroke-width="2" opacity="0.7" />`;
          }
          markup += `<circle cx="${p.x}" cy="${-p.y}" r="7" fill="#fff" stroke="#2b3a44" stroke-width="2.5" />`;
        } else {
          markup += `<rect x="${p.x - 7}" y="${-p.y - 7}" width="14" height="14" fill="#ff6a13" stroke="#fff" stroke-width="2" />`;
        }
      }
    }
  } else {
    for (const pts of glyph.contours) {
      totalPts += pts.length;
      for (const p of pts) {
        minX = Math.min(minX, p.x);
        maxX = Math.max(maxX, p.x);
      }
    }
  }

  svg.innerHTML = markup;

  const lsb = Number.isFinite(minX) ? Math.round(minX) : "—";
  const rsb = Number.isFinite(maxX) ? Math.round(glyph.width - maxX) : "—";
  $("#insp-stats").innerHTML = `
    <span>Contours: <b>${glyph.contours.length}</b></span>
    <span>Points: <b>${totalPts}</b></span>
    <span>Advance: <b>${glyph.width}</b></span>
    <span>LSB: <b>${lsb}</b></span>
    <span>RSB: <b>${rsb}</b></span>
    <span>UPM: <b>${metrics.upm}</b></span>
  `;
}

$("#ctl-insp-wght").addEventListener("input", (e) => {
  state.inspWeight = Number(e.target.value);
  renderBezierInspector();
});
["insp-fill", "insp-nodes", "insp-metrics"].forEach((id) => {
  $(`#${id}`).addEventListener("change", renderBezierInspector);
});

// ---- HarfBuzz Proofs Gallery ----
function renderProofs(slug) {
  $("#proof-pdf-link").href = `/proofs/${slug}/specimen.pdf?t=${state.cacheBust}`;
  const files = [
    { file: "specimen-brand.png", title: "Brand Specimen — 0utlaw.xyz & Variable Ramp" },
    { file: "waterfall.png", title: "Size Waterfall — Regular 400 vs Black 900" },
    { file: "kerning-proof.png", title: "Spacing, Rhythm & Kerning Proof" },
    { file: "glyph-grid.png", title: "Complete Glyph Repertoire" },
  ];
  const gallery = $("#proofs-gallery");
  gallery.innerHTML = "";
  for (const item of files) {
    const fig = document.createElement("figure");
    fig.className = "proof-frame";
    const cap = document.createElement("figcaption");
    cap.textContent = item.title;
    const img = document.createElement("img");
    img.src = `/proofs/${slug}/${item.file}?t=${state.cacheBust}`;
    img.alt = item.title;
    img.loading = "lazy";
    fig.append(cap, img);
    gallery.appendChild(fig);
  }
}

boot().then(() => {
  applyTesterStyles();
  connectEvents();
});
