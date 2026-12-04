ADMIN_PANEL_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>E-Commerce Admin Panel</title>
  <style>
    :root {
      --bg: #0f172a;
      --panel: #1e293b;
      --panel-2: #0b1220;
      --border: #334155;
      --text: #f8fafc;
      --muted: #94a3b8;
      --accent: #3b82f6;
      --accent-hover: #2563eb;
      --green: #10b981;
      --red: #ef4444;
      --amber: #f59e0b;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; }
    body { background: var(--bg); color: var(--text); min-height: 100vh; }
    .hidden { display: none !important; }
    .container { max-width: 1200px; margin: 0 auto; padding: 24px; }
    .card { background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 24px; }
    .login-wrap { max-width: 420px; margin: 80px auto; }
    h1 { font-size: 22px; font-weight: 700; margin-bottom: 6px; }
    h2 { font-size: 18px; font-weight: 600; margin-bottom: 14px; }
    p.sub { color: var(--muted); font-size: 14px; margin-bottom: 20px; }
    label { display: block; font-size: 13px; color: var(--muted); margin-bottom: 6px; margin-top: 14px; }
    input, select {
      width: 100%; padding: 10px 12px; border-radius: 8px; border: 1px solid var(--border);
      background: var(--panel-2); color: var(--text); font-size: 14px; outline: none;
    }
    input:focus, select:focus { border-color: var(--accent); }
    button {
      cursor: pointer; border: none; border-radius: 8px; padding: 10px 16px;
      font-size: 14px; font-weight: 600; color: #fff; background: var(--accent);
      transition: background 0.15s ease;
    }
    button:hover { background: var(--accent-hover); }
    button.secondary { background: #334155; }
    button.secondary:hover { background: #475569; }
    button.danger { background: var(--red); }
    button.danger:hover { background: #dc2626; }
    button.sm { padding: 6px 10px; font-size: 12px; }
    .btn-block { width: 100%; margin-top: 18px; }
    .topbar {
      display: flex; flex-wrap: wrap; gap: 12px; justify-content: space-between; align-items: center;
      margin-bottom: 20px; padding-bottom: 16px; border-bottom: 1px solid var(--border);
    }
    .topbar-actions { display: flex; gap: 10px; align-items: center; }
    .link-btn {
      color: var(--muted); text-decoration: none; font-size: 13px; padding: 8px 12px;
      border: 1px solid var(--border); border-radius: 8px;
    }
    .link-btn:hover { color: var(--text); border-color: var(--muted); }
    .stats-grid {
      display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 14px; margin-bottom: 24px;
    }
    .stat-card { background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 16px; }
    .stat-label { font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }
    .stat-value { font-size: 28px; font-weight: 700; margin-top: 6px; }
    .tabs { display: flex; gap: 8px; margin-bottom: 16px; }
    .tab-btn { background: var(--panel); border: 1px solid var(--border); color: var(--muted); }
    .tab-btn.active { background: var(--accent); border-color: var(--accent); color: #fff; }
    .toolbar { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 16px; align-items: center; }
    .toolbar input { max-width: 280px; }
    .toolbar select { max-width: 160px; }
    .table-wrap { overflow-x: auto; }
    table { width: 100%; border-collapse: collapse; font-size: 13px; }
    th, td { text-align: left; padding: 11px 10px; border-bottom: 1px solid var(--border); white-space: nowrap; }
    th { color: var(--muted); font-weight: 600; font-size: 12px; text-transform: uppercase; }
    .badge {
      display: inline-block; padding: 3px 8px; border-radius: 999px; font-size: 11px; font-weight: 600;
    }
    .badge-admin { background: rgba(59, 130, 246, 0.2); color: #60a5fa; }
    .badge-customer { background: rgba(148, 163, 184, 0.2); color: #cbd5e1; }
    .badge-ok { background: rgba(16, 185, 129, 0.2); color: #34d399; }
    .badge-warn { background: rgba(245, 158, 11, 0.2); color: #fbbf24; }
    .badge-err { background: rgba(239, 68, 68, 0.2); color: #f87171; }
    .actions { display: flex; gap: 6px; }
    .alert {
      padding: 10px 14px; border-radius: 8px; font-size: 13px; margin-bottom: 14px;
      border: 1px solid var(--border); background: var(--panel-2);
    }
    .alert.ok { border-color: var(--green); color: #6ee7b7; }
    .alert.err { border-color: var(--red); color: #fca5a5; }
    .modal-backdrop {
      position: fixed; inset: 0; background: rgba(2, 6, 23, 0.75);
      display: flex; align-items: center; justify-content: center; padding: 16px; z-index: 50;
    }
    .modal { width: 100%; max-width: 440px; }
  </style>
</head>
<body>
  <div class="container">
    <div id="toast" class="alert hidden"></div>

    <!-- Login View -->
    <div id="login-view" class="card login-wrap">
      <h1>E-Commerce Admin Panel</h1>
      <p class="sub">Sign in with an administrator account to manage users and security logs.</p>

      <form id="login-form">
        <label for="login-email">Admin Email</label>
        <input id="login-email" type="email" placeholder="admin@ecommerce.com" required />
        <label for="login-password">Password</label>
        <input id="login-password" type="password" placeholder="Enter password" required />
        <button type="submit" class="btn-block">Sign In</button>
      </form>

      <form id="twofa-form" class="hidden">
        <p class="sub" style="margin-top: 10px;">Enter the 2FA OTP sent to your email.</p>
        <label for="twofa-otp">OTP Code</label>
        <input id="twofa-otp" type="text" placeholder="6-digit OTP" required />
        <button type="submit" class="btn-block">Verify 2FA &amp; Enter</button>
      </form>
    </div>

    <!-- Dashboard View -->
    <div id="dashboard-view" class="hidden">
      <div class="topbar">
        <div>
          <h1>Admin Dashboard</h1>
          <p id="admin-identity" class="sub" style="margin-bottom: 0;"></p>
        </div>
        <div class="topbar-actions">
          <a href="/docs" target="_blank" class="link-btn">Swagger API Docs</a>
          <button id="refresh-btn" class="secondary">Refresh</button>
          <button id="logout-btn" class="danger">Logout</button>
        </div>
      </div>

      <div class="stats-grid">
        <div class="stat-card"><div class="stat-label">Total Users</div><div id="stat-total-users" class="stat-value">0</div></div>
        <div class="stat-card"><div class="stat-label">Active Users</div><div id="stat-active-users" class="stat-value">0</div></div>
        <div class="stat-card"><div class="stat-label">Verified Users</div><div id="stat-verified-users" class="stat-value">0</div></div>
        <div class="stat-card"><div class="stat-label">Admins</div><div id="stat-admin-users" class="stat-value">0</div></div>
        <div class="stat-card"><div class="stat-label">OTP Logs</div><div id="stat-total-otps" class="stat-value">0</div></div>
      </div>

      <div class="tabs">
        <button id="tab-users" class="tab-btn active">Users Management</button>
        <button id="tab-otps" class="tab-btn">OTP Security Logs</button>
      </div>

      <!-- Users Panel -->
      <div id="users-panel" class="card">
        <div class="toolbar">
          <input id="user-search" type="text" placeholder="Search email or name..." />
          <select id="role-filter">
            <option value="">All Roles</option>
            <option value="admin">Admin</option>
            <option value="customer">Customer</option>
          </select>
          <button id="search-btn" class="secondary">Filter</button>
          <button id="open-create-modal-btn" style="margin-left: auto;">+ Create User</button>
        </div>

        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Email</th>
                <th>Name</th>
                <th>Role</th>
                <th>Active</th>
                <th>Verified</th>
                <th>2FA</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody id="users-tbody"></tbody>
          </table>
        </div>
      </div>

      <!-- OTP Logs Panel -->
      <div id="otps-panel" class="card hidden">
        <h2>Recent OTP Verification Activity</h2>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Email</th>
                <th>Purpose</th>
                <th>Attempts</th>
                <th>Used</th>
                <th>Expires At</th>
                <th>Created At</th>
              </tr>
            </thead>
            <tbody id="otps-tbody"></tbody>
          </table>
        </div>
      </div>
    </div>
  </div>

  <!-- Create User Modal -->
  <div id="create-modal" class="modal-backdrop hidden">
    <div class="card modal">
      <h2>Create New User</h2>
      <form id="create-user-form">
        <label for="new-email">Email</label>
        <input id="new-email" type="email" required />
        <label for="new-name">Full Name</label>
        <input id="new-name" type="text" required minlength="2" />
        <label for="new-password">Password</label>
        <input id="new-password" type="password" required minlength="8" />
        <label for="new-role">Role</label>
        <select id="new-role">
          <option value="customer">Customer</option>
          <option value="admin">Admin</option>
        </select>
        <div style="display: flex; gap: 10px; margin-top: 18px;">
          <button type="submit" style="flex: 1;">Create</button>
          <button type="button" id="close-create-modal-btn" class="secondary" style="flex: 1;">Cancel</button>
        </div>
      </form>
    </div>
  </div>

  <script>
    const TOKEN_KEY = "ecommerce_admin_access_token";
    let pending2FA = { email: "", token: "" };
    let currentAdminId = null;

    const toastEl = document.getElementById("toast");
    const loginView = document.getElementById("login-view");
    const dashboardView = document.getElementById("dashboard-view");
    const loginForm = document.getElementById("login-form");
    const twofaForm = document.getElementById("twofa-form");

    function showToast(msg, ok = true) {
      toastEl.textContent = msg;
      toastEl.className = "alert " + (ok ? "ok" : "err");
      toastEl.classList.remove("hidden");
      setTimeout(() => toastEl.classList.add("hidden"), 5000);
    }

    function getToken() {
      return localStorage.getItem(TOKEN_KEY);
    }

    async function apiFetch(path, options = {}) {
      const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
      const token = getToken();
      if (token) headers["Authorization"] = "Bearer " + token;
      const res = await fetch(path, { ...options, headers });
      const data = await res.json();
      if (!res.ok || data.success === false) {
        throw new Error(`[${data.status_code || res.status}] ${data.message || data.detail || "Request failed"}`);
      }
      return data;
    }

    async function boot() {
      const token = getToken();
      if (!token) {
        loginView.classList.remove("hidden");
        dashboardView.classList.add("hidden");
        return;
      }
      try {
        const me = await apiFetch("/api/v1/auth/me");
        if (me.role !== "admin") {
          localStorage.removeItem(TOKEN_KEY);
          showToast("Access denied: admin role required.", false);
          loginView.classList.remove("hidden");
          dashboardView.classList.add("hidden");
          return;
        }
        currentAdminId = me.id;
        document.getElementById("admin-identity").textContent = `Signed in as ${me.full_name} (${me.email})`;
        loginView.classList.add("hidden");
        dashboardView.classList.remove("hidden");
        await refreshDashboard();
      } catch (err) {
        localStorage.removeItem(TOKEN_KEY);
        loginView.classList.remove("hidden");
        dashboardView.classList.add("hidden");
      }
    }

    loginForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const email = document.getElementById("login-email").value.trim();
      const password = document.getElementById("login-password").value;
      try {
        const data = await apiFetch("/api/v1/auth/login", {
          method: "POST",
          body: JSON.stringify({ email, password }),
        });
        if (data.requires_2fa) {
          pending2FA = { email, token: data.two_factor_token };
          loginForm.classList.add("hidden");
          twofaForm.classList.remove("hidden");
          showToast(data.debug_otp ? `${data.message} (Dev OTP: ${data.debug_otp})` : data.message, true);
          return;
        }
        localStorage.setItem(TOKEN_KEY, data.access_token);
        await boot();
        showToast("Signed in to Admin Panel.", true);
      } catch (err) {
        showToast(err.message, false);
      }
    });

    twofaForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const otp = document.getElementById("twofa-otp").value.trim();
      try {
        const data = await apiFetch("/api/v1/auth/verify-otp", {
          method: "POST",
          body: JSON.stringify({
            email: pending2FA.email,
            otp,
            purpose: "two_factor",
            two_factor_token: pending2FA.token,
          }),
        });
        localStorage.setItem(TOKEN_KEY, data.access_token);
        twofaForm.classList.add("hidden");
        loginForm.classList.remove("hidden");
        await boot();
        showToast("2FA verified. Welcome!", true);
      } catch (err) {
        showToast(err.message, false);
      }
    });

    document.getElementById("logout-btn").addEventListener("click", () => {
      localStorage.removeItem(TOKEN_KEY);
      currentAdminId = null;
      loginView.classList.remove("hidden");
      dashboardView.classList.add("hidden");
      showToast("Logged out.", true);
    });

    async function refreshDashboard() {
      await Promise.all([loadStats(), loadUsers(), loadOtps()]);
    }

    async function loadStats() {
      const s = await apiFetch("/api/v1/admin/stats");
      document.getElementById("stat-total-users").textContent = s.total_users;
      document.getElementById("stat-active-users").textContent = s.active_users;
      document.getElementById("stat-verified-users").textContent = s.verified_users;
      document.getElementById("stat-admin-users").textContent = s.admin_users;
      document.getElementById("stat-total-otps").textContent = s.total_otps;
    }

    async function loadUsers() {
      const search = document.getElementById("user-search").value.trim();
      const role = document.getElementById("role-filter").value;
      const params = new URLSearchParams();
      if (search) params.set("search", search);
      if (role) params.set("role", role);
      const data = await apiFetch("/api/v1/admin/users?" + params.toString());
      const tbody = document.getElementById("users-tbody");
      tbody.innerHTML = "";
      for (const u of data.users) {
        const tr = document.createElement("tr");
        const isSelf = u.id === currentAdminId;
        tr.innerHTML = `
          <td>${u.id}</td>
          <td>${u.email}</td>
          <td>${u.full_name}</td>
          <td><span class="badge ${u.role === "admin" ? "badge-admin" : "badge-customer"}">${u.role}</span></td>
          <td><span class="badge ${u.is_active ? "badge-ok" : "badge-err"}">${u.is_active ? "Active" : "Inactive"}</span></td>
          <td><span class="badge ${u.is_verified ? "badge-ok" : "badge-warn"}">${u.is_verified ? "Verified" : "Unverified"}</span></td>
          <td>${u.two_factor_enabled ? "On" : "Off"}</td>
          <td class="actions">
            <button class="sm secondary" ${isSelf ? "disabled" : ""} onclick="patchUser(${u.id}, { role: '${u.role === "admin" ? "customer" : "admin"}' })">Role</button>
            <button class="sm secondary" ${isSelf ? "disabled" : ""} onclick="patchUser(${u.id}, { is_active: ${!u.is_active} })">${u.is_active ? "Deactivate" : "Activate"}</button>
            <button class="sm secondary" onclick="patchUser(${u.id}, { is_verified: ${!u.is_verified} })">${u.is_verified ? "Unverify" : "Verify"}</button>
            <button class="sm danger" ${isSelf ? "disabled" : ""} onclick="removeUser(${u.id})">Delete</button>
          </td>
        `;
        tbody.appendChild(tr);
      }
    }

    async function loadOtps() {
      const data = await apiFetch("/api/v1/admin/otps");
      const tbody = document.getElementById("otps-tbody");
      tbody.innerHTML = "";
      for (const o of data.otps) {
        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td>${o.id}</td>
          <td>${o.user_email}</td>
          <td><span class="badge badge-admin">${o.purpose}</span></td>
          <td>${o.attempts}</td>
          <td><span class="badge ${o.is_used ? "badge-customer" : "badge-ok"}">${o.is_used ? "Used" : "Active"}</span></td>
          <td>${new Date(o.expires_at).toLocaleString()}</td>
          <td>${new Date(o.created_at).toLocaleString()}</td>
        `;
        tbody.appendChild(tr);
      }
    }

    window.patchUser = async (id, payload) => {
      try {
        const res = await apiFetch(`/api/v1/admin/users/${id}`, {
          method: "PATCH",
          body: JSON.stringify(payload),
        });
        showToast(res.message, true);
        await refreshDashboard();
      } catch (err) {
        showToast(err.message, false);
      }
    };

    window.removeUser = async (id) => {
      if (!confirm(`Delete user #${id}?`)) return;
      try {
        const res = await apiFetch(`/api/v1/admin/users/${id}`, { method: "DELETE" });
        showToast(res.message, true);
        await refreshDashboard();
      } catch (err) {
        showToast(err.message, false);
      }
    };

    document.getElementById("refresh-btn").addEventListener("click", () => refreshDashboard().catch((e) => showToast(e.message, false)));
    document.getElementById("search-btn").addEventListener("click", () => loadUsers().catch((e) => showToast(e.message, false)));

    document.getElementById("tab-users").addEventListener("click", () => {
      document.getElementById("tab-users").classList.add("active");
      document.getElementById("tab-otps").classList.remove("active");
      document.getElementById("users-panel").classList.remove("hidden");
      document.getElementById("otps-panel").classList.add("hidden");
    });

    document.getElementById("tab-otps").addEventListener("click", () => {
      document.getElementById("tab-otps").classList.add("active");
      document.getElementById("tab-users").classList.remove("active");
      document.getElementById("otps-panel").classList.remove("hidden");
      document.getElementById("users-panel").classList.add("hidden");
    });

    const createModal = document.getElementById("create-modal");
    document.getElementById("open-create-modal-btn").addEventListener("click", () => createModal.classList.remove("hidden"));
    document.getElementById("close-create-modal-btn").addEventListener("click", () => createModal.classList.add("hidden"));

    document.getElementById("create-user-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        const res = await apiFetch("/api/v1/admin/users", {
          method: "POST",
          body: JSON.stringify({
            email: document.getElementById("new-email").value.trim(),
            full_name: document.getElementById("new-name").value.trim(),
            password: document.getElementById("new-password").value,
            role: document.getElementById("new-role").value,
          }),
        });
        createModal.classList.add("hidden");
        e.target.reset();
        showToast(res.message, true);
        await refreshDashboard();
      } catch (err) {
        showToast(err.message, false);
      }
    });

    boot();
  </script>
</body>
</html>
"""
