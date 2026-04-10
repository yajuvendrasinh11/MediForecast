const API_URL = window.location.origin;

// Global State
let token = localStorage.getItem('token') || null;
let username = localStorage.getItem('username') || null;
let isLoginMode = true;
let allSymptoms = [];
let activeLetterFilter = 'All'; // Track current A-Z filter
let selectedSymptoms = new Set();
let reportGroupCount = 0;

// DOM Elements
const authOverlay = document.getElementById('auth-overlay');
const dashboard = document.getElementById('dashboard');
const authForm = document.getElementById('auth-form');
const authBtn = document.getElementById('auth-btn');
const authError = document.getElementById('auth-error');
const userDisplay = document.getElementById('user-display');
const logoutBtn = document.getElementById('logout-btn');

const availableSymptomsEl = document.getElementById('available-symptoms');
const selectedTagsEl = document.getElementById('selected-tags');
const symptomSearch = document.getElementById('symptom-search');
const azFilterEl = document.getElementById('az-filter');
const predictBtn = document.getElementById('predict-btn');
const predictError = document.getElementById('predict-error');

const allReportsSection = document.getElementById('all-reports-section');
const reportsContainer = document.getElementById('reports-container');
const clearReportsBtn = document.getElementById('clear-reports-btn');
const clearSelectionBtn = document.getElementById('clear-selection-btn');

// Initialization
function init() {
    if (token) {
        showDashboard();
    } else {
        showAuth();
    }
}

// Authentication Logic
document.querySelector('.auth-switch').addEventListener('click', (e) => {
    if (e.target && e.target.id === 'toggle-auth') {
        e.preventDefault();
        isLoginMode = !isLoginMode;
        if (isLoginMode) {
            authBtn.innerText = "Sign In";
            document.getElementById('auth-switch-text').innerHTML = `New patient? <a href="#" id="toggle-auth">Register here</a>`;
        } else {
            authBtn.innerText = "Sign Up";
            document.getElementById('auth-switch-text').innerHTML = `Already have an account? <a href="#" id="toggle-auth">Sign In</a>`;
        }
        authError.innerText = "";
        authError.style.color = "";
    }
});

// Password visibility toggle (Switch)
document.getElementById('toggle-password').addEventListener('change', function () {
    const pwdInput = document.getElementById('password');
    pwdInput.type = this.checked ? 'text' : 'password';
});

authForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const uname = document.getElementById('username').value;
    const pass = document.getElementById('password').value;

    authError.innerText = "";
    authError.style.color = "";
    authBtn.innerText = "Processing...";
    authBtn.disabled = true;

    try {
        if (isLoginMode) {
            const params = new URLSearchParams();
            params.append('username', uname);
            params.append('password', pass);

            const res = await fetch(`${API_URL}/login`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                body: params
            });
            const data = await res.json();
            if (res.ok) {
                token = data.access_token;
                username = uname;
                localStorage.setItem('token', token);
                localStorage.setItem('username', username);
                localStorage.setItem('is_admin', data.is_admin ? 'true' : 'false');
                // Redirect admin to admin panel
                if (data.is_admin) {
                    window.location.href = '/admin';
                } else {
                    showDashboard();
                }
            } else {
                authError.innerText = data.detail || "Login failed";
            }
        } else {
            const res = await fetch(`${API_URL}/register`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username: uname, password: pass })
            });
            const data = await res.json();
            if (res.ok) {
                isLoginMode = true;
                authBtn.innerText = "Sign In";
                document.getElementById('auth-switch-text').innerHTML = `New patient? <a href="#" id="toggle-auth">Register here</a>`;
                authError.innerText = "Registration successful! Please sign in.";
                authError.style.color = "var(--success)";
            } else {
                authError.innerText = data.detail || "Registration failed";
            }
        }
    } catch (err) {
        authError.innerText = "Network Error. Is the backend running?";
        console.error(err);
    } finally {
        authBtn.innerText = isLoginMode ? "Sign In" : "Sign Up";
        authBtn.disabled = false;
    }
});

logoutBtn.addEventListener('click', () => {
    token = null;
    username = null;
    localStorage.removeItem('token');
    localStorage.removeItem('username');
    showAuth();
});

// UI Transitions
function showAuth() {
    authOverlay.classList.remove('hidden');
    dashboard.classList.add('hidden');
    document.getElementById('username').value = "";
    document.getElementById('password').value = "";
}

async function showDashboard() {
    authOverlay.classList.add('hidden');
    dashboard.classList.remove('hidden');
    userDisplay.innerText = `👋 Hello, ${username}`;

    if (allSymptoms.length === 0) {
        try {
            const res = await fetch(`${API_URL}/symptoms`);
            const data = await res.json();
            if (data.symptoms) {
                // Alphabetically sort all symptoms
                allSymptoms = data.symptoms.sort((a, b) => {
                    const nameA = formatSymptomName(a).toLowerCase();
                    const nameB = formatSymptomName(b).toLowerCase();
                    if (nameA < nameB) return -1;
                    if (nameA > nameB) return 1;
                    return 0;
                });
                renderAZFilter();
                renderAvailableSymptoms(allSymptoms);
            }
        } catch (err) {
            console.error("Failed to load symptoms", err);
        }
    }
}

// Symptom Selection Logic
function formatSymptomName(name) {
    return name.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
}

function renderAZFilter() {
    if (!azFilterEl) return;
    azFilterEl.innerHTML = "";

    // Determine which letters actually have symptoms
    const letters = new Set();
    allSymptoms.forEach(sym => {
        const firstLetter = formatSymptomName(sym).charAt(0).toUpperCase();
        if (firstLetter >= 'A' && firstLetter <= 'Z') {
            letters.add(firstLetter);
        }
    });

    const sortedLetters = Array.from(letters).sort();
    sortedLetters.unshift('All'); // Add "All" option at the beginning

    sortedLetters.forEach(letter => {
        const div = document.createElement('div');
        div.className = `az-letter ${activeLetterFilter === letter ? 'active' : ''}`;
        div.innerText = letter;
        div.onclick = () => {
            activeLetterFilter = letter;
            renderAZFilter(); // Re-render to update active state
            applyFilters();
        };
        azFilterEl.appendChild(div);
    });
}

function applyFilters() {
    const term = symptomSearch.value.toLowerCase();

    const filtered = allSymptoms.filter(sym => {
        const formattedName = formatSymptomName(sym);
        // Filter by search term
        const matchesSearch = formattedName.toLowerCase().includes(term) || sym.toLowerCase().includes(term);
        // Filter by active A-Z letter
        const matchesLetter = activeLetterFilter === 'All' || formattedName.charAt(0).toUpperCase() === activeLetterFilter;

        return matchesSearch && matchesLetter;
    });

    renderAvailableSymptoms(filtered);
}

function renderAvailableSymptoms(symptomList) {
    availableSymptomsEl.innerHTML = "";
    symptomList.forEach(sym => {
        const div = document.createElement('div');
        div.className = `tag ${selectedSymptoms.has(sym) ? 'selected' : ''}`;
        div.innerText = formatSymptomName(sym);
        div.onclick = () => toggleSymptom(sym);
        availableSymptomsEl.appendChild(div);
    });
}

function renderSelectedSymptoms() {
    selectedTagsEl.innerHTML = "";
    selectedSymptoms.forEach(sym => {
        const div = document.createElement('div');
        div.className = 'tag selected';
        div.innerText = formatSymptomName(sym) + " ×";
        div.onclick = () => toggleSymptom(sym);
        selectedTagsEl.appendChild(div);
    });

    predictBtn.disabled = selectedSymptoms.size === 0;
    if (clearSelectionBtn) clearSelectionBtn.style.display = selectedSymptoms.size > 0 ? 'inline-block' : 'none';
}

function toggleSymptom(sym) {
    if (selectedSymptoms.has(sym)) {
        selectedSymptoms.delete(sym);
        // Remove limit warning if user deselects
        const warning = document.getElementById('symptom-limit-warning');
        if (warning) warning.style.display = 'none';
    } else {
        // Enforce max 3 symptom selections
        if (selectedSymptoms.size >= 3) {
            let warning = document.getElementById('symptom-limit-warning');
            if (!warning) {
                warning = document.createElement('div');
                warning.id = 'symptom-limit-warning';
                warning.style.cssText = 'color:#ef4444; font-size:0.9rem; font-weight:600; padding:0.5rem 0; margin-top:0.3rem;';
                warning.innerText = '⚠️ Maximum 3 symptoms allowed. Deselect one to add another.';
                predictError.parentNode.insertBefore(warning, predictError);
            }
            warning.style.display = 'block';
            return;
        }
        selectedSymptoms.add(sym);
    }

    // Clear outdated reports when symptoms are modified
    reportsContainer.innerHTML = "";
    allReportsSection.classList.add('hidden');

    applyFilters();
    renderSelectedSymptoms();
}

symptomSearch.addEventListener('input', () => {
    applyFilters();
});

// Clear selection button
if (clearSelectionBtn) {
    clearSelectionBtn.addEventListener('click', () => {
        selectedSymptoms.clear();
        applyFilters();
        renderSelectedSymptoms();
    });
}

// Clear all reports
clearReportsBtn.addEventListener('click', () => {
    reportsContainer.innerHTML = "";
    reportGroupCount = 0;
    allReportsSection.classList.add('hidden');
});

// Prediction Logic — each selected symptom gets its own separate report card
predictBtn.addEventListener('click', async () => {
    predictError.innerText = "";

    const symptomsForReport = Array.from(selectedSymptoms);
    if (symptomsForReport.length === 0) return;

    predictBtn.innerText = "Analyzing...";
    predictBtn.disabled = true;

    allReportsSection.classList.remove('hidden');

    // Create a fresh horizontal row for this batch of reports
    const existingRow = document.getElementById('horizontal-reports-row');
    if (existingRow) existingRow.remove();

    const row = document.createElement('div');
    row.id = 'horizontal-reports-row';
    row.className = 'horizontal-reports-row';

    // Section title
    const batchTitle = document.createElement('div');
    batchTitle.className = 'batch-title';
    const now = new Date().toLocaleTimeString();
    batchTitle.innerHTML = `<span>🔬 Analysis at ${now}</span>`;

    reportsContainer.innerHTML = '';
    reportsContainer.appendChild(batchTitle);
    reportsContainer.appendChild(row);

    // Track displayed diseases to ensure variety ("not show same")
    const displayedDiseases = new Set();

    // Fire one API call per symptom (in parallel)
    const promises = symptomsForReport.map(async (sym, idx) => {
        // Create a placeholder for THIS symptom
        const placeholder = document.createElement('div');
        placeholder.className = 'report-h-card loading-card';
        placeholder.id = `card-placeholder-${sym}`;
        placeholder.innerHTML = `
            <div class="report-h-header" style="background:linear-gradient(135deg,#f8fafc,#f1f5f9);">
                <div class="report-h-meta">
                    <span class="report-h-number">🔄 Loading…</span>
                </div>
                <div class="loading-symptom-label">Symptom: <strong>${formatSymptomName(sym)}</strong></div>
            </div>
            <div class="report-h-body">
                <div class="loading-spinner-wrap">
                    <div class="loading-spinner"></div>
                    <p>Analyzing ${formatSymptomName(sym)}…</p>
                </div>
            </div>`;
        row.appendChild(placeholder);

        try {
            const res = await fetch(`${API_URL}/predict`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify({ symptoms: [sym] })
            });

            if (res.status === 401) { logoutBtn.click(); return; }

            const data = await res.json();
            const cardPlaceholder = document.getElementById(`card-placeholder-${sym}`);
            if (!cardPlaceholder) return;

            if (res.ok && data.predictions && data.predictions.length > 0) {
                // Find a prediction that we haven't shown yet in this batch
                let prediction = data.predictions[0];
                for (let p of data.predictions) {
                    if (!displayedDiseases.has(p.disease)) {
                        prediction = p;
                        break;
                    }
                }
                displayedDiseases.add(prediction.disease);

                const palette = CARD_PALETTE[idx % CARD_PALETTE.length];
                const titleLabel = `${formatSymptomName(sym)} Report`;
                const realCard = buildReportCard(prediction, sym, titleLabel, palette);
                cardPlaceholder.replaceWith(realCard);
            } else {
                cardPlaceholder.innerHTML = `<div class="report-h-header"><span class="report-disease-badge" style="background:#ef4444;color:white;">Error for ${formatSymptomName(sym)}</span></div>`;
            }
        } catch (err) {
            console.error(`Error predicting for ${sym}:`, err);
        }
    });

    await Promise.all(promises);

    predictBtn.innerText = "🔬 Generate Health Report";
    predictBtn.disabled = selectedSymptoms.size === 0;

    row.scrollIntoView({ behavior: 'smooth', block: 'start' });
});


// Cycling colors for sequentially added report cards
const CARD_PALETTE = [
    { border: 'var(--primary)', headerBg: 'linear-gradient(135deg,#f0f9ff,#e0f2fe)', badge: 'var(--primary)' },
    { border: '#7c3aed', headerBg: 'linear-gradient(135deg,#f5f3ff,#ede9fe)', badge: '#7c3aed' },
    { border: '#059669', headerBg: 'linear-gradient(135deg,#ecfdf5,#d1fae5)', badge: '#059669' },
    { border: '#dc2626', headerBg: 'linear-gradient(135deg,#fef2f2,#fee2e2)', badge: '#dc2626' },
    { border: '#d97706', headerBg: 'linear-gradient(135deg,#fffbeb,#fef3c7)', badge: '#d97706' },
];

// Build a single disease result card for one symptom search
function buildReportCard(data, symptom, cardNumber, palette) {
    const now = new Date().toLocaleTimeString();
    const dateStr = new Date().toLocaleDateString('en-IN', { day: 'numeric', month: 'long', year: 'numeric' });
    const uniqueId = `chart-${Date.now()}-${Math.random().toString(36).substr(2, 5)}`;

    // Check if medicines are available or "not invented"
    const isNotInvented = data.medicines && data.medicines.length === 1 && data.medicines[0] === '__NOT_INVENTED__';

    const makeMedicineSection = () => {
        if (isNotInvented) {
            return `<div class="not-invented-alert">
                <div class="not-invented-icon">⚠️🔬</div>
                <div class="not-invented-text">
                    <strong>No specific medicine has been invented by scientists yet</strong> for this condition.
                    <br><span>Please consult a qualified healthcare provider for personalized clinical guidance and emerging treatment options.</span>
                </div>
            </div>`;
        }
        if (!data.medicines || data.medicines.length === 0) return '<li>None available</li>';
        return `<ul class="list-styled">${data.medicines.map(i => `<li>${i}</li>`).join('')}</ul>`;
    };

    const makeList = (items) => {
        if (!items || items.length === 0) return '<li>None available</li>';
        return items.map(i => `<li>${i}</li>`).join('');
    };

    // Build symptom description chips for the header
    const symptomDescs = data.symptom_descriptions || {};
    let symptomChipsHtml = '';
    Object.entries(symptomDescs).forEach(([sym, desc]) => {
        symptomChipsHtml += `<div class="symptom-desc-chip">
            <strong>${formatSymptomName(sym)}</strong>
            <span>${desc}</span>
        </div>`;
    });

    const card = document.createElement('div');
    card.className = 'report-h-card';
    card.style.borderTopColor = palette.border;

    card.innerHTML = `
        <div class="report-h-header" style="background: ${palette.headerBg};">
            <div class="report-h-meta">
                <div>
                    <span class="report-h-number">${cardNumber}</span>
                    <span class="report-time">${now}</span>
                </div>
                <button class="download-btn-mini" onclick='downloadReport(${JSON.stringify(data)}, ${JSON.stringify(cardNumber)}, ${JSON.stringify(dateStr)}, ${JSON.stringify(palette.badge)})' title="Download PDF">
                    ⬇️ Download
                </button>
            </div>
            <div class="report-symptom-searched">
                🔍 Searched: <strong>${formatSymptomName(symptom)}</strong>
            </div>
            <span class="report-disease-badge" style="background: ${palette.badge}; color: white;">
                ${data.disease}
            </span>
            <div class="confidence-badge" style="background: rgba(0,0,0,0.06); margin-top: 0.5rem; padding: 0.3rem 0.8rem; border-radius: 8px; font-size: 0.85rem; font-weight: 600; display: inline-block;">
                🎯 Confidence: ${data.confidence || 0}%
            </div>
        </div>

        <div class="report-h-body">
            <!-- Real-Life Symptom Descriptions -->
            ${symptomChipsHtml ? `
            <div class="panel symptom-desc-panel">
                <h3><i class="icon">🩻</i> Real-Life Symptom Analysis</h3>
                <div class="symptom-chips-container">
                    ${symptomChipsHtml}
                </div>
            </div>` : ''}

            <!-- Confidence & Severity Charts -->
            <div class="panel chart-panel">
                <h3><i class="icon">📊</i> AI Analysis Graphs</h3>
                <div class="charts-grid">
                    <div class="chart-box">
                        <canvas id="confidence-${uniqueId}" width="300" height="180"></canvas>
                    </div>
                    <div class="chart-box">
                        <canvas id="severity-${uniqueId}" width="300" height="180"></canvas>
                    </div>
                </div>
            </div>

            <!-- Doctor Recommendation -->
            <div class="panel doctor-card">
                <h3><i class="icon">🩺</i> Recommended Specialist</h3>
                <div class="doctor-info">
                    <div class="doctor-avatar">👨‍⚕️</div>
                    <div class="doctor-details">
                        <strong>${data.doctor || 'General Physician'}</strong>
                        <span>Consult this specialist for ${data.disease}</span>
                    </div>
                </div>
            </div>

            <div class="panel desc-card">
                <h3><i class="icon">📋</i> Clinical Overview</h3>
                <p>${data.description || 'No description available.'}</p>
            </div>

            <div class="panel result-card pharma-card">
                <h3><i class="icon">💊</i> Pharmacotherapy</h3>
                ${makeMedicineSection()}
            </div>

            <div class="panel result-card">
                <h3><i class="icon">🛡️</i> Preventative Measures</h3>
                <ul class="list-styled">${makeList(data.precautions)}</ul>
            </div>

            <div class="panel result-card">
                <h3><i class="icon">🥗</i> Dietary Guidelines</h3>
                <ul class="list-styled">${makeList(data.diets)}</ul>
            </div>

            <div class="panel result-card">
                <h3><i class="icon">🏃</i> Physical Therapy</h3>
                <ul class="list-styled">${makeList(data.workouts)}</ul>
            </div>
        </div>
    `;

    // Render charts after DOM insertion using requestAnimationFrame
    requestAnimationFrame(() => {
        setTimeout(() => {
            renderConfidenceChart(`confidence-${uniqueId}`, data, palette);
            renderSeverityChart(`severity-${uniqueId}`, data);
        }, 100);
    });

    return card;
}

// --- Chart Rendering Functions ---

function renderConfidenceChart(canvasId, data, palette) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    const confidence = data.confidence || 0;
    const remaining = 100 - confidence;

    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Confidence', 'Uncertainty'],
            datasets: [{
                data: [confidence, remaining],
                backgroundColor: [palette.badge || '#3b82f6', '#e2e8f0'],
                borderWidth: 0,
                borderRadius: 4,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '65%',
            plugins: {
                legend: { display: false },
                title: {
                    display: true,
                    text: `Disease Confidence: ${confidence}%`,
                    font: { size: 12, weight: 'bold' },
                    color: '#0f172a'
                }
            }
        }
    });
}

function renderSeverityChart(canvasId, data) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    const severityData = data.symptom_severity || {};
    const labels = Object.keys(severityData).map(s => formatSymptomName(s));
    const values = Object.values(severityData);

    if (labels.length === 0) return;

    // Use radar for 3+ symptoms, bar for fewer
    const chartType = labels.length >= 3 ? 'radar' : 'bar';

    new Chart(ctx, {
        type: chartType,
        data: {
            labels: labels,
            datasets: [{
                label: 'Severity Weight',
                data: values,
                backgroundColor: 'rgba(99, 102, 241, 0.2)',
                borderColor: '#6366f1',
                borderWidth: 2,
                pointBackgroundColor: '#6366f1',
                pointRadius: 4,
                fill: true,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: chartType === 'radar' ? {
                r: {
                    beginAtZero: true,
                    max: 7,
                    ticks: { stepSize: 1, font: { size: 10 } },
                    pointLabels: { font: { size: 10, weight: 'bold' } }
                }
            } : {
                y: { beginAtZero: true, max: 7, ticks: { stepSize: 1 } },
                x: { ticks: { font: { size: 10 } } }
            },
            plugins: {
                legend: { display: false },
                title: {
                    display: true,
                    text: 'Symptom Severity Analysis',
                    font: { size: 12, weight: 'bold' },
                    color: '#0f172a'
                }
            }
        }
    });
}


// Open a print-ready window for a single report and trigger PDF save
function downloadReport(data, title, dateStr, badgeColor) {
    const isNotInvented = data.medicines && data.medicines.length === 1 && data.medicines[0] === '__NOT_INVENTED__';

    const makeListItems = (items) => {
        if (!items || items.length === 0) return '<li>None available</li>';
        return items.map(i => `<li>${i}</li>`).join('');
    };

    const pharmaHtml = isNotInvented
        ? `<p style="color:#dc2626;font-weight:700;padding:0.5rem 0;">⚠️ No specific medicine has been invented by scientists yet for this condition. Please consult a healthcare provider for clinical guidance.</p>`
        : `<ul>${makeListItems(data.medicines)}</ul>`;

    const html = `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Medicare AI Report — ${title}</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: 'Segoe UI', Arial, sans-serif; background: #fff; color: #0f172a; padding: 2rem; font-size: 13px; }
  .report-header { border-bottom: 3px solid ${badgeColor}; padding-bottom: 1.2rem; margin-bottom: 1.5rem; }
  .report-header .brand { font-size: 1.5rem; font-weight: 800; color: ${badgeColor}; margin-bottom: 0.3rem; }
  .report-header .subtitle { font-size: 0.85rem; color: #64748b; }
  .report-header .meta { margin-top: 0.8rem; font-size: 0.82rem; color: #475569; }
  .disease-name { display: inline-block; background: ${badgeColor}; color: white; padding: 0.35rem 1.1rem; border-radius: 20px; font-weight: 700; font-size: 1.1rem; margin: 0.8rem 0 0.3rem; text-transform: capitalize; }
  .searched-sym { font-size: 0.85rem; color: #64748b; margin-bottom: 0.5rem; }
  .section { background: #f8fafc; border: 1px solid #e2e8f0; border-left: 4px solid ${badgeColor}; border-radius: 8px; padding: 1rem 1.2rem; margin-bottom: 1rem; break-inside: avoid; }
  .section h3 { font-size: 0.95rem; font-weight: 700; color: #1e293b; border-bottom: 1px solid #e2e8f0; padding-bottom: 0.5rem; margin-bottom: 0.7rem; }
  .section p { color: #334155; line-height: 1.6; }
  .section ul { list-style: none; }
  .section ul li { padding: 0.35rem 0; padding-left: 1.4rem; border-bottom: 1px solid #f1f5f9; color: #334155; position: relative; }
  .section ul li:last-child { border-bottom: none; }
  .section ul li::before { content: "✓"; position: absolute; left: 0; color: #22c55e; font-weight: bold; }
  .footer { margin-top: 2rem; padding-top: 1rem; border-top: 1px solid #e2e8f0; font-size: 0.75rem; color: #94a3b8; text-align: center; }
  @media print {
    body { padding: 1rem; }
    .no-print { display: none; }
  }
</style>
</head>
<body>
<div class="report-header">
  <div class="brand">🏥 Medicare AI</div>
  <div class="subtitle">Personalized Health Diagnostic Report</div>
  <div class="meta">Generated on: ${dateStr} &nbsp;|&nbsp; Diagnostic: <strong>${title}</strong></div>
  <div class="disease-name">${data.disease}</div>
  <div class="searched-sym">Confidence: ${data.confidence || 0}% &nbsp;|&nbsp; Specialist: ${data.doctor || 'General Physician'}</div>
</div>

<div class="section">
  <h3>📋 Clinical Overview</h3>
  <p>${data.description || 'No description available.'}</p>
</div>

<div class="section">
  <h3>🩺 Recommended Specialist</h3>
  <p><strong>${data.doctor || 'General Physician'}</strong> — Consult this specialist for ${data.disease}.</p>
</div>

<div class="section">
  <h3>💊 Pharmacotherapy (Medicines)</h3>
  ${pharmaHtml}
</div>

<div class="section">
  <h3>🛡️ Preventative Measures</h3>
  <ul>${makeListItems(data.precautions)}</ul>
</div>

<div class="section">
  <h3>🥗 Dietary Guidelines</h3>
  <ul>${makeListItems(data.diets)}</ul>
</div>

<div class="section">
  <h3>🏃 Physical Therapy</h3>
  <ul>${makeListItems(data.workouts)}</ul>
</div>

<div class="footer">
  This report is generated by Medicare AI for informational purposes only.<br>
  Please consult a qualified medical professional before taking any action.
</div>

<script>
  window.onload = function() { window.print(); };
<\/script>
</body>
</html>`;

    const win = window.open('', '_blank', 'width=800,height=900');
    win.document.write(html);
    win.document.close();
}

// Start
init();
