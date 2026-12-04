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
    .container { max-width: 1240px; margin: 0 auto; padding: 24px; }
    .card { background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 24px; }
    .login-wrap { max-width: 420px; margin: 80px auto; }
    h1 { font-size: 22px; font-weight: 700; margin-bottom: 6px; }
    h2 { font-size: 18px; font-weight: 600; margin-bottom: 14px; }
    p.sub { color: var(--muted); font-size: 14px; margin-bottom: 20px; }
    label { display: block; font-size: 13px; color: var(--muted); margin-bottom: 6px; margin-top: 12px; }
    input, select, textarea {
      width: 100%; padding: 10px 12px; border-radius: 8px; border: 1px solid var(--border);
      background: var(--panel-2); color: var(--text); font-size: 14px; outline: none;
    }
    input:focus, select:focus, textarea:focus { border-color: var(--accent); }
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
      display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 14px; margin-bottom: 24px;
    }
    .stat-card { background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 16px; }
    .stat-label { font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }
    .stat-value { font-size: 28px; font-weight: 700; margin-top: 6px; }
    .tabs { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 16px; }
    .tab-btn { background: var(--panel); border: 1px solid var(--border); color: var(--muted); }
    .tab-btn.active { background: var(--accent); border-color: var(--accent); color: #fff; }
    .toolbar { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 16px; align-items: center; }
    .toolbar input { max-width: 210px; }
    .toolbar select { max-width: 160px; }
    .table-wrap { overflow-x: auto; }
    table { width: 100%; border-collapse: collapse; font-size: 13px; }
    th, td { text-align: left; padding: 11px 10px; border-bottom: 1px solid var(--border); white-space: nowrap; }
    th { color: var(--muted); font-weight: 600; font-size: 12px; text-transform: uppercase; }
    .thumb { width: 40px; height: 40px; object-fit: cover; border-radius: 6px; border: 1px solid var(--border); background: var(--panel-2); }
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
    .modal { width: 100%; max-width: 460px; max-height: 90vh; overflow-y: auto; }
  </style>
</head>
<body>
  <div class="container">
    <div id="toast" class="alert hidden"></div>

    <!-- Login View -->
    <div id="login-view" class="card login-wrap">
      <h1>E-Commerce Admin Panel</h1>
      <p class="sub">Sign in with an administrator account to manage products, orders, users, and security logs.</p>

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
        <div class="stat-card"><div class="stat-label">Categories</div><div id="stat-total-categories" class="stat-value">0</div></div>
        <div class="stat-card"><div class="stat-label">Total Products</div><div id="stat-total-products" class="stat-value">0</div></div>
        <div class="stat-card"><div class="stat-label">Total Orders</div><div id="stat-total-orders" class="stat-value">0</div></div>
        <div class="stat-card"><div class="stat-label">Total Users</div><div id="stat-total-users" class="stat-value">0</div></div>
        <div class="stat-card"><div class="stat-label">Verified Users</div><div id="stat-verified-users" class="stat-value">0</div></div>
        <div class="stat-card"><div class="stat-label">Admins</div><div id="stat-admin-users" class="stat-value">0</div></div>
        <div class="stat-card"><div class="stat-label">OTP Logs</div><div id="stat-total-otps" class="stat-value">0</div></div>
      </div>

      <div class="tabs">
        <button id="tab-categories" class="tab-btn">Categories</button>
        <button id="tab-products" class="tab-btn active">Products</button>
        <button id="tab-orders" class="tab-btn">Orders</button>
        <button id="tab-users" class="tab-btn">Users</button>
        <button id="tab-otps" class="tab-btn">OTP Logs</button>
      </div>

      <!-- Categories Panel -->
      <div id="categories-panel" class="card hidden">
        <div class="toolbar">
          <input id="category-search" type="text" placeholder="Search category..." />
          <button id="filter-categories-btn" class="secondary">Filter</button>
          <button id="open-category-modal-btn" style="margin-left: auto;">+ Create Category</button>
        </div>

        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Slug</th>
                <th>Products</th>
                <th>Active</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody id="categories-tbody"></tbody>
          </table>
        </div>
      </div>

      <!-- Products Panel -->
      <div id="products-panel" class="card">
        <div class="toolbar">
          <input id="product-search" type="text" placeholder="Search name or category..." />
          <input id="product-category-filter" type="text" placeholder="Category (e.g. Electronics)" />
          <input id="product-min-price" type="number" step="0.01" min="0" placeholder="Min price" style="max-width: 120px;" />
          <input id="product-max-price" type="number" step="0.01" min="0" placeholder="Max price" style="max-width: 120px;" />
          <button id="filter-products-btn" class="secondary">Filter</button>
          <button id="open-product-modal-btn" style="margin-left: auto;">+ Create Product</button>
        </div>

        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Image</th>
                <th>ID</th>
                <th>Name</th>
                <th>Category</th>
                <th>Price</th>
                <th>Stock</th>
                <th>Active</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody id="products-tbody"></tbody>
          </table>
        </div>
      </div>

      <!-- Orders Panel -->
      <div id="orders-panel" class="card hidden">
        <h2>Customer Orders</h2>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>User ID</th>
                <th>Items</th>
                <th>Total</th>
                <th>Status</th>
                <th>Shipping Address</th>
                <th>Created At</th>
              </tr>
            </thead>
            <tbody id="orders-tbody"></tbody>
          </table>
        </div>
      </div>

      <!-- Users Panel -->
      <div id="users-panel" class="card hidden">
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

  <!-- Create Product Modal -->
  <div id="product-modal" class="modal-backdrop hidden">
    <div class="card modal">
      <h2>Create New Product</h2>
      <form id="create-product-form">
        <label for="prod-name">Product Name</label>
        <input id="prod-name" type="text" required minlength="2" placeholder="Wireless Headphones" />
        <label for="prod-category-id">Select Category (or enter new name below)</label>
        <select id="prod-category-id">
          <option value="">-- Choose existing category --</option>
        </select>
        <label for="prod-category">Or Category Name</label>
        <input id="prod-category" type="text" placeholder="Electronics" />
        <label for="prod-price">Price</label>
        <input id="prod-price" type="number" step="0.01" min="0.01" required placeholder="99.99" />
        <label for="prod-stock">Stock</label>
        <input id="prod-stock" type="number" min="0" value="100" required />
        <label for="prod-image">Image URL (or upload file below)</label>
        <input id="prod-image" type="text" placeholder="https://example.com/headphones.jpg" />
        <label for="prod-image-file">Upload Image File (optional)</label>
        <input id="prod-image-file" type="file" accept="image/*" />
        <label for="prod-desc">Description</label>
        <textarea id="prod-desc" rows="2" placeholder="Optional product description"></textarea>
        <div style="display: flex; gap: 10px; margin-top: 18px;">
          <button type="submit" style="flex: 1;">Create Product</button>
          <button type="button" id="close-product-modal-btn" class="secondary" style="flex: 1;">Cancel</button>
        </div>
      </form>
    </div>
  </div>

  <!-- Create Category Modal -->
  <div id="category-modal" class="modal-backdrop hidden">
    <div class="card modal">
      <h2>Create New Category</h2>
      <form id="create-category-form">
        <label for="cat-name">Category Name</label>
        <input id="cat-name" type="text" required minlength="2" placeholder="Electronics" />
        <label for="cat-desc">Description</label>
        <textarea id="cat-desc" rows="2" placeholder="Optional category description"></textarea>
        <div style="display: flex; gap: 10px; margin-top: 18px;">
          <button type="submit" style="flex: 1;">Create Category</button>
          <button type="button" id="close-category-modal-btn" class="secondary" style="flex: 1;">Cancel</button>
        </div>
      </form>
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
      const isFormData = options.body instanceof FormData;
      const headers = isFormData
        ? { ...(options.headers || {}) }
        : { "Content-Type": "application/json", ...(options.headers || {}) };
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
      await Promise.all([loadStats(), loadCategories(), loadProducts(), loadOrders(), loadUsers(), loadOtps()]);
    }

    async function loadStats() {
      const s = await apiFetch("/api/v1/admin/stats");
      document.getElementById("stat-total-categories").textContent = s.total_categories;
      document.getElementById("stat-total-products").textContent = s.total_products;
      document.getElementById("stat-total-orders").textContent = s.total_orders;
      document.getElementById("stat-total-users").textContent = s.total_users;
      document.getElementById("stat-verified-users").textContent = s.verified_users;
      document.getElementById("stat-admin-users").textContent = s.admin_users;
      document.getElementById("stat-total-otps").textContent = s.total_otps;
    }

    async function loadCategories() {
      const search = document.getElementById("category-search").value.trim();
      const params = new URLSearchParams({ include_inactive: "true" });
      if (search) params.set("search", search);
      const data = await apiFetch("/api/v1/categories?" + params.toString());

      const tbody = document.getElementById("categories-tbody");
      tbody.innerHTML = "";

      const select = document.getElementById("prod-category-id");
      select.innerHTML = '<option value="">-- Choose existing category --</option>';

      for (const c of data.categories) {
        if (c.is_active) {
          const opt = document.createElement("option");
          opt.value = c.id;
          opt.textContent = c.name;
          select.appendChild(opt);
        }
        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td>${c.id}</td>
          <td>${c.name}</td>
          <td><code>${c.slug}</code></td>
          <td>${c.product_count}</td>
          <td><span class="badge ${c.is_active ? "badge-ok" : "badge-err"}">${c.is_active ? "Active" : "Inactive"}</span></td>
          <td class="actions">
            <button class="sm secondary" onclick="toggleCategoryActive(${c.id}, ${!c.is_active})">${c.is_active ? "Disable" : "Enable"}</button>
            <button class="sm danger" onclick="removeCategory(${c.id})">Delete</button>
          </td>
        `;
        tbody.appendChild(tr);
      }
    }

    async function loadProducts() {
      const search = document.getElementById("product-search").value.trim();
      const category = document.getElementById("product-category-filter").value.trim();
      const minPrice = document.getElementById("product-min-price").value;
      const maxPrice = document.getElementById("product-max-price").value;
      const params = new URLSearchParams({ include_inactive: "true" });
      if (search) params.set("search", search);
      if (category) params.set("category", category);
      if (minPrice) params.set("min_price", minPrice);
      if (maxPrice) params.set("max_price", maxPrice);

      const data = await apiFetch("/api/v1/products?" + params.toString());
      const tbody = document.getElementById("products-tbody");
      tbody.innerHTML = "";
      for (const p of data.products) {
        const tr = document.createElement("tr");
        const imgHtml = p.image
          ? `<img class="thumb" src="${p.image}" alt="${p.name}" />`
          : `<span class="badge badge-customer">No Image</span>`;
        tr.innerHTML = `
          <td>${imgHtml}</td>
          <td>${p.id}</td>
          <td>${p.name}</td>
          <td><span class="badge badge-admin">${p.category}</span></td>
          <td>$${Number(p.price).toFixed(2)}</td>
          <td>${p.stock}</td>
          <td><span class="badge ${p.is_active ? "badge-ok" : "badge-err"}">${p.is_active ? "Active" : "Inactive"}</span></td>
          <td class="actions">
            <button class="sm secondary" onclick="toggleProductActive(${p.id}, ${!p.is_active})">${p.is_active ? "Disable" : "Enable"}</button>
            <button class="sm danger" onclick="removeProduct(${p.id})">Delete</button>
          </td>
        `;
        tbody.appendChild(tr);
      }
    }

    async function loadOrders() {
      const data = await apiFetch("/api/v1/orders/admin/all");
      const tbody = document.getElementById("orders-tbody");
      tbody.innerHTML = "";
      for (const o of data.orders) {
        const itemsText = o.items.map((i) => `${i.product_name} x${i.quantity}`).join(", ");
        const statuses = ["pending", "confirmed", "shipped", "delivered", "cancelled"];
        const optionsHtml = statuses
          .map((st) => `<option value="${st}" ${st === o.status ? "selected" : ""}>${st}</option>`)
          .join("");
        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td>#${o.id}</td>
          <td>${o.user_id}</td>
          <td>${itemsText}</td>
          <td>$${Number(o.total_amount).toFixed(2)}</td>
          <td>
            <select onchange="changeOrderStatus(${o.id}, this.value)" style="width: auto; padding: 5px 8px;">
              ${optionsHtml}
            </select>
          </td>
          <td>${o.shipping_address || "-"}</td>
          <td>${new Date(o.created_at).toLocaleString()}</td>
        `;
        tbody.appendChild(tr);
      }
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

    window.toggleCategoryActive = async (id, is_active) => {
      try {
        const res = await apiFetch(`/api/v1/categories/${id}`, {
          method: "PATCH",
          body: JSON.stringify({ is_active }),
        });
        showToast(res.message, true);
        await refreshDashboard();
      } catch (err) {
        showToast(err.message, false);
      }
    };

    window.removeCategory = async (id) => {
      if (!confirm(`Delete category #${id}?`)) return;
      try {
        const res = await apiFetch(`/api/v1/categories/${id}`, { method: "DELETE" });
        showToast(res.message, true);
        await refreshDashboard();
      } catch (err) {
        showToast(err.message, false);
      }
    };

    window.toggleProductActive = async (id, is_active) => {
      try {
        const res = await apiFetch(`/api/v1/products/${id}`, {
          method: "PATCH",
          body: JSON.stringify({ is_active }),
        });
        showToast(res.message, true);
        await refreshDashboard();
      } catch (err) {
        showToast(err.message, false);
      }
    };

    window.removeProduct = async (id) => {
      if (!confirm(`Delete product #${id}?`)) return;
      try {
        const res = await apiFetch(`/api/v1/products/${id}`, { method: "DELETE" });
        showToast(res.message, true);
        await refreshDashboard();
      } catch (err) {
        showToast(err.message, false);
      }
    };

    window.changeOrderStatus = async (id, status) => {
      try {
        const res = await apiFetch(`/api/v1/orders/admin/${id}/status`, {
          method: "PATCH",
          body: JSON.stringify({ status }),
        });
        showToast(res.message, true);
        await refreshDashboard();
      } catch (err) {
        showToast(err.message, false);
      }
    };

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
    document.getElementById("filter-categories-btn").addEventListener("click", () => loadCategories().catch((e) => showToast(e.message, false)));
    document.getElementById("filter-products-btn").addEventListener("click", () => loadProducts().catch((e) => showToast(e.message, false)));
    document.getElementById("search-btn").addEventListener("click", () => loadUsers().catch((e) => showToast(e.message, false)));

    const tabMap = {
      "tab-categories": "categories-panel",
      "tab-products": "products-panel",
      "tab-orders": "orders-panel",
      "tab-users": "users-panel",
      "tab-otps": "otps-panel",
    };
    for (const [tabId, panelId] of Object.entries(tabMap)) {
      document.getElementById(tabId).addEventListener("click", () => {
        for (const [t, p] of Object.entries(tabMap)) {
          document.getElementById(t).classList.toggle("active", t === tabId);
          document.getElementById(p).classList.toggle("hidden", p !== panelId);
        }
      });
    }

    const productModal = document.getElementById("product-modal");
    document.getElementById("open-product-modal-btn").addEventListener("click", () => productModal.classList.remove("hidden"));
    document.getElementById("close-product-modal-btn").addEventListener("click", () => productModal.classList.add("hidden"));

    document.getElementById("create-product-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        let imageUrl = document.getElementById("prod-image").value.trim() || null;
        const fileInput = document.getElementById("prod-image-file");
        if (fileInput.files && fileInput.files[0]) {
          const fd = new FormData();
          fd.append("file", fileInput.files[0]);
          const uploadRes = await apiFetch("/api/v1/products/upload-image", {
            method: "POST",
            body: fd,
          });
          imageUrl = uploadRes.image_url;
        }
        const catIdVal = document.getElementById("prod-category-id").value;
        const catNameVal = document.getElementById("prod-category").value.trim();
        const productPayload = {
          name: document.getElementById("prod-name").value.trim(),
          price: parseFloat(document.getElementById("prod-price").value),
          stock: parseInt(document.getElementById("prod-stock").value, 10),
          image: imageUrl,
          description: document.getElementById("prod-desc").value.trim() || null,
        };
        if (catIdVal) productPayload.category_id = parseInt(catIdVal, 10);
        if (catNameVal) productPayload.category = catNameVal;

        const res = await apiFetch("/api/v1/products", {
          method: "POST",
          body: JSON.stringify(productPayload),
        });
        productModal.classList.add("hidden");
        e.target.reset();
        showToast(res.message, true);
        await refreshDashboard();
      } catch (err) {
        showToast(err.message, false);
      }
    });

    const categoryModal = document.getElementById("category-modal");
    document.getElementById("open-category-modal-btn").addEventListener("click", () => categoryModal.classList.remove("hidden"));
    document.getElementById("close-category-modal-btn").addEventListener("click", () => categoryModal.classList.add("hidden"));

    document.getElementById("create-category-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        const res = await apiFetch("/api/v1/categories", {
          method: "POST",
          body: JSON.stringify({
            name: document.getElementById("cat-name").value.trim(),
            description: document.getElementById("cat-desc").value.trim() || null,
          }),
        });
        categoryModal.classList.add("hidden");
        e.target.reset();
        showToast(res.message, true);
        await refreshDashboard();
      } catch (err) {
        showToast(err.message, false);
      }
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
