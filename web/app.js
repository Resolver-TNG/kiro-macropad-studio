// SPDX-License-Identifier: GPL-2.0-or-later
// Copyright (C) 2026 Resolver-TNG
/* KIRO Macropad Studio — Frontend Controller */

const appState = {
  deviceState: null,
  presets: { built_in: [], backups: [], profiles: [] },
  activeLayer: 0,
  selectedTarget: { type: "key", row: 0, col: 0 }, // or { type: "encoder", direction: 0|1 }
  activeCategory: "shortcuts",
  searchQuery: "",
  activeMacroIndex: 0,
  macrosDraft: [],
  liveTestOn: false,
  liveTimer: null,
  lastPressedSet: new Set(),
  captureActive: false,
  rgbDebounceTimer: null,
};

const CATEGORIES = [
  { id: "shortcuts", label: "⚡ 定番ショートカット" },
  { id: "basic", label: "基本キー" },
  { id: "function", label: "F1–F24" },
  { id: "nav", label: "ナビ / 矢印" },
  { id: "symbol", label: "記号" },
  { id: "jis", label: "日本語 / JIS" },
  { id: "media", label: "メディア" },
  { id: "mouse", label: "マウス" },
  { id: "layer", label: "レイヤー" },
  { id: "macro", label: "マクロ M0–29" },
  { id: "lighting", label: "RGB制御" },
  { id: "modifier", label: "修飾キー" },
  { id: "tapdance", label: "Tap Dance" },
  { id: "custom", label: "MIDIカスタム" },
  { id: "special", label: "透過 / None" },
];

const KIRO_COLOR_PRESETS = [
  { name: "KIRO Purple", swatch: "#9046FF", mode: 32, speed: 96, h: 192, s: 240, v: 165 },
  { name: "Ghost White", swatch: "#F5F3FF", mode: 2, speed: 80, h: 192, s: 18, v: 170 },
  { name: "Lavender Pink", swatch: "#E4AAF6", mode: 6, speed: 75, h: 212, s: 185, v: 165 },
  { name: "Cyber Mint", swatch: "#34D399", mode: 32, speed: 90, h: 112, s: 230, v: 150 },
  { name: "Rainbow Wave", swatch: "linear-gradient(135deg,#f43f5e,#9046ff,#22d3ee)", mode: 14, speed: 110, h: 192, s: 255, v: 150 },
  { name: "Stock Green", swatch: "#4ADE80", mode: 32, speed: 80, h: 50, s: 255, v: 80 },
  { name: "Lights Off", swatch: "#181425", mode: 0, speed: 80, h: 0, s: 0, v: 0 },
];

// Browser KeyboardEvent.code -> QMK Basic Keycode (HID Usage ID)
const DOM_CODE_TO_QMK = {
  KeyA: 0x04, KeyB: 0x05, KeyC: 0x06, KeyD: 0x07, KeyE: 0x08, KeyF: 0x09, KeyG: 0x0A,
  KeyH: 0x0B, KeyI: 0x0C, KeyJ: 0x0D, KeyK: 0x0E, KeyL: 0x0F, KeyM: 0x10, KeyN: 0x11,
  KeyO: 0x12, KeyP: 0x13, KeyQ: 0x14, KeyR: 0x15, KeyS: 0x16, KeyT: 0x17, KeyU: 0x18,
  KeyV: 0x19, KeyW: 0x1A, KeyX: 0x1B, KeyY: 0x1C, KeyZ: 0x1D,
  Digit1: 0x1E, Digit2: 0x1F, Digit3: 0x20, Digit4: 0x21, Digit5: 0x22,
  Digit6: 0x23, Digit7: 0x24, Digit8: 0x25, Digit9: 0x26, Digit0: 0x27,
  Enter: 0x28, Escape: 0x29, Backspace: 0x2A, Tab: 0x2B, Space: 0x2C,
  Minus: 0x2D, Equal: 0x2E, BracketLeft: 0x2F, BracketRight: 0x30, Backslash: 0x31,
  Semicolon: 0x33, Quote: 0x34, Backquote: 0x35, Comma: 0x36, Period: 0x37, Slash: 0x38,
  CapsLock: 0x39,
  F1: 0x3A, F2: 0x3B, F3: 0x3C, F4: 0x3D, F5: 0x3E, F6: 0x3F,
  F7: 0x40, F8: 0x41, F9: 0x42, F10: 0x43, F11: 0x44, F12: 0x45,
  PrintScreen: 0x46, ScrollLock: 0x47, Pause: 0x48,
  Insert: 0x49, Home: 0x4A, PageUp: 0x4B, Delete: 0x4C, End: 0x4D, PageDown: 0x4E,
  ArrowRight: 0x4F, ArrowLeft: 0x50, ArrowDown: 0x51, ArrowUp: 0x52,
  IntlRo: 0x87, KanaMode: 0x88, IntlYen: 0x89, Convert: 0x8A, NonConvert: 0x8B,
  ControlLeft: 0xE0, ShiftLeft: 0xE1, AltLeft: 0xE2, MetaLeft: 0xE3,
  ControlRight: 0xE4, ShiftRight: 0xE5, AltRight: 0xE6, MetaRight: 0xE7,
};

// ---------------- API Helpers ----------------
const SESSION_TOKEN = document.querySelector('meta[name="kiro-session-token"]')?.content || "";

async function apiGet(url) {
  const res = await fetch(url, { cache: "no-store" });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
  return data;
}

async function apiPost(url, body) {
  const res = await fetch(url, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-Session-Token": SESSION_TOKEN,
    },
    body: JSON.stringify(body),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
  return data;
}

function toast(msg, type = "info") {
  const stack = document.getElementById("toastStack");
  const el = document.createElement("div");
  el.className = `toast ${type}`;
  el.textContent = msg;
  stack.appendChild(el);
  setTimeout(() => {
    el.style.opacity = "0";
    el.style.transform = "translateY(8px)";
    setTimeout(() => el.remove(), 220);
  }, 2600);
}

// ---------------- Color Conversions (QMK 0-255 HSV <-> RGB/HEX) ----------------
function qmkHsvToRgb(h255, s255, v255) {
  const h = (h255 / 255) * 360;
  const s = s255 / 255;
  const v = v255 / 255;
  const c = v * s;
  const x = c * (1 - Math.abs(((h / 60) % 2) - 1));
  const m = v - c;
  let r = 0, g = 0, b = 0;
  if (h < 60) [r, g, b] = [c, x, 0];
  else if (h < 120) [r, g, b] = [x, c, 0];
  else if (h < 180) [r, g, b] = [0, c, x];
  else if (h < 240) [r, g, b] = [0, x, c];
  else if (h < 300) [r, g, b] = [x, 0, c];
  else [r, g, b] = [c, 0, x];
  return [Math.round((r + m) * 255), Math.round((g + m) * 255), Math.round((b + m) * 255)];
}

function qmkHsvToHex(h255, s255, v255) {
  const [r, g, b] = qmkHsvToRgb(h255, s255, Math.max(v255, 180));
  return "#" + [r, g, b].map((n) => n.toString(16).padStart(2, "0")).join("");
}

function hexToQmkHsv(hex) {
  const r = parseInt(hex.slice(1, 3), 16) / 255;
  const g = parseInt(hex.slice(3, 5), 16) / 255;
  const b = parseInt(hex.slice(5, 7), 16) / 255;
  const max = Math.max(r, g, b), min = Math.min(r, g, b);
  const d = max - min;
  let h = 0;
  if (d !== 0) {
    if (max === r) h = ((g - b) / d) % 6;
    else if (max === g) h = (b - r) / d + 2;
    else h = (r - g) / d + 4;
    h *= 60;
    if (h < 0) h += 360;
  }
  const s = max === 0 ? 0 : d / max;
  return {
    h: Math.round((h / 360) * 255) % 256,
    s: Math.round(s * 255),
    v: Math.round(max * 255),
  };
}

function applyRgbUnderglowPreview(mode, h, s, v) {
  const under = document.getElementById("rgbUnderglow");
  const single = document.getElementById("rgbUnderglowSingle");
  if (mode === 0 || v === 0) {
    under.style.opacity = "0";
    single.style.opacity = "0";
    return;
  }
  const [r, g, b] = qmkHsvToRgb(h, s, Math.max(v, 155));
  const color = `rgb(${r}, ${g}, ${b})`;
  const op = Math.min(0.88, Math.max(0.22, v / 220)).toFixed(2);
  document.documentElement.style.setProperty("--rgb-glow", color);
  under.style.background = color;
  under.style.opacity = op;
  single.style.background = color;
  single.style.opacity = op;
}

// ---------------- Rendering ----------------
function renderConnectionHeader() {
  const st = appState.deviceState;
  const pill = document.getElementById("connectionPill");
  const txt = document.getElementById("connectionText");
  const sub = document.getElementById("deviceSubtitle");

  if (!st || !st.connected) {
    pill.classList.add("disconnected");
    txt.textContent = "未接続";
    sub.textContent = "Mir T10+ が見つかりません — USB接続を確認してください";
    return;
  }
  pill.classList.remove("disconnected");
  txt.textContent = `${st.device.manufacturer} ${st.device.product} 接続中`;
  sub.textContent = `VID:${st.device.vid} PID:${st.device.pid} · Vial v${st.device.vial_protocol} · UID:${st.device.uid.slice(0, 8)}… · ${st.device.unlocked ? "Unlocked" : "Locked"}`;

  if (st.initial_backup_file) {
    const bb = document.getElementById("backupBadge");
    bb.title = `初回バックアップ保護済み: backups/${st.initial_backup_file}`;
  }
}

function labelClass(info) {
  if (!info) return "";
  if (info.qmk === "KC_TRNS") return "is-trns";
  if (info.category === "shortcut") return "is-shortcut";
  if (info.category === "macro") return "is-macro";
  if (info.category === "layer") return "is-layer";
  return "";
}

function renderMacropadVisual() {
  const st = appState.deviceState;
  if (!st) return;

  const layer = appState.activeLayer;
  const grid = document.getElementById("padGrid3x3");
  grid.innerHTML = "";

  // Render 3x3 keys: rows 0..2, cols 0..2
  for (let r = 0; r < 3; r++) {
    for (let c = 0; c < 3; c++) {
      const info = st.keymap_info[layer][r][c];
      const btn = document.createElement("button");
      btn.className = "keycap keycap-art";
      btn.style.setProperty("--art-x", `${c * 50}%`);
      btn.style.setProperty("--art-y", `${r * 50}%`);
      btn.dataset.row = r;
      btn.dataset.col = c;
      if (appState.selectedTarget.type === "key" && appState.selectedTarget.row === r && appState.selectedTarget.col === c) {
        btn.classList.add("selected");
      }
      if (appState.lastPressedSet.has(`${r},${c}`)) {
        btn.classList.add("pressed");
      }
      btn.innerHTML = `
        <span class="key-coord">${r},${c}</span>
        <span class="key-label ${labelClass(info)}">${escapeHtml(info.label)}</span>
      `;
      btn.title = `Row ${r}, Col ${c}: ${info.qmk} (${info.hex})`;
      btn.addEventListener("click", () => selectTarget({ type: "key", row: r, col: c }));
      grid.appendChild(btn);
    }
  }

  // Encoder Push (0,3)
  const encPushInfo = st.keymap_info[layer][0][3];
  const btnEncPush = document.getElementById("btnEncPush");
  document.getElementById("lblEncPush").textContent = encPushInfo.label;
  btnEncPush.classList.toggle(
    "selected",
    appState.selectedTarget.type === "key" && appState.selectedTarget.row === 0 && appState.selectedTarget.col === 3
  );
  btnEncPush.classList.toggle("pressed", appState.lastPressedSet.has("0,3"));

  // Encoder CCW (dir 0) & CW (dir 1)
  const encInfo = st.encoders_info[layer];
  document.getElementById("lblEncCCW").textContent = encInfo.ccw.label;
  document.getElementById("lblEncCW").textContent = encInfo.cw.label;
  document.getElementById("btnEncCCW").classList.toggle(
    "selected",
    appState.selectedTarget.type === "encoder" && appState.selectedTarget.direction === 0
  );
  document.getElementById("btnEncCW").classList.toggle(
    "selected",
    appState.selectedTarget.type === "encoder" && appState.selectedTarget.direction === 1
  );

  // Black Key (2,3)
  const blackInfo = st.keymap_info[layer][2][3];
  const btnBlack = document.getElementById("btnBlackKey");
  const lblBlack = document.getElementById("lblBlackKey");
  lblBlack.textContent = blackInfo.label;
  lblBlack.className = `key-label ${labelClass(blackInfo)}`;
  btnBlack.classList.toggle(
    "selected",
    appState.selectedTarget.type === "key" && appState.selectedTarget.row === 2 && appState.selectedTarget.col === 3
  );
  btnBlack.classList.toggle("pressed", appState.lastPressedSet.has("2,3"));

  renderSelectionBar();
}

function getSelectedInfo() {
  const st = appState.deviceState;
  if (!st) return null;
  const layer = appState.activeLayer;
  const t = appState.selectedTarget;
  if (t.type === "encoder") {
    return t.direction === 0 ? st.encoders_info[layer].ccw : st.encoders_info[layer].cw;
  }
  return st.keymap_info[layer][t.row][t.col];
}

function renderSelectionBar() {
  const info = getSelectedInfo();
  if (!info) return;
  const t = appState.selectedTarget;
  const badge = document.getElementById("selSlotBadge");
  if (t.type === "encoder") {
    badge.textContent = `ENCODER ${t.direction === 0 ? "↺ CCW" : "↻ CW"} · L${appState.activeLayer}`;
  } else if (t.row === 0 && t.col === 3) {
    badge.textContent = `KNOB PUSH (0, 3) · L${appState.activeLayer}`;
  } else if (t.row === 2 && t.col === 3) {
    badge.textContent = `BLACK KEY (2, 3) · L${appState.activeLayer}`;
  } else {
    badge.textContent = `KEY (${t.row}, ${t.col}) · L${appState.activeLayer}`;
  }
  document.getElementById("selCurrentLabel").textContent = info.label;
  document.getElementById("selCurrentQmk").textContent = `${info.qmk} (${info.hex})`;
}

function renderKeycodePicker() {
  const st = appState.deviceState;
  if (!st) return;

  const pills = document.getElementById("catPills");
  pills.innerHTML = "";
  for (const cat of CATEGORIES) {
    const btn = document.createElement("button");
    btn.className = `cat-pill ${appState.activeCategory === cat.id && !appState.searchQuery ? "active" : ""}`;
    btn.textContent = cat.label;
    btn.addEventListener("click", () => {
      appState.activeCategory = cat.id;
      appState.searchQuery = "";
      document.getElementById("keySearch").value = "";
      renderKeycodePicker();
    });
    pills.appendChild(btn);
  }

  const grid = document.getElementById("keyPickerGrid");
  grid.innerHTML = "";
  let items = [];
  const q = appState.searchQuery.trim().toLowerCase();
  if (q) {
    for (const cat of CATEGORIES) {
      const list = st.catalog[cat.id] || [];
      for (const item of list) {
        const hay = `${item.label} ${item.qmk || ""} ${item.desc || ""}`.toLowerCase();
        if (hay.includes(q)) items.push(item);
      }
    }
  } else {
    items = st.catalog[appState.activeCategory] || [];
  }

  for (const item of items) {
    const btn = document.createElement("button");
    btn.className = "picker-key";
    btn.innerHTML = `<strong>${escapeHtml(item.label)}</strong>${item.desc ? `<small>${escapeHtml(item.desc)}</small>` : `<small>${escapeHtml(item.qmk || "")}</small>`}`;
    btn.addEventListener("click", () => assignKeycode(item.code));
    grid.appendChild(btn);
  }

  // Populate Shortcut Builder base keys once
  const sel = document.getElementById("builderBaseKey");
  if (sel.options.length === 0) {
    const allBasic = [
      ...(st.catalog.basic || []),
      ...(st.catalog.symbol || []),
      ...(st.catalog.function || []),
      ...(st.catalog.nav || []),
      ...(st.catalog.jis || []),
    ];
    for (const k of allBasic) {
      const opt = document.createElement("option");
      opt.value = k.code;
      opt.textContent = `${k.label} (${k.qmk})`;
      sel.appendChild(opt);
    }
    sel.value = String(0x0006); // KC_C default
  }
}

// ---------------- Macros UI ----------------
function renderMacroStudio() {
  const st = appState.deviceState;
  if (!st) return;

  const list = document.getElementById("macroSlotList");
  list.innerHTML = "";
  const bufSize = st.macros.buffer_size || 3303;
  const estBytes = estimateMacrosBytes(appState.macrosDraft);
  document.getElementById("macroMemText").textContent = `${estBytes} / ${bufSize} B`;
  document.getElementById("macroMemBar").style.width = `${Math.min(100, (estBytes / bufSize) * 100)}%`;

  for (let i = 0; i < appState.macrosDraft.length; i++) {
    const steps = appState.macrosDraft[i];
    const btn = document.createElement("button");
    btn.className = `macro-slot-btn ${i === appState.activeMacroIndex ? "active" : ""}`;
    btn.innerHTML = `<span><strong>M${i}</strong></span>${steps.length ? `<span class="slot-pill">${steps.length} step</span>` : `<span class="mono-muted">empty</span>`}`;
    btn.addEventListener("click", () => {
      appState.activeMacroIndex = i;
      renderMacroStudio();
    });
    list.appendChild(btn);
  }

  document.getElementById("macroEditorTitle").textContent = `Macro M${appState.activeMacroIndex}`;
  document.getElementById("btnAssignMacroToKey").textContent = `選択キーへ M${appState.activeMacroIndex} を割当`;

  const stepsBox = document.getElementById("macroSteps");
  stepsBox.innerHTML = "";
  const curSteps = appState.macrosDraft[appState.activeMacroIndex] || [];

  if (curSteps.length === 0) {
    stepsBox.innerHTML = `<div class="muted-note" style="text-align:center;padding:42px 0;">ステップがまだありません。下のボタンまたはテンプレートから追加してください。</div>`;
    return;
  }

  const basicChoices = [
    ...(st.catalog.modifier || []),
    ...(st.catalog.basic || []),
    ...(st.catalog.symbol || []),
    ...(st.catalog.nav || []),
    ...(st.catalog.function || []),
  ];

  curSteps.forEach((step, idx) => {
    const row = document.createElement("div");
    row.className = "macro-step-row";

    const badge = document.createElement("span");
    badge.className = `step-type-badge step-${step.type}`;
    badge.textContent = step.type;
    row.appendChild(badge);

    if (step.type === "text") {
      const inp = document.createElement("input");
      inp.type = "text";
      inp.className = "text-input";
      inp.value = step.text || "";
      inp.placeholder = "送信する ASCII テキスト...";
      inp.addEventListener("input", (e) => {
        step.text = e.target.value;
        updateMacroMemIndicator();
      });
      row.appendChild(inp);
    } else if (step.type === "delay") {
      const inp = document.createElement("input");
      inp.type = "number";
      inp.min = 0;
      inp.max = 10000;
      inp.className = "text-input";
      inp.value = step.ms ?? 50;
      inp.addEventListener("input", (e) => {
        step.ms = Math.max(0, parseInt(e.target.value || "0", 10));
      });
      row.appendChild(inp);
    } else {
      const sel = document.createElement("select");
      sel.className = "select-input";
      for (const k of basicChoices) {
        const opt = document.createElement("option");
        opt.value = k.code;
        opt.textContent = `${k.label} (${k.qmk})`;
        sel.appendChild(opt);
      }
      sel.value = String(step.keycode ?? 0x04);
      sel.addEventListener("change", (e) => {
        step.keycode = parseInt(e.target.value, 10);
      });
      row.appendChild(sel);
    }

    const btnUp = document.createElement("button");
    btnUp.className = "btn btn-ghost";
    btnUp.textContent = "↑";
    btnUp.disabled = idx === 0;
    btnUp.addEventListener("click", () => {
      [curSteps[idx - 1], curSteps[idx]] = [curSteps[idx], curSteps[idx - 1]];
      renderMacroStudio();
    });

    const btnDown = document.createElement("button");
    btnDown.className = "btn btn-ghost";
    btnDown.textContent = "↓";
    btnDown.disabled = idx === curSteps.length - 1;
    btnDown.addEventListener("click", () => {
      [curSteps[idx + 1], curSteps[idx]] = [curSteps[idx], curSteps[idx + 1]];
      renderMacroStudio();
    });

    const btnDel = document.createElement("button");
    btnDel.className = "btn btn-danger";
    btnDel.textContent = "✕";
    btnDel.addEventListener("click", () => {
      curSteps.splice(idx, 1);
      renderMacroStudio();
    });

    row.append(btnUp, btnDown, btnDel);
    stepsBox.appendChild(row);
  });
}

function estimateMacrosBytes(macros) {
  let total = 1;
  for (const m of macros) {
    for (const s of m) {
      if (s.type === "text") total += new TextEncoder().encode(s.text || "").length;
      else if (s.type === "delay") total += 4;
      else total += (s.keycode || 0) < 256 ? 3 : 4;
    }
    total += 1;
  }
  return total;
}

function updateMacroMemIndicator() {
  const bufSize = appState.deviceState?.macros?.buffer_size || 3303;
  const est = estimateMacrosBytes(appState.macrosDraft);
  document.getElementById("macroMemText").textContent = `${est} / ${bufSize} B`;
  document.getElementById("macroMemBar").style.width = `${Math.min(100, (est / bufSize) * 100)}%`;
}

// ---------------- Lighting UI ----------------
function renderLightingPanel() {
  const st = appState.deviceState;
  if (!st) return;
  const lg = st.lighting;

  const presetGrid = document.getElementById("colorPresetGrid");
  presetGrid.innerHTML = "";
  for (const cp of KIRO_COLOR_PRESETS) {
    const btn = document.createElement("button");
    btn.className = "color-preset-btn";
    btn.innerHTML = `<span class="swatch" style="background:${cp.swatch}"></span><span>${cp.name}</span>`;
    btn.addEventListener("click", () => {
      document.getElementById("rgbEffectSelect").value = String(cp.mode);
      document.getElementById("rngHue").value = String(cp.h);
      document.getElementById("rngSat").value = String(cp.s);
      document.getElementById("rngVal").value = String(cp.v);
      document.getElementById("rngSpeed").value = String(cp.speed);
      syncLightingLabelsAndSend(true);
    });
    presetGrid.appendChild(btn);
  }

  const sel = document.getElementById("rgbEffectSelect");
  sel.innerHTML = "";
  for (const ef of lg.supported_effects) {
    const opt = document.createElement("option");
    opt.value = ef.id;
    opt.textContent = `${ef.id}: ${ef.name}`;
    sel.appendChild(opt);
  }
  document.getElementById("effectCountLabel").textContent = String(lg.supported_effects.length);
  sel.value = String(lg.mode);

  document.getElementById("rngHue").value = String(lg.hsv.h);
  document.getElementById("rngSat").value = String(lg.hsv.s);
  document.getElementById("rngVal").value = String(lg.hsv.v);
  document.getElementById("rngSpeed").value = String(lg.speed);
  updateLightingReadouts(lg.mode, lg.speed, lg.hsv.h, lg.hsv.s, lg.hsv.v);

  // Device Telemetry Spec List
  const dl = document.getElementById("deviceSpecList");
  const d = st.device;
  dl.innerHTML = `
    <dt>Hardware</dt><dd>${escapeHtml(d.manufacturer)} ${escapeHtml(d.product)}</dd>
    <dt>VID / PID</dt><dd>${d.vid} / ${d.pid}</dd>
    <dt>Serial</dt><dd>${escapeHtml(d.serial)}</dd>
    <dt>Vial UID</dt><dd>${d.uid}</dd>
    <dt>Protocol</dt><dd>VIA v${d.via_protocol} / Vial v${d.vial_protocol}</dd>
    <dt>Matrix</dt><dd>${st.matrix.rows} × ${st.matrix.cols} (${st.layer_count} Layers)</dd>
    <dt>RGB Engine</dt><dd>VialRGB v${lg.version} (${lg.led_count} LEDs)</dd>
    <dt>Macros</dt><dd>${st.macros.count} slots / ${st.macros.buffer_size} B</dd>
    <dt>Tap Dance / Combo</dt><dd>${st.dynamic_entries.tap_dance} / ${st.dynamic_entries.combo}</dd>
  `;
}

function updateLightingReadouts(mode, speed, h, s, v) {
  document.getElementById("valHue").textContent = h;
  document.getElementById("valSat").textContent = s;
  document.getElementById("valVal").textContent = v;
  document.getElementById("valSpeed").textContent = speed;
  document.getElementById("rgbHsvReadout").textContent = `H:${h} S:${s} V:${v}`;
  document.getElementById("rgbHexPicker").value = qmkHsvToHex(h, s, v);
  applyRgbUnderglowPreview(mode, h, s, v);
}

function syncLightingLabelsAndSend(immediate = false) {
  const mode = parseInt(document.getElementById("rgbEffectSelect").value, 10);
  const h = parseInt(document.getElementById("rngHue").value, 10);
  const s = parseInt(document.getElementById("rngSat").value, 10);
  const v = parseInt(document.getElementById("rngVal").value, 10);
  const speed = parseInt(document.getElementById("rngSpeed").value, 10);
  updateLightingReadouts(mode, speed, h, s, v);

  const send = async () => {
    try {
      await apiPost("/api/lighting", { mode, speed, hsv: { h, s, v }, save: false });
      if (appState.deviceState) {
        appState.deviceState.lighting.mode = mode;
        appState.deviceState.lighting.speed = speed;
        appState.deviceState.lighting.hsv = { h, s, v };
      }
    } catch (err) {
      toast(`RGB設定エラー: ${err.message}`, "error");
    }
  };

  clearTimeout(appState.rgbDebounceTimer);
  if (immediate) send();
  else appState.rgbDebounceTimer = setTimeout(send, 70);
}

// ---------------- Presets & Backups UI ----------------
function renderPresetsPanel() {
  const { built_in, backups, profiles } = appState.presets;

  const grid = document.getElementById("builtInPresetGrid");
  grid.innerHTML = "";
  for (const p of built_in) {
    const card = document.createElement("div");
    card.className = "preset-card";
    const previewCells = (p.preview_layer0 || [])
      .flatMap((row, rIdx) =>
        row.map((lbl, cIdx) => `<div class="mini-cell ${rIdx === 1 && cIdx === 3 ? "empty" : ""}">${rIdx === 1 && cIdx === 3 ? "—" : escapeHtml(lbl)}</div>`)
      )
      .join("");
    card.innerHTML = `
      <div>
        <div class="preset-head">
          <h4>${escapeHtml(p.name)}</h4>
          <span class="preset-badge">${escapeHtml(p.badge || "PRESET")}</span>
        </div>
        <p class="preset-desc">${escapeHtml(p.description)}</p>
      </div>
      <div class="mini-grid-preview">${previewCells}</div>
      <button class="btn btn-primary" data-apply-preset="${p.id}">このプリセットを実機へ適用</button>
    `;
    card.querySelector("button").addEventListener("click", () => applyBuiltInPreset(p));
    grid.appendChild(card);
  }

  renderSavedList("userProfileList", profiles, true);
  renderSavedList("backupList", backups, false);
}

function renderSavedList(containerId, items, allowDelete) {
  const el = document.getElementById(containerId);
  el.innerHTML = "";
  if (!items || items.length === 0) {
    el.innerHTML = `<div class="muted-note">保存済みデータはありません。</div>`;
    return;
  }
  for (const item of items) {
    const row = document.createElement("div");
    row.className = "saved-item";
    row.innerHTML = `
      <div class="saved-meta">
        <strong>${escapeHtml(item.name)}</strong>
        <span>${escapeHtml(item.created_at || item.filename)}</span>
      </div>
      <div class="btn-group">
        <button class="btn btn-primary btn-apply-saved">復元 / 適用</button>
        ${allowDelete ? `<button class="btn btn-danger btn-del-saved">削除</button>` : ""}
      </div>
    `;
    row.querySelector(".btn-apply-saved").addEventListener("click", async () => {
      if (!confirm(`「${item.name}」を実機へ書き込みますか？`)) return;
      await applyProfileObject(item.data, item.name);
    });
    if (allowDelete) {
      row.querySelector(".btn-del-saved").addEventListener("click", async () => {
        if (!confirm(`プロファイル「${item.name}」を削除しますか？`)) return;
        try {
          await apiPost("/api/profiles/delete", { filename: item.filename });
          toast("プロファイルを削除しました", "success");
          await loadPresets();
        } catch (err) {
          toast(err.message, "error");
        }
      });
    }
    el.appendChild(row);
  }
}

// ---------------- Device Actions ----------------
function selectTarget(target) {
  appState.selectedTarget = target;
  renderMacropadVisual();
}

async function assignKeycode(keycode) {
  if (!appState.deviceState) return;
  const layer = appState.activeLayer;
  const t = appState.selectedTarget;
  try {
    if (t.type === "encoder") {
      const res = await apiPost("/api/encoder", { layer, index: 0, direction: t.direction, keycode });
      appState.deviceState.encoders[layer][t.direction === 0 ? "ccw" : "cw"] = keycode;
      appState.deviceState.encoders_info[layer][t.direction === 0 ? "ccw" : "cw"] = res.info;
      toast(`Encoder ${t.direction === 0 ? "CCW" : "CW"} (L${layer}) → ${res.info.label}`, "success");
    } else {
      const res = await apiPost("/api/key", { layer, row: t.row, col: t.col, keycode });
      appState.deviceState.keymap[layer][t.row][t.col] = keycode;
      appState.deviceState.keymap_info[layer][t.row][t.col] = res.info;
      toast(`Key (${t.row},${t.col}) L${layer} → ${res.info.label}`, "success");
    }
    renderMacropadVisual();
  } catch (err) {
    toast(`書込エラー: ${err.message}`, "error");
  }
}

async function applyBuiltInPreset(preset) {
  if (!confirm(`プリセット「${preset.name}」を実機の全レイヤーへ書き込みますか？（初回バックアップからいつでも復元できます）`)) return;
  const applyLighting = document.getElementById("chkApplyPresetLighting").checked;
  try {
    const res = await apiPost("/api/presets/apply", { preset_id: preset.id, apply_lighting: applyLighting });
    appState.deviceState = res.state;
    syncAllViews();
    toast(`プリセット「${preset.name}」を適用しました`, "success");
  } catch (err) {
    toast(`適用エラー: ${err.message}`, "error");
  }
}

async function applyProfileObject(profileObj, label) {
  const applyLighting = document.getElementById("chkApplyPresetLighting").checked;
  try {
    const res = await apiPost("/api/presets/apply", { profile: profileObj, apply_lighting: applyLighting });
    appState.deviceState = res.state;
    syncAllViews();
    toast(`「${label}」を実機へ適用しました`, "success");
  } catch (err) {
    toast(`適用エラー: ${err.message}`, "error");
  }
}

// ---------------- Live Matrix Tester ----------------
function toggleLiveTest() {
  appState.liveTestOn = !appState.liveTestOn;
  const btn = document.getElementById("btnLiveTest");
  const panel = document.getElementById("livePanel");
  btn.classList.toggle("live-on", appState.liveTestOn);
  panel.classList.toggle("hidden", !appState.liveTestOn);

  if (appState.liveTestOn) {
    appState.liveTimer = setInterval(pollMatrix, 95);
    toast("Live Matrix Tester を開始しました", "success");
  } else {
    clearInterval(appState.liveTimer);
    appState.liveTimer = null;
    appState.lastPressedSet.clear();
    renderMacropadVisual();
  }
}

async function pollMatrix() {
  try {
    const data = await apiGet("/api/matrix");
    const nextSet = new Set((data.pressed || []).map(([r, c]) => `${r},${c}`));
    let changed = nextSet.size !== appState.lastPressedSet.size;
    if (!changed) {
      for (const k of nextSet) if (!appState.lastPressedSet.has(k)) changed = true;
    }
    if (changed) {
      for (const k of nextSet) {
        if (!appState.lastPressedSet.has(k)) {
          const [r, c] = k.split(",").map(Number);
          const info = appState.deviceState?.keymap_info?.[appState.activeLayer]?.[r]?.[c];
          appendLiveLog(`PRESS (${r},${c}) → ${info ? info.label : k}`);
        }
      }
      appState.lastPressedSet = nextSet;
      renderMacropadVisual();
    }
  } catch (_) {
    // Ignore transient poll glitches
  }
}

function appendLiveLog(line) {
  const log = document.getElementById("liveLog");
  if (log.textContent === "待機中...") log.textContent = "";
  const ts = new Date().toLocaleTimeString("ja-JP", { hour12: false });
  log.textContent = `[${ts}] ${line}\n` + log.textContent.slice(0, 800);
}

// ---------------- Keyboard Capture Modal ----------------
function openCaptureModal() {
  appState.captureActive = true;
  document.getElementById("capturePreview").textContent = "キー入力待ち...";
  document.getElementById("captureModal").classList.remove("hidden");
}

function closeCaptureModal() {
  appState.captureActive = false;
  document.getElementById("captureModal").classList.add("hidden");
}

window.addEventListener("keydown", async (e) => {
  if (!appState.captureActive) return;
  e.preventDefault();
  e.stopPropagation();

  if (e.code === "Escape" && !e.ctrlKey && !e.shiftKey && !e.altKey && !e.metaKey) {
    closeCaptureModal();
    return;
  }

  // Wait if user only pressed a modifier so they can press the combination key
  if (["ControlLeft", "ControlRight", "ShiftLeft", "ShiftRight", "AltLeft", "AltRight", "MetaLeft", "MetaRight"].includes(e.code)) {
    const mods = [];
    if (e.ctrlKey) mods.push("Ctrl");
    if (e.shiftKey) mods.push("Shift");
    if (e.altKey) mods.push("Alt");
    if (e.metaKey) mods.push("Win");
    document.getElementById("capturePreview").textContent = mods.join(" + ") + " + ...";
    return;
  }

  const base = DOM_CODE_TO_QMK[e.code];
  if (!base) {
    document.getElementById("capturePreview").textContent = `未対応キー: ${e.code}`;
    return;
  }

  let mod = 0;
  if (e.ctrlKey) mod |= 0x01;
  if (e.shiftKey) mod |= 0x02;
  if (e.altKey) mod |= 0x04;
  if (e.metaKey) mod |= 0x08;
  const kc = (mod << 8) | base;

  const mods = [];
  if (e.ctrlKey) mods.push("Ctrl");
  if (e.shiftKey) mods.push("Shift");
  if (e.altKey) mods.push("Alt");
  if (e.metaKey) mods.push("Win");
  mods.push(e.key.length === 1 ? e.key.toUpperCase() : e.code);
  document.getElementById("capturePreview").textContent = mods.join(" + ");

  closeCaptureModal();
  await assignKeycode(kc);
});

// ---------------- Bootstrap & Event Wiring ----------------
function syncAllViews() {
  renderConnectionHeader();
  if (!appState.deviceState) return;
  appState.macrosDraft = JSON.parse(JSON.stringify(appState.deviceState.macros.items || []));
  renderMacropadVisual();
  renderKeycodePicker();
  renderMacroStudio();
  renderLightingPanel();
}

async function loadState(forceReconnect = false) {
  try {
    const state = await apiGet(`/api/state${forceReconnect ? "?reconnect=1" : ""}`);
    appState.deviceState = state;
    syncAllViews();
  } catch (err) {
    appState.deviceState = null;
    renderConnectionHeader();
    toast(err.message, "error");
  }
}

async function loadPresets() {
  try {
    appState.presets = await apiGet("/api/presets");
    renderPresetsPanel();
  } catch (err) {
    toast(`プリセット読込失敗: ${err.message}`, "error");
  }
}

function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function wireEvents() {
  // Navigation tabs
  document.querySelectorAll(".nav-tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      document.querySelectorAll(".nav-tab").forEach((t) => t.classList.remove("active"));
      document.querySelectorAll(".tab-pane").forEach((p) => p.classList.remove("active"));
      tab.classList.add("active");
      document.getElementById(`pane-${tab.dataset.tab}`).classList.add("active");
    });
  });

  // Layer switch
  document.querySelectorAll(".layer-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".layer-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      appState.activeLayer = parseInt(btn.dataset.layer, 10);
      renderMacropadVisual();
    });
  });

  // KIRO Art overlay toggle
  document.getElementById("toggleGhostArt").addEventListener("change", (e) => {
    document.getElementById("macropadChassis").classList.toggle("hide-art", !e.target.checked);
  });

  // Fixed right-column slots
  document.getElementById("btnEncPush").addEventListener("click", () => selectTarget({ type: "key", row: 0, col: 3 }));
  document.getElementById("btnBlackKey").addEventListener("click", () => selectTarget({ type: "key", row: 2, col: 3 }));
  document.getElementById("btnEncCCW").addEventListener("click", () => selectTarget({ type: "encoder", direction: 0 }));
  document.getElementById("btnEncCW").addEventListener("click", () => selectTarget({ type: "encoder", direction: 1 }));

  // Topbar actions
  document.getElementById("btnRefresh").addEventListener("click", async () => {
    await loadState(true);
    await loadPresets();
    toast("実機と再同期しました", "success");
  });
  document.getElementById("btnLiveTest").addEventListener("click", toggleLiveTest);
  document.getElementById("btnClearLiveLog").addEventListener("click", () => {
    document.getElementById("liveLog").textContent = "待機中...";
  });

  // Quick selection controls
  document.getElementById("btnCaptureKey").addEventListener("click", openCaptureModal);
  document.getElementById("btnCancelCapture").addEventListener("click", closeCaptureModal);
  document.getElementById("btnAssignTrns").addEventListener("click", () => assignKeycode(0x0001));
  document.getElementById("btnAssignNone").addEventListener("click", () => assignKeycode(0x0000));

  // Shortcut builder
  document.getElementById("btnApplyShortcut").addEventListener("click", async () => {
    const base = parseInt(document.getElementById("builderBaseKey").value, 10);
    const res = await apiPost("/api/shortcut-code", {
      base_code: base,
      ctrl: document.getElementById("modCtrl").checked,
      shift: document.getElementById("modShift").checked,
      alt: document.getElementById("modAlt").checked,
      gui: document.getElementById("modGui").checked,
    });
    await assignKeycode(res.keycode);
  });

  // Search box
  document.getElementById("keySearch").addEventListener("input", (e) => {
    appState.searchQuery = e.target.value;
    renderKeycodePicker();
  });

  // Macro controls
  document.querySelectorAll("[data-add-step]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const type = btn.dataset.addStep;
      const cur = appState.macrosDraft[appState.activeMacroIndex];
      if (type === "text") cur.push({ type: "text", text: "" });
      else if (type === "delay") cur.push({ type: "delay", ms: 50 });
      else cur.push({ type, keycode: type === "tap" ? 0x06 : 0xE0 });
      renderMacroStudio();
    });
  });

  document.querySelectorAll("[data-tpl]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const idx = appState.activeMacroIndex;
      const tpl = btn.dataset.tpl;
      if (tpl === "copy") appState.macrosDraft[idx] = [{ type: "down", keycode: 0xE0 }, { type: "tap", keycode: 0x06 }, { type: "up", keycode: 0xE0 }];
      else if (tpl === "paste") appState.macrosDraft[idx] = [{ type: "down", keycode: 0xE0 }, { type: "tap", keycode: 0x19 }, { type: "up", keycode: 0xE0 }];
      else if (tpl === "kiro_spec") appState.macrosDraft[idx] = [{ type: "text", text: "/spec " }];
      else if (tpl === "git_status") appState.macrosDraft[idx] = [{ type: "text", text: "git status" }, { type: "tap", keycode: 0x28 }];
      else if (tpl === "clear") appState.macrosDraft[idx] = [];
      renderMacroStudio();
    });
  });

  document.getElementById("btnSaveMacros").addEventListener("click", async () => {
    try {
      const res = await apiPost("/api/macros", { items: appState.macrosDraft });
      if (appState.deviceState) {
        appState.deviceState.macros.items = JSON.parse(JSON.stringify(appState.macrosDraft));
        appState.deviceState.macros.used_bytes = res.used_bytes;
      }
      toast(`マクロを実機へ保存しました (${res.used_bytes} / ${res.buffer_size} B)`, "success");
    } catch (err) {
      toast(`マクロ保存エラー: ${err.message}`, "error");
    }
  });

  document.getElementById("btnAssignMacroToKey").addEventListener("click", () => {
    assignKeycode(0x7700 + appState.activeMacroIndex);
  });

  // Lighting controls
  document.getElementById("rgbEffectSelect").addEventListener("change", () => syncLightingLabelsAndSend(true));
  ["rngHue", "rngSat", "rngVal", "rngSpeed"].forEach((id) => {
    document.getElementById(id).addEventListener("input", () => syncLightingLabelsAndSend(false));
  });
  document.getElementById("rgbHexPicker").addEventListener("input", (e) => {
    const hsv = hexToQmkHsv(e.target.value);
    document.getElementById("rngHue").value = String(hsv.h);
    document.getElementById("rngSat").value = String(hsv.s);
    syncLightingLabelsAndSend(false);
  });
  document.getElementById("btnSaveLighting").addEventListener("click", async () => {
    try {
      await apiPost("/api/lighting/save", {});
      toast("現在の RGB ライティングを実機 EEPROM に保存しました", "success");
    } catch (err) {
      toast(`保存エラー: ${err.message}`, "error");
    }
  });

  // Profile Save / Export / Import / Backup
  document.getElementById("btnSaveProfile").addEventListener("click", async () => {
    const name = document.getElementById("inpProfileName").value.trim() || "My KIRO Profile";
    const description = document.getElementById("inpProfileDesc").value.trim();
    try {
      await apiPost("/api/profiles/save", { name, description, kind: "profile" });
      document.getElementById("inpProfileName").value = "";
      document.getElementById("inpProfileDesc").value = "";
      toast(`プロファイル「${name}」を保存しました`, "success");
      await loadPresets();
    } catch (err) {
      toast(err.message, "error");
    }
  });

  document.getElementById("btnCreateBackup").addEventListener("click", async () => {
    try {
      await apiPost("/api/profiles/save", { name: "手動バックアップ", kind: "backup" });
      toast("現在の実機設定をバックアップしました", "success");
      await loadPresets();
    } catch (err) {
      toast(err.message, "error");
    }
  });

  document.getElementById("btnExportJson").addEventListener("click", () => {
    if (!appState.deviceState) return;
    const payload = {
      name: "KIRO Macropad Export",
      exported_at: new Date().toISOString(),
      device: appState.deviceState.device,
      keymap: appState.deviceState.keymap,
      encoders: appState.deviceState.encoders,
      macros: appState.deviceState.macros,
      lighting: {
        mode: appState.deviceState.lighting.mode,
        speed: appState.deviceState.lighting.speed,
        hsv: appState.deviceState.lighting.hsv,
      },
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `kiro-macropad-${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(a.href);
    toast("JSON をエクスポートしました", "success");
  });

  document.getElementById("inpImportJson").addEventListener("change", async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const data = JSON.parse(await file.text());
      if (!confirm(`インポートファイル「${file.name}」を実機へ書き込みますか？`)) return;
      await applyProfileObject(data, file.name);
    } catch (err) {
      toast(`インポート失敗: ${err.message}`, "error");
    } finally {
      e.target.value = "";
    }
  });
}

(async function init() {
  wireEvents();
  await loadState(false);
  await loadPresets();
})();
