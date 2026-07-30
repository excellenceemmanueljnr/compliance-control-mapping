const $ = (selector) => document.querySelector(selector);
const filterIds = ["q","source_control","target_framework","relationship","confidence","status"];
let currentRows = [], selected = null, debounce;

async function getJSON(url, options) {
  const response = await fetch(url, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || `Request failed: ${response.status}`);
  return data;
}
function params() {
  const value = new URLSearchParams();
  filterIds.forEach(id => { if ($(`#${id}`).value) value.set(id, $(`#${id}`).value); });
  return value;
}
async function loadSummary() {
  const data = await getJSON("/api/summary");
  $("#metrics").innerHTML = [
    ["ISO source controls",data.iso_controls],["Cross-framework mappings",data.mappings],
    ["Target controls",data.controls-data.iso_controls],["Reviewed / approved",(data.status.reviewed||0)+(data.status.approved||0)]
  ].map(([label,value]) => `<article class="metric"><span>${label}</span><strong>${value}</strong></article>`).join("");
}
async function loadControls() {
  const controls = await getJSON("/api/controls?framework=ISO27001");
  $("#source_control").insertAdjacentHTML("beforeend", controls.map(c => `<option value="${c.control_code}">${c.control_code} — ${c.title}</option>`).join(""));
}
async function loadMappings() {
  const data = await getJSON(`/api/mappings?${params()}`);
  currentRows = data.items;
  $("#result-count").textContent = `${data.count} mapping${data.count === 1 ? "" : "s"}`;
  $("#empty").hidden = data.count !== 0;
  $("#mapping-rows").innerHTML = currentRows.map((row,index) => `<tr tabindex="0" data-index="${index}">
    <td><span class="code">${row.source_control}</span><span class="title">${row.source_title}</span></td>
    <td><span class="code">${row.target_framework}<br>${row.target_control}</span><span class="title">${row.target_title}</span></td>
    <td><span class="pill">${row.relationship}</span></td><td>${row.confidence}</td>
    <td><span class="pill ${row.status}">${row.status}</span></td></tr>`).join("");
  document.querySelectorAll("#mapping-rows tr").forEach(row => {
    const open = () => showDetail(currentRows[Number(row.dataset.index)]);
    row.addEventListener("click", open);
    row.addEventListener("keydown", event => { if (event.key === "Enter") open(); });
  });
}
function showDetail(row) {
  selected = row;
  $("#detail-framework").textContent = `${row.target_framework} ${row.target_version}`;
  $("#detail-title").textContent = row.target_title;
  $("#detail-path").textContent = `${row.source_control} — ${row.source_title}  →  ${row.target_control} — ${row.target_title}`;
  $("#detail-rationale").textContent = row.rationale;
  ["relationship","confidence","status"].forEach(key => $(`#detail-${key}`).textContent = row[key]);
  $("#detail-date").textContent = row.reviewed_on || "Not reviewed";
  $("#review-status").value = row.status; $("#review-note").value = ""; $("#form-error").textContent = "";
  $("#detail-dialog").showModal();
}
async function saveReview() {
  $("#form-error").textContent = "";
  try {
    await getJSON(`/api/mappings/${selected.mapping_id}`, {
      method:"PATCH", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({status:$("#review-status").value,reviewer:$("#reviewer").value,note:$("#review-note").value})
    });
    $("#detail-dialog").close(); await Promise.all([loadMappings(),loadSummary()]);
  } catch(error) { $("#form-error").textContent = error.message; }
}
async function showLog() {
  const rows = await getJSON("/api/reviews");
  $("#log-items").innerHTML = rows.length ? rows.map(row => `<article><strong>${row.source_control} → ${row.target_framework} ${row.target_control}</strong>
    <p>${row.previous_status} → <b>${row.new_status}</b> · ${row.reviewer} · ${row.reviewed_on}</p>
    <p class="muted">${row.note || "No review note"}</p></article>`).join("") : '<p class="muted">No review decisions recorded.</p>';
  $("#log-dialog").showModal();
}
filterIds.forEach(id => $(`#${id}`).addEventListener(id === "q" ? "input" : "change", () => {
  clearTimeout(debounce); debounce = setTimeout(loadMappings, id === "q" ? 180 : 0);
}));
$("#reset").addEventListener("click", () => { filterIds.forEach(id => $(`#${id}`).value=""); loadMappings(); });
$("#export").addEventListener("click", () => { location.href = `/api/export.csv?${params()}`; });
$("#save-review").addEventListener("click", saveReview);
$("#review-log").addEventListener("click", showLog);
$("#close-log").addEventListener("click", () => $("#log-dialog").close());
Promise.all([loadSummary(),loadControls(),loadMappings()]).catch(error => {
  $("#result-count").textContent = `Unable to load: ${error.message}`;
});
