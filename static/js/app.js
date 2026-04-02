/* ═══════════════════════════════════════════════════════════════
   Finance Dashboard — Application Logic
   ═══════════════════════════════════════════════════════════════ */

const API = '/api';

// ── State ──────────────────────────────────────────────────────
let token = localStorage.getItem('token') || null;
let currentUser = null;
let currentPage = 'dashboard';
let recordsPage = 1;
let editingRecordId = null;
let editingUserId = null;
let trendChart = null;
let categoryChart = null;
let debounceTimer = null;

// ═══════════════════════════════════════════════════════════════
// API HELPERS
// ═══════════════════════════════════════════════════════════════

async function api(endpoint, options = {}) {
    const headers = { 'Content-Type': 'application/json', ...options.headers };
    if (token) headers['Authorization'] = `Bearer ${token}`;

    const res = await fetch(`${API}${endpoint}`, { ...options, headers });
    if (res.status === 204) return null;

    const data = await res.json();
    if (!res.ok) {
        const msg = data.detail || 'Something went wrong';
        throw new Error(typeof msg === 'string' ? msg : JSON.stringify(msg));
    }
    return data;
}

function formatCurrency(n) {
    return '$' + Number(n).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function formatDate(d) {
    return new Date(d + 'T00:00:00').toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
}

function showToast(msg, type = 'success') {
    const c = document.getElementById('toastContainer');
    const t = document.createElement('div');
    t.className = `toast toast-${type}`;
    t.textContent = msg;
    c.appendChild(t);
    setTimeout(() => t.remove(), 3000);
}

// ═══════════════════════════════════════════════════════════════
// AUTH
// ═══════════════════════════════════════════════════════════════

function fillDemo(email, pw) {
    document.getElementById('loginEmail').value = email;
    document.getElementById('loginPassword').value = pw;
}

document.getElementById('loginForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const alertDiv = document.getElementById('loginAlert');
    alertDiv.innerHTML = '';
    const btn = document.getElementById('loginBtn');
    btn.disabled = true;
    btn.textContent = 'Signing in...';

    try {
        const data = await api('/auth/login', {
            method: 'POST',
            body: JSON.stringify({
                email: document.getElementById('loginEmail').value,
                password: document.getElementById('loginPassword').value,
            }),
        });
        token = data.access_token;
        localStorage.setItem('token', token);
        await initApp();
    } catch (err) {
        alertDiv.innerHTML = `<div class="alert alert-error">⚠ ${err.message}</div>`;
    } finally {
        btn.disabled = false;
        btn.textContent = 'Sign In';
    }
});

function logout() {
    token = null;
    currentUser = null;
    localStorage.removeItem('token');
    document.getElementById('appLayout').style.display = 'none';
    document.getElementById('loginPage').style.display = 'flex';
    document.getElementById('loginForm').reset();
    document.getElementById('loginAlert').innerHTML = '';
}

// ═══════════════════════════════════════════════════════════════
// APP INIT
// ═══════════════════════════════════════════════════════════════

async function initApp() {
    try {
        currentUser = await api('/users/me');
    } catch {
        logout();
        return;
    }

    // Update UI for role
    const role = currentUser.role;
    document.getElementById('userName').textContent = currentUser.full_name;
    document.getElementById('userRole').textContent = role;
    document.getElementById('userAvatar').textContent = currentUser.full_name.charAt(0).toUpperCase();

    // Nav visibility
    document.getElementById('navRecords').style.display = (role === 'analyst' || role === 'admin') ? 'flex' : 'none';
    document.getElementById('navUsers').style.display = role === 'admin' ? 'flex' : 'none';
    document.getElementById('btnNewRecord').style.display = role === 'admin' ? 'inline-flex' : 'none';
    document.getElementById('thRecordActions').style.display = role === 'admin' ? '' : 'none';

    // Show app
    document.getElementById('loginPage').style.display = 'none';
    document.getElementById('appLayout').style.display = 'flex';

    navigateTo('dashboard');
}

// ═══════════════════════════════════════════════════════════════
// NAVIGATION
// ═══════════════════════════════════════════════════════════════

function navigateTo(page) {
    currentPage = page;
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));

    const target = document.getElementById(`page${capitalize(page)}`);
    if (target) target.classList.add('active');

    const navItem = document.querySelector(`.nav-item[data-page="${page}"]`);
    if (navItem) navItem.classList.add('active');

    // Load data
    if (page === 'dashboard') loadDashboard();
    else if (page === 'records') loadRecords();
    else if (page === 'users') loadUsers();
    else if (page === 'profile') loadProfile();

    // Close mobile sidebar
    document.getElementById('sidebar').classList.remove('open');
}

function capitalize(s) { return s.charAt(0).toUpperCase() + s.slice(1); }

// ═══════════════════════════════════════════════════════════════
// DASHBOARD
// ═══════════════════════════════════════════════════════════════

async function loadDashboard() {
    try {
        const data = await api('/dashboard/summary');

        // Stats
        document.getElementById('statIncome').textContent = formatCurrency(data.total_income);
        document.getElementById('statExpenses').textContent = formatCurrency(data.total_expenses);
        document.getElementById('statBalance').textContent = formatCurrency(data.net_balance);
        document.getElementById('statCount').textContent = data.record_count.toLocaleString();

        // Trend chart
        renderTrendChart(data.monthly_trends);

        // Category chart
        renderCategoryChart(data.category_totals);

        // Recent activity
        renderRecentActivity(data.recent_activity);
    } catch (err) {
        showToast(err.message, 'error');
    }
}

function renderTrendChart(trends) {
    const ctx = document.getElementById('trendChart').getContext('2d');
    if (trendChart) trendChart.destroy();

    const labels = trends.map(t => t.month);
    trendChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [
                {
                    label: 'Income',
                    data: trends.map(t => t.income),
                    backgroundColor: 'rgba(16, 185, 129, 0.7)',
                    borderColor: '#10b981',
                    borderWidth: 1,
                    borderRadius: 6,
                    barPercentage: 0.6,
                },
                {
                    label: 'Expense',
                    data: trends.map(t => t.expense),
                    backgroundColor: 'rgba(239, 68, 68, 0.7)',
                    borderColor: '#ef4444',
                    borderWidth: 1,
                    borderRadius: 6,
                    barPercentage: 0.6,
                },
                {
                    label: 'Net',
                    data: trends.map(t => t.net),
                    type: 'line',
                    borderColor: '#3b82f6',
                    backgroundColor: 'rgba(59, 130, 246, 0.1)',
                    fill: true,
                    tension: 0.4,
                    pointRadius: 4,
                    pointBackgroundColor: '#3b82f6',
                    borderWidth: 2,
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { intersect: false, mode: 'index' },
            plugins: {
                legend: {
                    labels: { color: '#8b95b0', font: { family: 'Inter', size: 11 }, usePointStyle: true, pointStyle: 'circle' }
                },
                tooltip: {
                    backgroundColor: '#1a2236',
                    titleColor: '#f0f4ff',
                    bodyColor: '#8b95b0',
                    borderColor: 'rgba(255,255,255,0.06)',
                    borderWidth: 1,
                    padding: 12,
                    callbacks: { label: (ctx) => `${ctx.dataset.label}: ${formatCurrency(ctx.parsed.y)}` }
                }
            },
            scales: {
                x: {
                    grid: { color: 'rgba(255,255,255,0.04)' },
                    ticks: { color: '#5a6478', font: { size: 11 } }
                },
                y: {
                    grid: { color: 'rgba(255,255,255,0.04)' },
                    ticks: { color: '#5a6478', font: { size: 11 }, callback: v => '$' + (v / 1000).toFixed(0) + 'k' }
                }
            }
        }
    });
}

function renderCategoryChart(categories) {
    const ctx = document.getElementById('categoryChart').getContext('2d');
    if (categoryChart) categoryChart.destroy();

    const colors = [
        '#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6',
        '#06b6d4', '#ec4899', '#14b8a6', '#f97316', '#6366f1',
        '#84cc16', '#e879f9', '#22d3ee', '#fb923c'
    ];

    // Use absolute values for the chart
    const sortedCats = [...categories].sort((a, b) => Math.abs(b.total) - Math.abs(a.total)).slice(0, 10);

    categoryChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: sortedCats.map(c => c.category),
            datasets: [{
                data: sortedCats.map(c => Math.abs(c.total)),
                backgroundColor: colors.slice(0, sortedCats.length),
                borderWidth: 0,
                hoverOffset: 8,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '65%',
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#8b95b0',
                        font: { family: 'Inter', size: 10 },
                        usePointStyle: true,
                        pointStyle: 'circle',
                        padding: 12,
                    }
                },
                tooltip: {
                    backgroundColor: '#1a2236',
                    titleColor: '#f0f4ff',
                    bodyColor: '#8b95b0',
                    borderColor: 'rgba(255,255,255,0.06)',
                    borderWidth: 1,
                    callbacks: { label: (ctx) => `${ctx.label}: ${formatCurrency(ctx.parsed)}` }
                }
            }
        }
    });
}

function renderRecentActivity(activity) {
    const tbody = document.getElementById('recentActivityBody');
    if (!activity.length) {
        tbody.innerHTML = '<tr><td colspan="5" class="empty-state"><div class="empty-icon">📭</div><p>No recent activity</p></td></tr>';
        return;
    }
    tbody.innerHTML = activity.map(a => `
        <tr>
            <td>${formatDate(a.date)}</td>
            <td>${a.category}</td>
            <td><span class="type-badge ${a.type}">${a.type === 'income' ? '↑' : '↓'} ${a.type}</span></td>
            <td><span class="amount ${a.type === 'income' ? 'positive' : 'negative'}">${formatCurrency(a.amount)}</span></td>
            <td style="max-width:200px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${a.description || '—'}</td>
        </tr>
    `).join('');
}

// ═══════════════════════════════════════════════════════════════
// RECORDS
// ═══════════════════════════════════════════════════════════════

function debounceLoadRecords() {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => loadRecords(), 400);
}

function clearFilters() {
    document.getElementById('filterType').value = '';
    document.getElementById('filterCategory').value = '';
    document.getElementById('filterStartDate').value = '';
    document.getElementById('filterEndDate').value = '';
    document.getElementById('filterSearch').value = '';
    recordsPage = 1;
    loadRecords();
}

async function loadRecords() {
    const params = new URLSearchParams({ page: recordsPage, page_size: 15 });
    const type = document.getElementById('filterType').value;
    const cat = document.getElementById('filterCategory').value;
    const sd = document.getElementById('filterStartDate').value;
    const ed = document.getElementById('filterEndDate').value;
    const search = document.getElementById('filterSearch').value;
    if (type) params.set('type', type);
    if (cat) params.set('category', cat);
    if (sd) params.set('start_date', sd);
    if (ed) params.set('end_date', ed);
    if (search) params.set('search', search);

    try {
        const data = await api(`/records/?${params}`);
        renderRecords(data);
    } catch (err) {
        showToast(err.message, 'error');
    }
}

function renderRecords(data) {
    const tbody = document.getElementById('recordsBody');
    const isAdmin = currentUser && currentUser.role === 'admin';

    if (!data.items.length) {
        tbody.innerHTML = `<tr><td colspan="${isAdmin ? 7 : 6}" class="empty-state"><div class="empty-icon">📭</div><p>No records found</p></td></tr>`;
    } else {
        tbody.innerHTML = data.items.map(r => `
            <tr>
                <td style="color:var(--text-muted)">#${r.id}</td>
                <td>${formatDate(r.date)}</td>
                <td>${r.category}</td>
                <td><span class="type-badge ${r.type}">${r.type === 'income' ? '↑' : '↓'} ${r.type}</span></td>
                <td><span class="amount ${r.type === 'income' ? 'positive' : 'negative'}">${formatCurrency(r.amount)}</span></td>
                <td style="max-width:180px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${r.description || '—'}</td>
                ${isAdmin ? `
                    <td>
                        <div class="table-actions">
                            <button class="btn-icon" onclick="editRecord(${r.id})" title="Edit">✏️</button>
                            <button class="btn-icon danger" onclick="deleteRecord(${r.id})" title="Delete">🗑️</button>
                        </div>
                    </td>
                ` : ''}
            </tr>
        `).join('');
    }

    // Pagination
    document.getElementById('paginationInfo').textContent =
        `Showing ${(data.page - 1) * data.page_size + 1}–${Math.min(data.page * data.page_size, data.total)} of ${data.total}`;

    const pctrl = document.getElementById('paginationControls');
    let btns = '';
    btns += `<button ${data.page <= 1 ? 'disabled' : ''} onclick="recordsPage=${data.page - 1};loadRecords()">‹ Prev</button>`;
    for (let i = 1; i <= data.total_pages; i++) {
        if (data.total_pages > 7 && Math.abs(i - data.page) > 2 && i !== 1 && i !== data.total_pages) {
            if (i === 2 || i === data.total_pages - 1) btns += '<button disabled>...</button>';
            continue;
        }
        btns += `<button class="${i === data.page ? 'active' : ''}" onclick="recordsPage=${i};loadRecords()">${i}</button>`;
    }
    btns += `<button ${data.page >= data.total_pages ? 'disabled' : ''} onclick="recordsPage=${data.page + 1};loadRecords()">Next ›</button>`;
    pctrl.innerHTML = btns;
}

// Record Modal
function openRecordModal(record = null) {
    editingRecordId = record ? record.id : null;
    document.getElementById('recordModalTitle').textContent = record ? 'Edit Record' : 'New Record';
    document.getElementById('recordSubmitBtn').textContent = record ? 'Update' : 'Create';

    if (record) {
        document.getElementById('recordAmount').value = record.amount;
        document.getElementById('recordType').value = record.type;
        document.getElementById('recordCategory').value = record.category;
        document.getElementById('recordDate').value = record.date;
        document.getElementById('recordDescription').value = record.description || '';
    } else {
        document.getElementById('recordForm').reset();
        document.getElementById('recordDate').value = new Date().toISOString().split('T')[0];
    }
    document.getElementById('recordModal').classList.remove('hidden');
}

function closeRecordModal() {
    document.getElementById('recordModal').classList.add('hidden');
    editingRecordId = null;
}

document.getElementById('recordForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const payload = {
        amount: parseFloat(document.getElementById('recordAmount').value),
        type: document.getElementById('recordType').value,
        category: document.getElementById('recordCategory').value,
        date: document.getElementById('recordDate').value,
        description: document.getElementById('recordDescription').value || null,
    };

    try {
        if (editingRecordId) {
            await api(`/records/${editingRecordId}`, { method: 'PUT', body: JSON.stringify(payload) });
            showToast('Record updated');
        } else {
            await api('/records/', { method: 'POST', body: JSON.stringify(payload) });
            showToast('Record created');
        }
        closeRecordModal();
        loadRecords();
    } catch (err) {
        showToast(err.message, 'error');
    }
});

async function editRecord(id) {
    try {
        const record = await api(`/records/${id}`);
        openRecordModal(record);
    } catch (err) {
        showToast(err.message, 'error');
    }
}

async function deleteRecord(id) {
    if (!confirm('Delete this record? This action uses soft delete.')) return;
    try {
        await api(`/records/${id}`, { method: 'DELETE' });
        showToast('Record deleted');
        loadRecords();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

// ═══════════════════════════════════════════════════════════════
// USERS
// ═══════════════════════════════════════════════════════════════

async function loadUsers() {
    try {
        const users = await api('/users/');
        renderUsers(users);
    } catch (err) {
        showToast(err.message, 'error');
    }
}

function renderUsers(users) {
    const tbody = document.getElementById('usersBody');
    if (!users.length) {
        tbody.innerHTML = '<tr><td colspan="6" class="empty-state"><p>No users found</p></td></tr>';
        return;
    }
    tbody.innerHTML = users.map(u => `
        <tr>
            <td>
                <div style="display:flex;align-items:center;gap:0.6rem;">
                    <div class="user-avatar" style="width:32px;height:32px;font-size:0.75rem;">${u.full_name.charAt(0).toUpperCase()}</div>
                    <span style="font-weight:500;color:var(--text-primary)">${u.full_name}</span>
                </div>
            </td>
            <td>${u.email}</td>
            <td><span class="role-badge ${u.role}">${u.role}</span></td>
            <td>
                <span class="status-badge ${u.is_active ? 'active' : 'inactive'}">
                    <span class="status-dot"></span>
                    ${u.is_active ? 'Active' : 'Inactive'}
                </span>
            </td>
            <td>${formatDate(u.created_at.split('T')[0])}</td>
            <td>
                <div class="table-actions">
                    <button class="btn-icon" onclick="editUser(${u.id})" title="Edit">✏️</button>
                    <button class="btn-icon danger" onclick="deleteUser(${u.id})" title="Delete">🗑️</button>
                </div>
            </td>
        </tr>
    `).join('');
}

// User Modal
function openUserModal(user = null) {
    editingUserId = user ? user.id : null;
    document.getElementById('userModalTitle').textContent = user ? 'Edit User' : 'New User';
    document.getElementById('userSubmitBtn').textContent = user ? 'Update' : 'Create';

    const fields = document.getElementById('userFormFields');
    if (user) {
        // Edit mode — only role & status
        fields.innerHTML = `
            <div class="form-group">
                <label>Full Name</label>
                <input type="text" class="form-input" id="userFullName" value="${user.full_name}" required>
            </div>
            <div class="form-group">
                <label>Role</label>
                <select class="form-select" id="userRoleSelect" style="width:100%">
                    <option value="viewer" ${user.role==='viewer'?'selected':''}>Viewer</option>
                    <option value="analyst" ${user.role==='analyst'?'selected':''}>Analyst</option>
                    <option value="admin" ${user.role==='admin'?'selected':''}>Admin</option>
                </select>
            </div>
            <div class="form-group">
                <label>Status</label>
                <select class="form-select" id="userStatus" style="width:100%">
                    <option value="true" ${user.is_active ? 'selected' : ''}>Active</option>
                    <option value="false" ${!user.is_active ? 'selected' : ''}>Inactive</option>
                </select>
            </div>
        `;
    } else {
        // Create mode
        fields.innerHTML = `
            <div class="form-group">
                <label>Email</label>
                <input type="email" class="form-input" id="userEmail" required>
            </div>
            <div class="form-group">
                <label>Full Name</label>
                <input type="text" class="form-input" id="userFullName" required>
            </div>
            <div class="form-group">
                <label>Password</label>
                <input type="password" class="form-input" id="userPassword" required minlength="8">
            </div>
            <div class="form-group">
                <label>Role</label>
                <select class="form-select" id="userRoleSelect" style="width:100%">
                    <option value="viewer">Viewer</option>
                    <option value="analyst">Analyst</option>
                    <option value="admin">Admin</option>
                </select>
            </div>
        `;
    }
    document.getElementById('userModal').classList.remove('hidden');
}

function closeUserModal() {
    document.getElementById('userModal').classList.add('hidden');
    editingUserId = null;
}

document.getElementById('userForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    try {
        if (editingUserId) {
            await api(`/users/${editingUserId}`, {
                method: 'PATCH',
                body: JSON.stringify({
                    full_name: document.getElementById('userFullName').value,
                    role: document.getElementById('userRoleSelect').value,
                    is_active: document.getElementById('userStatus').value === 'true',
                }),
            });
            showToast('User updated');
        } else {
            await api('/auth/register', {
                method: 'POST',
                body: JSON.stringify({
                    email: document.getElementById('userEmail').value,
                    full_name: document.getElementById('userFullName').value,
                    password: document.getElementById('userPassword').value,
                    role: document.getElementById('userRoleSelect').value,
                }),
            });
            showToast('User created');
        }
        closeUserModal();
        loadUsers();
    } catch (err) {
        showToast(err.message, 'error');
    }
});

async function editUser(id) {
    try {
        const user = await api(`/users/${id}`);
        openUserModal(user);
    } catch (err) {
        showToast(err.message, 'error');
    }
}

async function deleteUser(id) {
    if (!confirm('Permanently delete this user?')) return;
    try {
        await api(`/users/${id}`, { method: 'DELETE' });
        showToast('User deleted');
        loadUsers();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

// ═══════════════════════════════════════════════════════════════
// PROFILE
// ═══════════════════════════════════════════════════════════════

function loadProfile() {
    if (!currentUser) return;
    const info = document.getElementById('profileInfo');
    info.innerHTML = `
        <div style="display:flex;flex-direction:column;gap:1rem;">
            <div style="display:flex;align-items:center;gap:1rem;">
                <div class="user-avatar" style="width:56px;height:56px;font-size:1.3rem;">${currentUser.full_name.charAt(0).toUpperCase()}</div>
                <div>
                    <div style="font-size:1.1rem;font-weight:600;">${currentUser.full_name}</div>
                    <div style="color:var(--text-muted);font-size:0.85rem;">${currentUser.email}</div>
                </div>
            </div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:0.75rem;">
                <div style="padding:1rem;background:var(--bg-input);border-radius:var(--radius-sm);">
                    <div style="font-size:0.7rem;color:var(--text-muted);text-transform:uppercase;letter-spacing:0.06em;margin-bottom:0.25rem;">Role</div>
                    <span class="role-badge ${currentUser.role}">${currentUser.role}</span>
                </div>
                <div style="padding:1rem;background:var(--bg-input);border-radius:var(--radius-sm);">
                    <div style="font-size:0.7rem;color:var(--text-muted);text-transform:uppercase;letter-spacing:0.06em;margin-bottom:0.25rem;">Status</div>
                    <span class="status-badge active"><span class="status-dot"></span> Active</span>
                </div>
                <div style="padding:1rem;background:var(--bg-input);border-radius:var(--radius-sm);grid-column:1/-1;">
                    <div style="font-size:0.7rem;color:var(--text-muted);text-transform:uppercase;letter-spacing:0.06em;margin-bottom:0.25rem;">Member Since</div>
                    <div style="font-size:0.85rem;">${formatDate(currentUser.created_at.split('T')[0])}</div>
                </div>
            </div>
        </div>
    `;
}

document.getElementById('passwordForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    try {
        await api('/users/me/password', {
            method: 'PUT',
            body: JSON.stringify({
                current_password: document.getElementById('currentPassword').value,
                new_password: document.getElementById('newPassword').value,
            }),
        });
        showToast('Password updated');
        document.getElementById('passwordForm').reset();
    } catch (err) {
        showToast(err.message, 'error');
    }
});

// ═══════════════════════════════════════════════════════════════
// BOOTSTRAP — Auto-login if token in localStorage
// ═══════════════════════════════════════════════════════════════

(async function boot() {
    if (token) {
        try {
            await initApp();
        } catch {
            logout();
        }
    }
})();
