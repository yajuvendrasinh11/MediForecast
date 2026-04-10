const API_URL = window.location.origin;
const token = localStorage.getItem('token');
const storedIsAdmin = localStorage.getItem('is_admin') === 'true';
const adminUsername = localStorage.getItem('username') || 'admin';

// ── Auth gate ──────────────────────────────────
if (!token || !storedIsAdmin) {
    document.getElementById('auth-gate').style.display = 'flex';
} else {
    document.getElementById('topbar').style.display = 'flex';
    document.getElementById('admin-main').style.display = 'block';
    document.getElementById('admin-username').textContent = adminUsername;
    loadAll();
}

// Logout
document.getElementById('logout-btn').addEventListener('click', () => {
    localStorage.clear();
    window.location.href = '/';
});

// ── Toast ──────────────────────────────────────
function showToast(msg, isError = false) {
    const t = document.getElementById('toast');
    t.textContent = msg;
    t.className = 'toast show' + (isError ? ' error' : '');
    setTimeout(() => { t.className = 'toast'; }, 3000);
}

// ── Helpers ────────────────────────────────────
async function apiFetch(path, options = {}) {
    const res = await fetch(`${API_URL}${path}`, {
        ...options,
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json',
            ...(options.headers || {})
        }
    });
    if (res.status === 401 || res.status === 403) {
        localStorage.clear();
        window.location.href = '/';
    }
    return res;
}

function loadAll() {
    loadStats();
    loadUsers();
    loadHistory();
}

let diseasesChart = null;
let symptomsChart = null;
let trendsChart = null;

// ── Stats ──────────────────────────────────────
async function loadStats() {
    try {
        const res = await apiFetch('/admin/stats');
        const data = await res.json();
        
        // Update basic cards
        document.getElementById('stat-users').textContent = data.total_users ?? 0;
        document.getElementById('stat-searches').textContent = data.total_searches ?? 0;

        // Update System Knowledge Base Cards
        if (data.system) {
            document.getElementById('stat-system-medicines').textContent = data.system.medicines.toLocaleString() ?? 0;
            document.getElementById('stat-system-diseases').textContent = data.system.diseases ?? 0;
            document.getElementById('stat-system-symptoms').textContent = data.system.symptoms ?? 0;
        }

        const commonOptions = {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: '#1e293b',
                    titleColor: '#f1f5f9',
                    bodyColor: '#94a3b8',
                    borderColor: '#334155',
                    borderWidth: 1
                }
            },
            scales: {
                x: {
                    grid: { color: '#334155', drawBorder: false },
                    ticks: { color: '#94a3b8', font: { family: 'Outfit' } }
                },
                y: {
                    beginAtZero: true,
                    grid: { color: '#334155', drawBorder: false },
                    ticks: { color: '#94a3b8', font: { family: 'Outfit' }, stepSize: 1 }
                }
            }
        };

        // Update Top Diseases Chart
        const diseasesCtx = document.getElementById('diseasesChart').getContext('2d');
        const diseasesLabels = (data.top_diseases || []).slice(0, 10).map(d => d.disease);
        const diseasesCounts = (data.top_diseases || []).slice(0, 10).map(d => d.count);

        if (diseasesChart) {
            diseasesChart.data.labels = diseasesLabels;
            diseasesChart.data.datasets[0].data = diseasesCounts;
            diseasesChart.update();
        } else {
            diseasesChart = new Chart(diseasesCtx, {
                type: 'bar',
                data: {
                    labels: diseasesLabels,
                    datasets: [{
                        label: 'Searches',
                        data: diseasesCounts,
                        backgroundColor: '#6366f1',
                        borderRadius: 6
                    }]
                },
                options: {
                    ...commonOptions,
                    indexAxis: 'y'
                }
            });
        }

        // Update Top Symptoms Chart
        const symptomsCtx = document.getElementById('symptomsChart').getContext('2d');
        const symptomsLabels = (data.top_symptoms || []).slice(0, 10).map(s => formatSymptom(s.symptom));
        const symptomsCounts = (data.top_symptoms || []).slice(0, 10).map(s => s.count);

        if (symptomsChart) {
            symptomsChart.data.labels = symptomsLabels;
            symptomsChart.data.datasets[0].data = symptomsCounts;
            symptomsChart.update();
        } else {
            symptomsChart = new Chart(symptomsCtx, {
                type: 'bar',
                data: {
                    labels: symptomsLabels,
                    datasets: [{
                        label: 'Times',
                        data: symptomsCounts,
                        backgroundColor: '#22c55e',
                        borderRadius: 6
                    }]
                },
                options: {
                    ...commonOptions,
                    indexAxis: 'y'
                }
            });
        }

        // Update Search Trends Chart
        const trendsCtx = document.getElementById('trendsChart').getContext('2d');
        const trendsLabels = (data.trends || []).map(t => t.date ? t.date.split('-').slice(1).join('/') : '');
        const trendsCounts = (data.trends || []).map(t => t.count);

        if (trendsChart) {
            trendsChart.data.labels = trendsLabels;
            trendsChart.data.datasets[0].data = trendsCounts;
            trendsChart.update();
        } else {
            trendsChart = new Chart(trendsCtx, {
                type: 'line',
                data: {
                    labels: trendsLabels,
                    datasets: [{
                        label: 'Searches',
                        data: trendsCounts,
                        borderColor: '#f59e0b',
                        backgroundColor: 'rgba(245, 158, 11, 0.1)',
                        fill: true,
                        tension: 0.4,
                        borderWidth: 3,
                        pointBackgroundColor: '#f59e0b'
                    }]
                },
                options: {
                    ...commonOptions,
                    scales: {
                        ...commonOptions.scales,
                        x: { ...commonOptions.scales.x, grid: { display: false } }
                    }
                }
            });
        }

    } catch (e) {
        console.error('Stats load failed', e);
    }
}

// ── Users ──────────────────────────────────────
async function loadUsers() {
    const tbody = document.getElementById('users-tbody');
    tbody.innerHTML = `<tr><td colspan="5" class="empty-state">Loading…</td></tr>`;

    try {
        const res = await apiFetch('/admin/users');
        const data = await res.json();
        const users = data.users || [];

        document.getElementById('user-count').textContent = `${users.length} users`;

        if (users.length === 0) {
            tbody.innerHTML = `<tr><td colspan="5" class="empty-state">No users registered yet.</td></tr>`;
            return;
        }

        tbody.innerHTML = users.map((u, i) => `
            <tr id="user-row-${u.username}">
                <td style="color:var(--text-muted)">${i + 1}</td>
                <td><strong>${escHtml(u.username)}</strong></td>
                <td>
                    <span class="pill ${u.is_admin ? 'pill-admin' : 'pill-user'}">
                        ${u.is_admin ? '🛡️ Admin' : '👤 User'}
                    </span>
                </td>
                <td style="color:var(--text-muted)">${escHtml(u.registered_at)}</td>
                <td>
                    ${u.is_admin
                ? `<button class="delete-btn" disabled title="Cannot delete admin">🚫 Protected</button>`
                : `<button class="delete-btn" onclick="deleteUser('${escHtml(u.username)}')">🗑️ Delete</button>`
            }
                </td>
            </tr>
        `).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="5" class="empty-state">Failed to load users.</td></tr>`;
    }
}

async function deleteUser(username) {
    if (!confirm(`Delete user "${username}"? This cannot be undone.`)) return;

    try {
        const res = await apiFetch(`/admin/users/${encodeURIComponent(username)}`, { method: 'DELETE' });
        const data = await res.json();
        if (res.ok) {
            showToast(`✅ User "${username}" deleted`);
            // Remove row immediately
            const row = document.getElementById(`user-row-${username}`);
            if (row) row.remove();
            loadStats();
        } else {
            showToast(data.detail || 'Delete failed', true);
        }
    } catch (e) {
        showToast('Network error', true);
    }
}

// ── Search History ─────────────────────────────
async function loadHistory() {
    const tbody = document.getElementById('history-tbody');
    tbody.innerHTML = `<tr><td colspan="5" class="empty-state">Loading…</td></tr>`;

    try {
        const res = await apiFetch('/admin/search-history');
        const data = await res.json();
        const history = data.history || [];

        document.getElementById('history-count').textContent = `${history.length} records`;

        if (history.length === 0) {
            tbody.innerHTML = `<tr><td colspan="7" class="empty-state">No searches yet. Users haven't run any predictions.</td></tr>`;
            return;
        }

        tbody.innerHTML = history.map((h, i) => {
            const symptoms = Array.isArray(h.symptoms) ? h.symptoms : [h.symptoms];
            const tagsHtml = symptoms.map(s =>
                `<span class="s-tag">${escHtml(formatSymptom(s))}</span>`
            ).join('');

            return `
            <tr id="history-row-${h.id}">
                <td style="color:var(--text-muted)">${i + 1}</td>
                <td style="color:var(--text-muted);font-size:0.82rem">${escHtml(h.timestamp)}</td>
                <td><strong>${escHtml(h.username)}</strong></td>
                <td><div class="symptom-tags">${tagsHtml}</div></td>
                <td>
                    <span class="pill pill-admin" style="background:rgba(99,102,241,0.12);color:#c4b5fd">
                        ${h.predicted_disease ? escHtml(h.predicted_disease).charAt(0).toUpperCase() + escHtml(h.predicted_disease).slice(1) : ''}
                    </span>
                </td>
                <td>
                    <button class="delete-btn" onclick="deleteHistoryRecord('${h.id}')">🗑️ Delete</button>
                </td>
            </tr>`;
        }).join('');

    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="6" class="empty-state">Failed to load history.</td></tr>`;
    }
}

async function deleteHistoryRecord(id) {
    if (!confirm('Delete this search record? This cannot be undone.')) return;

    try {
        const res = await apiFetch(`/admin/search-history/${id}`, { method: 'DELETE' });
        const data = await res.json();
        if (res.ok) {
            showToast('✅ Record deleted');
            const row = document.getElementById(`history-row-${id}`);
            if (row) row.remove();

            // Re-fetch stats since count decreased
            loadStats();
        } else {
            showToast(data.detail || 'Delete failed', true);
        }
    } catch (e) {
        showToast('Network error', true);
    }
}

// ── Utilities ──────────────────────────────────
function escHtml(str) {
    if (!str) return '';
    return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');
}

function formatSymptom(s) {
    return s.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
}

// Initialize everything on DOM ready
document.addEventListener('DOMContentLoaded', () => {
    console.log("Admin Panel UI Initializing...");

    // ── Stat Card Click-to-Scroll ──
    const userStat = document.getElementById('stat-users');
    if (userStat) {
        const card = userStat.closest('.stat-card');
        card.classList.add('clickable-stat');
        card.addEventListener('click', () => {
            const section = document.getElementById('users-table').closest('.section-card');
            section.scrollIntoView({ behavior: 'smooth', block: 'start' });
        });
    }

    const searchStat = document.getElementById('stat-searches');
    if (searchStat) {
        const card = searchStat.closest('.stat-card');
        card.classList.add('clickable-stat');
        card.addEventListener('click', () => {
            const section = document.getElementById('history-table').closest('.section-card');
            section.scrollIntoView({ behavior: 'smooth', block: 'start' });
        });
    }



    // No Bulk Delete Binding needed
});
