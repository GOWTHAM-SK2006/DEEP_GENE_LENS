const API_BASE = "";
let riskGauge;

function qs(id) {
  return document.getElementById(id);
}

function setMsg(text, kind = "info") {
  const el = qs("msg");
  if (!el) return;
  el.classList.remove("hidden", "border-rose-200", "bg-rose-50", "text-rose-600", "border-emerald-200", "bg-emerald-50", "text-emerald-600", "border-teal-200", "bg-teal-50", "text-teal-600");
  el.textContent = text;
  
  if (kind === "error") {
    el.classList.add("border-rose-200", "bg-rose-50", "text-rose-600");
  } else if (kind === "success") {
    el.classList.add("border-emerald-200", "bg-emerald-50", "text-emerald-600");
  } else {
    el.classList.add("border-teal-200", "bg-teal-50", "text-teal-600");
  }
  
  el.classList.remove("hidden");
  setTimeout(() => el.classList.add("hidden"), 4000);
}

function getToken() { return localStorage.getItem("token"); }
function setToken(token) { localStorage.setItem("token", token); }
function clearToken() { localStorage.removeItem("token"); }

async function api(path, opts = {}) {
  const headers = opts.headers ? { ...opts.headers } : {};
  const token = getToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;
  if (!(opts.body instanceof FormData)) headers["Content-Type"] = "application/json";

  const res = await fetch(`${API_BASE}${path}`, { ...opts, headers });
  const isJson = (res.headers.get("content-type") || "").includes("application/json");
  const data = isJson ? await res.json() : await res.text();
  if (!res.ok) {
    const detail = data && data.detail ? data.detail : data;
    throw new Error(detail || `Request failed (${res.status})`);
  }
  return data;
}

function requireAuthOrRedirect() {
  // Disabled as per user request to bypass login
}

async function handleSignup() {
  const form = qs("signupForm");
  if (!form) return;
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await api("/api/auth/signup", {
        method: "POST",
        body: JSON.stringify({
          email: qs("email").value,
          password: qs("password").value,
        }),
      });
      setMsg("Clinical account created.", "success");
      setTimeout(() => (window.location.href = "./login.html"), 1000);
    } catch (err) {
      setMsg(err.message, "error");
    }
  });
}

async function handleLogin() {
  const form = qs("loginForm");
  if (!form) return;
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const tok = await api("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({
          email: qs("email").value,
          password: qs("password").value,
        }),
      });
      setToken(tok.access_token);
      window.location.href = "./dashboard.html";
    } catch (err) {
      setMsg(err.message, "error");
    }
  });
}

function renderList(items) {
  const list = qs("list");
  if (!list) return;
  list.innerHTML = "";

  if (!items.length) {
    list.innerHTML = '<div class="text-center py-10 opacity-40 px-4 text-[11px] font-medium uppercase tracking-wider">No diagnostic records found</div>';
    return;
  }

  for (const it of items) {
    const card = document.createElement("button");
    card.className = "w-full rounded-xl border border-slate-200 bg-white p-4 text-left transition-all hover:bg-slate-50 hover:border-teal-500/30 group relative mb-3";
    const isActive = window.__selected_dna_id === it.id;
    if (isActive) card.classList.add("border-teal-500", "bg-teal-50/30");

    card.innerHTML = `
      <div class="flex items-center justify-between mb-1.5">
        <span class="font-bold text-xs truncate pr-2 text-slate-700">${it.name || "UNIDENTIFIED"}</span>
        <span class="text-[9px] text-teal-600 font-bold bg-teal-50 px-1.5 py-0.5 rounded uppercase">Verified</span>
      </div>
      <div class="flex items-center justify-between text-[10px] text-slate-400 font-medium">
        <span>${it.length} bp</span>
        <span>${new Date(it.created_at).toLocaleDateString()}</span>
      </div>
    `;
    card.addEventListener("click", () => selectDna(it));
    list.appendChild(card);
  }
}

async function selectDna(it) {
  window.__selected_dna_id = it.id;
  qs("noSelection").classList.add("hidden");
  qs("dashboardView").classList.remove("hidden");
  qs("selectedName").textContent = it.name || "Genomic Specimen";
  qs("selectedId").textContent = `ACCESSION: ${it.id}`;
  qs("predictBtn").disabled = false;
  
  // Reset Risk Meter
  updateRiskMeter(0);

  await loadAnalysis(it.id);
  await loadPredictions(it.id);
  await loadList(); 
}

function updateRiskMeter(confidence) {
  const label = qs("riskLevelLabel");
  const valText = qs("riskMeterVal");
  const confText = qs("confText");

  const percent = (confidence * 100).toFixed(1);
  valText.textContent = `${percent}%`;

  if (!riskGauge) initRiskGauge();

  let color = "#22c55e"; // Green
  if (confidence < 0.3) {
    label.textContent = "STABLE";
    label.className = "text-2xl font-black mb-1 text-emerald-500";
    confText.textContent = "No significant risk markers detected.";
    color = "#22c55e";
  } else if (confidence < 0.7) {
    label.textContent = "MODERATE";
    label.className = "text-2xl font-black mb-1 text-amber-500";
    confText.textContent = "Secondary genomic signals identified.";
    color = "#f59e0b"; // Yellow-500
  } else {
    label.textContent = "CRITICAL";
    label.className = "text-2xl font-black mb-1 text-rose-500";
    confText.textContent = "High-priority risk signatures present.";
    color = "#ef4444"; // Red-500
  }

  riskGauge.data.datasets[0].backgroundColor = [color, "#f1f5f9"];
  riskGauge.data.datasets[0].data = [confidence * 100, 100 - (confidence * 100)];
  riskGauge.update();
}

function initRiskGauge() {
  const ctx = qs("riskGauge")?.getContext("2d");
  if (!ctx) return;
  
  riskGauge = new Chart(ctx, {
    type: "doughnut",
    data: {
      datasets: [{
        data: [0, 100],
        backgroundColor: ["#22c55e", "#f1f5f9"],
        borderWidth: 0,
        circumference: 180,
        rotation: 270,
        cutout: "85%",
        borderRadius: 10
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: { enabled: false }
      },
      animation: {
        duration: 1500,
        easing: "easeOutQuart"
      }
    }
  });
}

async function loadAnalysis(id) {
  try {
    const data = await api(`/api/dna/${id}/analysis`, { method: "GET" });
    const full = await api(`/api/dna/${id}`, { method: "GET" });

    qs("gcVal").textContent = `${data.gc_percent.toFixed(1)}%`;
    qs("gcBar").style.width = `${data.gc_percent}%`;
    qs("seqLen").textContent = `${data.length.toLocaleString()} bp`;
    qs("seqContent").textContent = full.sequence;
    qs("sourceFile").textContent = full.source_filename || "Laboratory Input";

    const baseEl = qs("baseCounts");
    baseEl.innerHTML = "";
    Object.entries(data.counts).forEach(([base, count]) => {
      const b = document.createElement("div");
      b.className = "flex flex-col items-center bg-white border border-slate-100 px-2.5 py-1 rounded-lg";
      b.innerHTML = `<span class="text-[8px] font-bold text-slate-400">${base}</span><span class="font-bold text-xs text-slate-700">${count}</span>`;
      baseEl.appendChild(b);
    });
  } catch (err) {
    setMsg(err.message, "error");
  }
}

async function loadPredictions(dnaId) {
  const resultEl = qs("predictionResult");
  try {
    const rows = await api(`/api/dna/${dnaId}/predictions`, { method: "GET" });
    if (!rows.length) {
      resultEl.innerHTML = '<p class="text-slate-400 text-sm italic">Diagnostic sequence loaded. Ready for clinical prediction cycle.</p>';
      updateRiskMeter(0);
      return;
    }
    
    const p = rows[0];
    resultEl.innerHTML = `
      <div class="text-xl font-bold text-slate-800 mb-3">${p.predicted_disease}</div>
      <div class="px-3 py-1.5 bg-slate-50 border border-slate-200 rounded-lg text-[11px] text-slate-500 leading-relaxed">
        Primary diagnostic signature identified using ${p.model_version}. Historical data suggests clinical correlation with detected motifs.
      </div>
    `;
    updateRiskMeter(p.confidence);
  } catch (err) {
    resultEl.textContent = `Analysis Error: ${err.message}`;
  }
}

async function handleDashboard() {
  const dnaForm = qs("dnaForm");
  if (!dnaForm) return;
  requireAuthOrRedirect();

  const logoutBtn = qs("logoutBtn");
  const refreshBtn = qs("refreshBtn");
  const predictBtn = qs("predictBtn");
  const fileInput = qs("file");

  fileInput?.addEventListener("change", (e) => {
    qs("fileNameDisp").textContent = e.target.files[0]?.name || "Attach FASTA File";
  });

  logoutBtn?.addEventListener("click", () => {
    clearToken();
    window.location.href = "./login.html";
  });

  refreshBtn?.addEventListener("click", async () => {
    try {
      await loadList();
      setMsg("Interface synchronized", "info");
    } catch (err) {
      setMsg(err.message, "error");
    }
  });

  predictBtn?.addEventListener("click", async () => {
    const selectedDnaId = window.__selected_dna_id;
    if (!selectedDnaId) return;
    try {
      predictBtn.disabled = true;
      predictBtn.textContent = "Analyzing...";
      await api(`/api/dna/${selectedDnaId}/predict`, { method: "POST", body: "{}" });
      await loadPredictions(selectedDnaId);
      setMsg("Diagnosis finalized", "success");
    } catch (err) {
      setMsg(err.message, "error");
    } finally {
      predictBtn.disabled = false;
      predictBtn.textContent = "Perform Prediction";
    }
  });

  dnaForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const fd = new FormData();
      const name = qs("name").value?.trim();
      const text = qs("sequence_text").value?.trim();
      const file = fileInput.files?.[0];
      if (name) fd.append("name", name);
      if (text) fd.append("sequence_text", text);
      if (file) fd.append("file", file);

      const res = await api("/api/dna", { method: "POST", body: fd });
      setMsg(`Specimen "${res.name || 'LAB-GEN'}" successfully ingested.`, "success");
      
      dnaForm.reset();
      qs("fileNameDisp").textContent = "Attach FASTA File";
      await loadList();
      selectDna(res);
    } catch (err) {
      setMsg(err.message, "error");
    }
  });

  await loadList();
}

if (qs("signupForm")) handleSignup();
if (qs("loginForm")) handleLogin();
if (qs("list")) handleDashboard();
