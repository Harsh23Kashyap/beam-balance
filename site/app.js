import { evidenceHash } from "./integrity.js";
import { calculate, arms } from "./core.js";
const $ = (id) => document.getElementById(id),
  NS = "http://www.w3.org/2000/svg";
const names = {
  first: "First hypothesis",
  multiset_medoid: "Duplicate-counted consensus",
  distinct_medoid: "Distinct-vote consensus",
  rank_weighted_medoid: "Dominant-rank control",
};
const demo = [
  "we go to the park",
  "we we go to the park",
  "we we go to the park",
  "we we go to the park",
  "we go to a park",
];
let data,
  current,
  local,
  timer = null,
  undo = null,
  serial = 0,
  localLines;
const noteCache = new Map(),
  shardCache = new Map();
let dataReady = false,
  rowReady = false,
  overviewEpoch = 0,
  hasLoaded = false,
  motionObserver,
  figureObserver;
const motionPreference = matchMedia("(prefers-reduced-motion: reduce)");
const fmt = (n) => n.toLocaleString("en-US", { maximumFractionDigits: 3 });
function svg(tag, attrs, text) {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text !== undefined) e.textContent = text;
  return e;
}
function matrix(target, values, title) {
  const table = $(target);
  table.replaceChildren();
  const cap = document.createElement("caption");
  cap.textContent = title;
  table.append(cap);
  const head = document.createElement("tr");
  for (const v of ["Candidate", 1, 2, 3, 4, 5]) {
    const th = document.createElement("th");
    th.scope = "col";
    th.textContent = v;
    head.append(th);
  }
  table.append(head);
  values.forEach((row, i) => {
    const tr = document.createElement("tr"),
      label = document.createElement("th");
    label.scope = "row";
    label.textContent = i + 1;
    tr.append(label);
    for (const n of row) {
      const td = document.createElement("td");
      td.textContent = n;
      tr.append(td);
    }
    table.append(tr);
  });
}
function stop() {
  clearTimeout(timer);
  timer = null;
  document
    .querySelectorAll("#votes *")
    .forEach((e) => e.getAnimations().forEach((a) => a.cancel()));
  if ($("replay")) $("replay").textContent = "Replay vote grouping";
}
function localDraw() {
  stop();
  const drawing = $("votes");
  drawing.replaceChildren();
  if (!local) return;
  const width = drawing.getBoundingClientRect().width;
  if (width < 200) return;
  drawing.setAttribute("viewBox", `0 0 ${width} 270`);
  const left = 110,
    right = width - 78,
    y = (i) => 30 + 50 * i;
  localLines.forEach((line, i) => {
    const representative = local.unique.find(
      (j) =>
        line.trim().split(/\s+/).join(" ") ===
        localLines[j].trim().split(/\s+/).join(" "),
    );
    drawing.append(
      svg("path", {
        d: `M${left} ${y(i)} C${left + (right - left) * 0.5} ${y(i)},${left + (right - left) * 0.5} ${y(representative)},${right} ${y(representative)}`,
        fill: "none",
        stroke: "#657f90",
        "stroke-width": 2,
        "data-motion": "true",
        "data-candidate": i,
        "data-group": local.unique.indexOf(representative),
      }),
      svg("circle", { cx: left, cy: y(i), r: 4, fill: "#45677c" }),
      svg(
        "text",
        { x: 4, y: y(i) + 5, "font-size": 14, fill: "#293d4b" },
        "Candidate " + (i + 1),
      ),
    );
  });
  local.unique.forEach((i, j) =>
    drawing.append(
      svg("circle", { cx: right, cy: y(i), r: 6, fill: "#45677c" }),
      svg(
        "text",
        { x: right + 12, y: y(i) + 5, "font-size": 14, fill: "#293d4b" },
        "Unique " + (j + 1),
      ),
    ),
  );
  drawing.setAttribute(
    "aria-label",
    `Authored or locally entered candidates: five entries, ${local.unique.length} distinct token sequences. Lines join exact duplicate sequences. No reference or accuracy estimate.`,
  );
  $("group-table").replaceChildren(
    ...localLines.map((line, i) => {
      const first = local.unique.find(
          (j) =>
            line.trim().split(/\s+/).join(" ") ===
            localLines[j].trim().split(/\s+/).join(" "),
        ),
        row = document.createElement("tr");
      for (const text of [i + 1, local.unique.indexOf(first) + 1, first + 1]) {
        const cell = document.createElement("td");
        cell.textContent = text;
        row.append(cell);
      }
      return row;
    }),
  );
}
function clearLocal() {
  local = null;
  stop();
  $("votes").replaceChildren();
  $("group-table").replaceChildren();
  $("local-matrix").replaceChildren();
  $("score-totals").replaceChildren();
  $("local-results").hidden = true;
  $("replay").disabled = true;
}
function calculateLocal() {
  try {
    localLines = Array.from({ length: 5 }, (_, i) => $("candidate-" + i).value);
    local = calculate(localLines);
    $("local-results").replaceChildren(
      ...arms.map((arm) => {
        const div = document.createElement("div");
        div.className = "choice-row";
        const label = document.createElement("strong");
        label.textContent =
          names[arm] + " · candidate " + (local.choices[arm] + 1);
        const p = document.createElement("p");
        p.textContent = localLines[local.choices[arm]];
        div.append(label, p);
        return div;
      }),
    );
    matrix(
      "local-matrix",
      local.matrix,
      "Token edit distances for the local candidates",
    );
    $("score-totals").replaceChildren(
      ...arms.slice(1).map((arm) => {
        const p = document.createElement("p");
        p.textContent =
          names[arm] +
          ": " +
          local.scores[arm].join(", ") +
          " (lower is better; first index breaks ties).";
        return p;
      }),
    );
    $("local-status").textContent =
      `Calculated locally: ${local.unique.length} distinct candidates. Selection is not a correctness guarantee.`;
    $("local-results").hidden = false;
    $("replay").disabled = motionPreference.matches;
    localDraw();
  } catch (e) {
    clearLocal();
    $("local-status").textContent = e.message;
  }
}
function makeInputs() {
  const box = $("candidate-inputs");
  box.replaceChildren(
    ...demo.map((value, i) => {
      const row = document.createElement("div");
      row.className = "candidate-row";
      const n = document.createElement("span");
      n.textContent = i + 1;
      const label = document.createElement("label");
      label.setAttribute("for", "candidate-" + i);
      label.textContent = "Candidate " + (i + 1);
      const input = document.createElement("input");
      input.id = "candidate-" + i;
      input.type = "text";
      input.value = value;
      input.autocomplete = "off";
      input.oninput = () => {
        clearLocal();
        $("local-status").textContent =
          "Inputs changed. Recalculate to update the choices.";
        $("local-results").hidden = true;
        $("replay").disabled = true;
      };
      label.append(input);
      row.append(n, label);
      return row;
    }),
  );
  calculateLocal();
}
async function checked(path, expected) {
  const response = await fetch(path, { cache: "no-store" });
  if (!response.ok)
    throw Error("Evidence download returned " + response.status);
  const bytes = await response.arrayBuffer(),
    hash = [...new Uint8Array(await crypto.subtle.digest("SHA-256", bytes))]
      .map((n) => n.toString(16).padStart(2, "0"))
      .join("");
  if (hash !== expected) throw Error("Evidence integrity check failed.");
  return JSON.parse(new TextDecoder().decode(bytes));
}
const noteKey = () => `beam-balance-v1:test:${current.index}`;
function noteRead() {
  const key = noteKey();
  if (!noteCache.has(key)) {
    try {
      noteCache.set(key, {
        value: localStorage.getItem(key) || "",
        saved: true,
      });
    } catch {
      noteCache.set(key, { value: "", saved: false });
    }
  }
  const note = noteCache.get(key);
  $("note").value = note.value;
  $("note-status").textContent = note.saved
    ? "Notes stay on this device."
    : "Storage unavailable. Download this row to keep your note.";
  $("undo").hidden = !undo || undo.key !== key;
}
function noteSave() {
  if (!rowReady) return;
  const note = { value: $("note").value, saved: false };
  noteCache.set(noteKey(), note);
  try {
    localStorage.setItem(noteKey(), note.value);
    note.saved = true;
    $("note-status").textContent = "Saved on this device.";
  } catch {
    $("note-status").textContent =
      "Could not save locally. Download this row to keep your note.";
  }
}
function setRowReady(value) {
  rowReady = value;
  $("case-workspace").hidden = !value;
  for (const id of [
    "record",
    "memo",
    "note",
    "clear",
    "undo",
    "previous",
    "next",
  ])
    $(id).disabled = !value;
}
function setDataReady(value) {
  dataReady = value;
  $("workspace").hidden = !value;
  for (const id of ["case-number", "open-case", "split"])
    $(id).disabled = !value;
  if (!value) setRowReady(false);
}
async function shardRows(shard, refresh) {
  const key = shard.path + ":" + shard.sha256;
  if (!refresh && shardCache.has(key)) return shardCache.get(key);
  const rows = await checked(shard.path, shard.sha256);
  shardCache.delete(key);
  shardCache.set(key, rows);
  if (shardCache.size > 2) shardCache.delete(shardCache.keys().next().value);
  return rows;
}
function renderCase() {
  matrix(
    "case-matrix",
    current.distance_matrix,
    "Saved candidate-to-candidate token edit distances",
  );
  $("case-heading").textContent =
    `Test row ${fmt(current.index + 1)} · ${current.unique_indices.length} distinct candidates`;
  $("case-detail").textContent =
    `${current.reference_words} reference words. Candidate lengths: ${current.candidate_lengths.join(", ")}. First-occurrence distinct indices: ${current.unique_indices.map((i) => i + 1).join(", ")}.`;
  $("case-controls").replaceChildren(
    ...arms.map((arm) => {
      const div = document.createElement("div");
      div.className = "choice-row";
      const p = document.createElement("p");
      p.textContent = names[arm];
      const v = document.createElement("strong");
      v.textContent = `Candidate ${current.choices[arm] + 1} · ${current.reference_edits[current.choices[arm]]} edits`;
      div.append(p, v);
      return div;
    }),
  );
  $("oracle-detail").textContent =
    `Reference-aware N-best bound: ${Math.min(...current.reference_edits)} edits. Order-free compositional bound: ${current.compositional_missing} missing tokens. Neither is a deployable choice.`;
  noteRead();
  $("previous").disabled = current.index === 0;
  $("next").disabled = current.index === 26686;
  $("row-state").textContent =
    "Saved row verified. No source text is included.";
  setRowReady(true);
  $("previous").disabled = current.index === 0;
  $("next").disabled = current.index === 26686;
  const u = new URL(location.href);
  u.searchParams.set("row", current.index + 1);
  history.replaceState(null, "", u);
}
async function openCase(index, refresh = false) {
  if (!dataReady) return;
  const token = ++serial,
    epoch = overviewEpoch,
    origin = document.activeElement;
  setRowReady(false);
  if (!Number.isInteger(index) || index < 0 || index > 26686) {
    $("row-state").textContent =
      "Choose a whole-number test row from 1 to 26,687.";
    return;
  }
  $("case-number").value = index + 1;
  $("row-state").textContent = "Loading the selected numeric evidence…";
  try {
    const shard = data.shards.find((s) => s.first <= index && s.last >= index);
    if (!shard) throw Error("Selected evidence shard is not listed.");
    const rows = await shardRows(shard, refresh);
    if (token !== serial || epoch !== overviewEpoch || !dataReady) return;
    const found = rows.find((r) => r.index === index);
    if (!found || found.phase !== "test")
      throw Error("Selected saved row is missing.");
    current = found;
    renderCase();
    if (
      origin === document.activeElement &&
      origin.disabled &&
      (origin.id === "previous" || origin.id === "next")
    )
      $(current.index === 0 ? "next" : "previous").focus();
  } catch (e) {
    if (token === serial && epoch === overviewEpoch) {
      $("row-state").textContent = e.message + " Use Open row to retry.";
      setRowReady(false);
    }
  }
}
function rows(target, values) {
  $(target).replaceChildren(
    ...values.map((row) => {
      const tr = document.createElement("tr");
      for (const v of row) {
        const td = document.createElement("td");
        td.textContent = v;
        tr.append(td);
      }
      return tr;
    }),
  );
}
function summary() {
  const split = data[$("split").value],
    s = split.overall;
  rows(
    "overall",
    arms.map((a) => [
      names[a],
      fmt(s.arms[a].edit_count),
      fmt(s.reference_words),
      fmt(s.arms[a].corpus_wer_percent) + "%",
    ]),
  );
  rows(
    "bins",
    Object.entries(split.unique_count_bins).map(([k, v]) => [
      k,
      fmt(v.rows),
      v.rows ? fmt(v.comparisons.multiset_medoid.edit_difference) : "No rows",
      v.rows
        ? fmt(v.comparisons.multiset_medoid.wer_difference_pp) + " pp"
        : "Undefined",
    ]),
  );
  const o = split.oracles;
  $("oracle-summary").replaceChildren(
    ...[
      ["All records", o.compositional_all_records],
      ["Nonempty-composition filter", o.source_code_like_nonempty_filter],
    ].map(([label, v]) => {
      const div = document.createElement("div"),
        strong = document.createElement("strong"),
        p = document.createElement("p");
      strong.textContent = fmt(v.wer_percent) + "%";
      p.textContent = `${label}: ${fmt(v.rows)} rows, ${fmt(v.reference_words)} reference words, ${fmt(v.missing_tokens)} missing tokens.`;
      div.append(strong, p);
      return div;
    }),
  );
}
function payload() {
  if (!dataReady || !rowReady) return null;
  return {
    saved_row: current,
    all_controls: arms.map((a) => ({
      arm: a,
      candidate_index: current.choices[a],
      edit_count: current.reference_edits[current.choices[a]],
    })),
    review_note: $("note").value,
    primary: data.test.overall.comparisons.multiset_medoid,
    limits: data.limits,
    summary_sha256: data.summary_sha256,
    test_input_sha256: data.test_input_sha256,
    source_commit: data.source_commit,
    source:
      "CHSER, Balaji Shankar et al., Interspeech2025; independent numerical audit, no source transcripts included",
  };
}
function download(ext, text, type) {
  if (!dataReady || !rowReady) return;
  const u = URL.createObjectURL(new Blob([text], { type })),
    a = document.createElement("a");
  a.href = u;
  a.download = `beam-balance-test-row-${current.index + 1}.${ext}`;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(u), 30000);
  $("export-status").textContent =
    "Download requested with controls, source hashes and limits.";
}
async function load(retrying = false) {
  const retry = $("retry");
  if (retry.getAttribute("aria-disabled") === "true") return;
  if (retrying) retry.setAttribute("aria-disabled", "true");
  const epoch = ++overviewEpoch,
    requested = hasLoaded
      ? Number($("case-number").value) - 1
      : new URL(location.href).searchParams.has("row")
        ? Number(new URL(location.href).searchParams.get("row")) - 1
        : 0;
  serial++;
  setDataReady(false);
  shardCache.clear();
  if (!retrying) retry.hidden = true;
  $("status").textContent = "Loading saved evidence…";
  try {
    const result = await checked("evidence.json", evidenceHash);
    if (epoch !== overviewEpoch) return;
    if (
      result.test.overall.rows !== 26687 ||
      result.dev.overall.rows !== 21397 ||
      result.shards.length !== 54
    )
      throw Error("Saved study inventory is incomplete.");
    data = result;
    hasLoaded = true;
    $("limits").replaceChildren(
      ...data.limits.map((text) => {
        const li = document.createElement("li");
        li.textContent = text;
        return li;
      }),
    );
    $("provenance").textContent = "Test-summary SHA-256 " + data.summary_sha256;
    summary();
    setDataReady(true);
    $("status").textContent =
      "26,687 test rows · 21,397 development rows · numerical evidence verified.";
    await openCase(requested);
    if (document.activeElement === retry) $("case-number").focus({ preventScroll: true });
    retry.hidden = true;
  } catch (e) {
    if (epoch !== overviewEpoch) return;
    setDataReady(false);
    $("retry").hidden = false;
    $("status").textContent =
      e.message + " Retry before reviewing or downloading saved evidence.";
  } finally {
    if (retrying) retry.removeAttribute("aria-disabled");
  }
}
function bindControls() {
  $("calculate").onclick = calculateLocal;
  $("reset-demo").onclick = makeInputs;
  $("replay").onclick = () => {
    stop();
    if (!local || motionPreference.matches) return;
    for (const e of document.querySelectorAll("#votes [data-motion]"))
      e.animate([{ opacity: 0.15 }, { opacity: 1 }], {
        duration: 700,
        iterations: 1,
      });
    $("replay").textContent = "Showing vote grouping…";
    timer = setTimeout(stop, 750);
  };
  motionObserver?.disconnect();
  motionObserver = new IntersectionObserver((entries) => {
    if (!entries[0].isIntersecting) stop();
  });
  motionObserver.observe($("local"));
  figureObserver?.disconnect();
  figureObserver = new ResizeObserver(() => {
    if (local) localDraw();
  });
  figureObserver.observe($("votes"));
  $("open-case").onclick = () =>
    openCase(Number($("case-number").value) - 1, true);
  $("case-number").oninput = () => {
    serial++;
    setRowReady(false);
    $("row-state").textContent =
      "Row changed. Choose Open row to load its evidence.";
  };
  $("previous").onclick = () => openCase(Number($("case-number").value) - 2);
  $("next").onclick = () => openCase(Number($("case-number").value));
  $("split").onchange = () => {
    if (dataReady) summary();
  };
  $("note").oninput = noteSave;
  $("note").onfocus = stop;
  $("clear").onclick = () => {
    if (!rowReady) return;
    stop();
    undo = { key: noteKey(), value: $("note").value };
    $("note").value = "";
    noteSave();
    $("undo").hidden = false;
  };
  $("undo").onclick = () => {
    if (!rowReady || !undo || undo.key !== noteKey()) return;
    $("note").value = undo.value;
    noteSave();
    undo = null;
    $("undo").hidden = true;
  };
  $("record").onclick = () => {
    if (!rowReady || !dataReady) return;
    download(
      "json",
      JSON.stringify(payload(), null, 2) + "\n",
      "application/json",
    );
  };
  $("memo").onclick = () => {
    const p = payload();
    if (!p) return;
    download(
      "md",
      [
        "# Beam Balance review",
        "",
        `Test row: ${p.saved_row.index + 1}; reference words: ${p.saved_row.reference_words}`,
        p.review_note || "(No note.)",
        "",
        "## Controls",
        ...p.all_controls.map(
          (r) =>
            `- ${names[r.arm]}: candidate ${r.candidate_index + 1}, ${r.edit_count} word edits`,
        ),
        "",
        "## Boundaries",
        ...p.limits.map((t) => "- " + t),
        "",
        `Test summary SHA-256: ${p.summary_sha256}`,
        "",
      ].join("\n"),
      "text/markdown",
    );
  };
  $("retry").onclick = () => load(true);
}
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
motionPreference.addEventListener("change", () => {
  stop();
  if ($("replay")) $("replay").disabled = !local || motionPreference.matches;
});
window.addEventListener("beam-balance-edit-start", () => {
  serial++;
  overviewEpoch++;
  dataReady = false;
  rowReady = false;
  local = null;
  stop();
});
window.addEventListener("beam-balance-rebind", () => {
  if ($("ui-content").isContentEditable) return;
  bindControls();
  makeInputs();
  load();
});
bindControls();
makeInputs();
load();
