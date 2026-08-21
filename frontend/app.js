const API_BASE = "/api/v1";
const AUTH_KEY = "visionasset.auth";

const state = {
  assets: [],
  inventory: [],
  employees: [],
  transactions: [],
  auditLogs: [],
  recognizedEmployee: null,
  kioskSelection: {},
};

const app = document.getElementById("app");

function getAuth() {
  try {
    return JSON.parse(localStorage.getItem(AUTH_KEY) || "null");
  } catch {
    return null;
  }
}

function setAuth(value) {
  if (!value) {
    localStorage.removeItem(AUTH_KEY);
    return;
  }
  localStorage.setItem(AUTH_KEY, JSON.stringify(value));
}

function authToken() {
  return getAuth()?.token || "";
}

function authHeaders(extra = {}) {
  const token = authToken();
  return token ? { ...extra, "X-Auth-Token": token } : extra;
}

function moneyLike(value) {
  return String(value);
}

function escapeHtml(text) {
  return String(text ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

async function apiFetch(path, options = {}) {
  const hasBody = options.body !== undefined && !(options.body instanceof FormData);
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      ...(hasBody ? { "Content-Type": "application/json" } : {}),
      ...authHeaders(options.headers || {}),
    },
  });

  const contentType = response.headers.get("content-type") || "";
  const payload = contentType.includes("application/json") ? await response.json() : await response.text();

  if (!response.ok) {
    const message = typeof payload === "string" ? payload : payload?.detail || "Request failed";
    throw new Error(message);
  }

  return payload;
}

async function readJsonOrText(response) {
  const contentType = response.headers.get("content-type") || "";
  if (contentType.includes("application/json")) {
    return await response.json();
  }
  return { detail: await response.text() };
}

async function loadDashboardData() {
  const [assets, inventory, employees, transactions, auditLogs] = await Promise.all([
    apiFetch("/assets"),
    apiFetch("/inventory"),
    apiFetch("/employees"),
    apiFetch("/transactions"),
    apiFetch("/audit-logs"),
  ]);

  state.assets = assets;
  state.inventory = inventory;
  state.employees = employees;
  state.transactions = transactions;
  state.auditLogs = auditLogs;
}

function mergeAssetsAndInventory() {
  const invByAssetId = new Map(state.inventory.map((item) => [item.asset_id, item]));
  return state.assets.map((asset) => ({
    ...asset,
    inventory: invByAssetId.get(asset.id) || null,
  }));
}

function formatDate(value) {
  if (!value) return "n/a";
  return new Intl.DateTimeFormat("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

function employeeNameById(id) {
  return state.employees.find((employee) => employee.id === id)?.full_name || "Unknown employee";
}

function inventoryByAssetId(assetId) {
  return state.inventory.find((item) => item.asset_id === assetId) || null;
}

function renderShell({ title, subtitle, nav = "", body }) {
  app.innerHTML = `
    <div class="page">
      <div class="topbar">
        <div class="brand">
          <div class="brand-mark"></div>
          <div class="brand-text">
            <strong>VisionAsset</strong>
            <span>${escapeHtml(subtitle || "Smart asset vending")}</span>
          </div>
        </div>
        <div class="nav">${nav}</div>
      </div>
      ${body}
    </div>
  `;
  document.title = title;
}

function landingMarkup() {
  const nav = `
    <a href="/kiosk">Employee Kiosk</a>
    <a href="/register">Face Enrollment</a>
    <a href="/admin">Admin Console</a>
  `;

  const totals = {
    assets: state.assets.length,
    inventory: state.inventory.length,
    employees: state.employees.length,
    transactions: state.transactions.length,
  };

  renderShell({
    title: "VisionAsset | Launchpad",
    subtitle: "Face-first inventory control",
    nav,
    body: `
      <section class="hero">
        <div class="panel pad">
          <div class="eyebrow">Inventory vending system</div>
          <h1>From face scan to issued asset, in one flow.</h1>
          <p class="lead">
            The kiosk uses browser camera capture for face identification, the admin panel manages stock and issue history, and the enrollment page lets employees register or refresh their own face record.
          </p>
          <div class="hero-actions">
            <a class="button primary" href="/kiosk">Open employee kiosk</a>
            <a class="button secondary" href="/register">Enroll a face</a>
            <a class="button secondary" href="/admin">Open admin console</a>
          </div>
        </div>
        <div class="panel pad">
          <div class="eyebrow">Live demo data</div>
          <h2>Seeded inventory</h2>
          <div class="stats-grid section">
            <div class="stat-card"><span>Assets</span><strong>${totals.assets}</strong></div>
            <div class="stat-card"><span>Inventory rows</span><strong>${totals.inventory}</strong></div>
            <div class="stat-card"><span>Employees</span><strong>${totals.employees}</strong></div>
            <div class="stat-card"><span>Transactions</span><strong>${totals.transactions}</strong></div>
          </div>
        </div>
      </section>

      <section class="grid-3">
        <div class="panel pad">
          <div class="eyebrow">Employee flow</div>
          <h2>Face enrollment</h2>
          <p class="mini">Employee code and demo password first, then one browser camera capture to save the face image.</p>
        </div>
        <div class="panel pad">
          <div class="eyebrow">Checkout flow</div>
          <h2>Browser kiosk</h2>
          <p class="mini">Recognize the employee from webcam, select items, and submit a checkout request against live stock.</p>
        </div>
        <div class="panel pad">
          <div class="eyebrow">Admin flow</div>
          <h2>Inventory control</h2>
          <p class="mini">Modify stock numbers, add assets, inspect who took what, and review the audit trail.</p>
        </div>
      </section>
    `,
  });
}

function pageNav(authLabel = "") {
  const auth = getAuth();
  const authButton = auth
    ? `<button id="logoutBtn">Logout${authLabel ? ` (${escapeHtml(authLabel)})` : ""}</button>`
    : "";
  return `
    <a href="/">Home</a>
    <a href="/kiosk">Kiosk</a>
    <a href="/register">Enroll</a>
    <a href="/admin">Admin</a>
    ${authButton}
  `;
}

function bindLogout() {
  const btn = document.getElementById("logoutBtn");
  if (btn) {
    btn.addEventListener("click", () => {
      setAuth(null);
      location.href = "/";
    });
  }
}

function stopStream(stream) {
  if (!stream) return;
  stream.getTracks().forEach((track) => track.stop());
}

async function captureBlobFromVideo(videoEl) {
  const canvas = document.createElement("canvas");
  canvas.width = videoEl.videoWidth || 1280;
  canvas.height = videoEl.videoHeight || 720;
  const ctx = canvas.getContext("2d");
  ctx.drawImage(videoEl, 0, 0, canvas.width, canvas.height);
  return await new Promise((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.92));
}

function cameraPanel({ title, subtitle, idPrefix }) {
  return `
    <div class="camera-wrap">
      <div class="camera-frame">
        <video id="${idPrefix}Video" autoplay playsinline></video>
        <div class="overlay"></div>
      </div>
      <div class="camera-tools">
        <button class="button primary" id="${idPrefix}Start">Start camera</button>
        <button class="button secondary" id="${idPrefix}Capture">Capture frame</button>
        <button class="button secondary" id="${idPrefix}Stop">Stop camera</button>
      </div>
      <div class="notice">${escapeHtml(title)}${subtitle ? ` - ${escapeHtml(subtitle)}` : ""}</div>
      <div id="${idPrefix}Preview" class="notice">No capture yet.</div>
    </div>
  `;
}

async function renderRegisterPage() {
  renderShell({
    title: "VisionAsset | Face Enrollment",
    subtitle: "Register your face",
    nav: pageNav("employee"),
    body: `
      <section class="layout-grid">
        <div class="panel pad">
          <div class="eyebrow">Employee setup</div>
          <h1>Enroll a face for a single employee account.</h1>
          <p class="lead">Use the employee code and demo password to unlock the capture step, then save the face image against that employee record.</p>
          <div class="divider"></div>
          <form id="employeeLoginForm" class="stack">
            <div class="form-row">
              <div class="field">
                <label for="employeeCode">Employee code</label>
                <input id="employeeCode" placeholder="EMP-1001" required />
              </div>
              <div class="field">
                <label for="employeePassword">Password</label>
                <input id="employeePassword" type="password" placeholder="demo123" required />
              </div>
            </div>
            <button class="button primary" type="submit">Verify employee</button>
          </form>
          <div id="employeeAuthNotice" class="notice">Demo password: <strong>demo123</strong></div>
          <div class="divider"></div>
          <div id="employeeIdentity" class="notice">No employee verified yet.</div>
        </div>
        <div class="panel pad">
          <div class="eyebrow">Camera</div>
          <h2>Capture and save</h2>
          ${cameraPanel({ title: "Capture your face while logged in", subtitle: "The saved image is used by the kiosk recognition flow.", idPrefix: "register" })}
        </div>
      </section>
    `,
  });

  bindLogout();

  const notice = document.getElementById("employeeAuthNotice");
  const identity = document.getElementById("employeeIdentity");
  const loginForm = document.getElementById("employeeLoginForm");
  const startBtn = document.getElementById("registerStart");
  const captureBtn = document.getElementById("registerCapture");
  const stopBtn = document.getElementById("registerStop");
  const preview = document.getElementById("registerPreview");
  const video = document.getElementById("registerVideo");

  let stream = null;
  let currentEmployee = null;

  loginForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    try {
      const payload = {
        employee_code: document.getElementById("employeeCode").value.trim(),
        password: document.getElementById("employeePassword").value,
      };
      const session = await apiFetch("/auth/employee/login", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      setAuth(session);
      currentEmployee = session;
      notice.className = "notice success";
      notice.innerHTML = `Verified ${escapeHtml(session.username)}. You can now capture and save the face image.`;
      identity.innerHTML = `Logged in as <strong>${escapeHtml(session.employee_code)}</strong> with employee id <code>${escapeHtml(session.employee_id)}</code>.`;
    } catch (error) {
      notice.className = "notice error";
      notice.textContent = error.message;
    }
  });

  startBtn.addEventListener("click", async () => {
    try {
      if (!navigator.mediaDevices?.getUserMedia) {
        throw new Error("Camera access is not available in this browser.");
      }
      stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "user" }, audio: false });
      video.srcObject = stream;
      await video.play();
      preview.textContent = "Camera ready. Center the face and press capture.";
    } catch (error) {
      preview.className = "notice error";
      preview.textContent = error.message;
    }
  });

  captureBtn.addEventListener("click", async () => {
    try {
      if (!currentEmployee) {
        throw new Error("Please verify the employee first.");
      }
      if (!video.srcObject) {
        throw new Error("Start the camera first.");
      }
      const blob = await captureBlobFromVideo(video);
      const form = new FormData();
      form.append("file", blob, "face.jpg");
      const response = await fetch(`${API_BASE}/employees/${currentEmployee.employee_id}/face`, {
        method: "POST",
        headers: authHeaders(),
        body: form,
      });
      const data = await readJsonOrText(response);
      if (!response.ok) {
        throw new Error(data.detail || "Face save failed");
      }
      preview.className = "notice success";
      preview.innerHTML = `Face saved for <strong>${escapeHtml(data.full_name)}</strong>.`;
    } catch (error) {
      preview.className = "notice error";
      preview.textContent = error.message;
    }
  });

  stopBtn.addEventListener("click", () => {
    stopStream(stream);
    stream = null;
    video.srcObject = null;
    preview.textContent = "Camera stopped.";
  });
}

function inventoryCardsHtml(items, mode = "kiosk") {
  return items
    .map((item) => {
      const inv = item.inventory;
      const available = inv?.quantity_available ?? 0;
      const warning = available <= (inv?.reorder_level ?? 0) ? "danger" : available <= 3 ? "warning" : "success";
      const controls = mode === "kiosk"
        ? `
          <div class="divider"></div>
          <div class="field">
            <label>Quantity</label>
            <input class="table-input" type="number" min="0" max="${available}" value="0" data-asset-id="${item.id}" />
          </div>
        `
        : "";

      return `
        <div class="item-card">
          <div class="item-meta">
            <span class="pill ${warning}">${inv ? `${available} available` : "No stock row"}</span>
            <span class="pill">${escapeHtml(item.category)}</span>
          </div>
          <h3>${escapeHtml(item.name)}</h3>
          <p class="muted">${escapeHtml(item.description || "No description")}</p>
          <div class="item-meta">
            <span class="pill">SKU ${escapeHtml(item.sku)}</span>
            <span class="pill">Limit ${escapeHtml(item.checkout_limit_days)} days</span>
          </div>
          ${controls}
        </div>
      `;
    })
    .join("");
}

async function renderKioskPage() {
  await loadDashboardData();
  const items = mergeAssetsAndInventory();

  renderShell({
    title: "VisionAsset | Employee Kiosk",
    subtitle: "Face scan checkout",
    nav: pageNav(state.recognizedEmployee?.employee_code || ""),
    body: `
      <section class="layout-grid">
        <div class="panel pad">
          <div class="eyebrow">Kiosk login</div>
          <h1>Look at the camera to identify the employee.</h1>
          <p class="lead">Capture a webcam frame, compare it against the saved employee face image, then use the recognized identity to issue items from stock.</p>
          <div class="divider"></div>
          ${cameraPanel({ title: "No camera permission is sent to the backend", subtitle: "The browser captures one frame and uploads it for face matching.", idPrefix: "kiosk" })}
        </div>
        <div class="panel pad">
          <div class="eyebrow">Session</div>
          <h2 id="kioskName">No employee recognized yet.</h2>
          <p class="mini" id="kioskMeta">Use the face scan to unlock the catalog.</p>
          <div class="divider"></div>
          <div class="stats-grid">
            <div class="stat-card"><span>Total assets</span><strong>${state.assets.length}</strong></div>
            <div class="stat-card"><span>Stock rows</span><strong>${state.inventory.length}</strong></div>
          </div>
          <div class="divider"></div>
          <div id="kioskReceipt" class="notice">Waiting for a face scan.</div>
        </div>
      </section>

      <section class="section panel pad" id="catalogShell" style="display:none;">
        <div class="section-title">
          <div>
            <div class="eyebrow">Catalog</div>
            <h2>Request items</h2>
          </div>
          <button class="button primary" id="checkoutBtn">Submit checkout</button>
        </div>
        <div class="catalog-grid" id="catalogGrid">${inventoryCardsHtml(items, "kiosk")}</div>
      </section>
    `,
  });

  bindLogout();

  const startBtn = document.getElementById("kioskStart");
  const captureBtn = document.getElementById("kioskCapture");
  const stopBtn = document.getElementById("kioskStop");
  const video = document.getElementById("kioskVideo");
  const receipt = document.getElementById("kioskReceipt");
  const kioskName = document.getElementById("kioskName");
  const kioskMeta = document.getElementById("kioskMeta");
  const catalogShell = document.getElementById("catalogShell");
  const checkoutBtn = document.getElementById("checkoutBtn");

  let stream = null;

  startBtn.addEventListener("click", async () => {
    try {
      stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "user" }, audio: false });
      video.srcObject = stream;
      await video.play();
      receipt.className = "notice";
      receipt.textContent = "Camera started. Capture a face frame to identify the employee.";
    } catch (error) {
      receipt.className = "notice error";
      receipt.textContent = error.message;
    }
  });

  captureBtn.addEventListener("click", async () => {
    try {
      if (!video.srcObject) {
        throw new Error("Start the camera first.");
      }
      const blob = await captureBlobFromVideo(video);
      const form = new FormData();
      form.append("file", blob, "identify.jpg");
      const response = await fetch(`${API_BASE}/vending/identify`, {
        method: "POST",
        body: form,
      });
      const data = await readJsonOrText(response);
      if (!response.ok) {
        throw new Error(data.detail || "Employee not recognized");
      }
      state.recognizedEmployee = data;
      kioskName.innerHTML = `Welcome back, <strong>${escapeHtml(data.full_name)}</strong>`;
      kioskMeta.textContent = `${data.department || "Department not set"} - ${data.employee_code}`;
      receipt.className = "notice success";
      receipt.textContent = "Employee recognized. Select the items below.";
      catalogShell.style.display = "block";
    } catch (error) {
      receipt.className = "notice error";
      receipt.textContent = error.message;
    }
  });

  stopBtn.addEventListener("click", () => {
    stopStream(stream);
    stream = null;
    video.srcObject = null;
  });

  checkoutBtn.addEventListener("click", async () => {
    try {
      if (!state.recognizedEmployee) {
        throw new Error("Scan an employee face first.");
      }
      const payload = Array.from(document.querySelectorAll("[data-asset-id]"))
        .map((input) => ({ asset_id: input.dataset.assetId, quantity: Number(input.value || 0) }))
        .filter((item) => item.quantity > 0);
      if (!payload.length) {
        throw new Error("Select at least one item.");
      }
      const response = await apiFetch("/vending/checkout", {
        method: "POST",
        body: JSON.stringify({
          employee_id: state.recognizedEmployee.id,
          assets: payload,
        }),
      });

      receipt.className = "notice success";
      receipt.innerHTML = `
        Checkout completed for <strong>${escapeHtml(state.recognizedEmployee.full_name)}</strong>.<br />
        Transaction: <strong>${escapeHtml(response.transaction_number)}</strong><br />
        Status: <strong>${escapeHtml(response.status)}</strong>
      `;
      await loadDashboardData();
      const refreshed = mergeAssetsAndInventory();
      document.getElementById("catalogGrid").innerHTML = inventoryCardsHtml(refreshed, "kiosk");
    } catch (error) {
      receipt.className = "notice error";
      receipt.textContent = error.message;
    }
  });
}

function buildTableRows(rows, renderCell) {
  return rows
    .map((row, index) => `<tr>${renderCell(row, index)}</tr>`)
    .join("");
}

function adminInventoryRows(items) {
  return buildTableRows(items, (item) => {
    const inv = item.inventory;
    const values = inv || { quantity_total: 0, quantity_available: 0, quantity_reserved: 0, reorder_level: 0 };
    return `
      <td>
        <strong>${escapeHtml(item.name)}</strong><br />
        <span class="mini">${escapeHtml(item.sku)} - ${escapeHtml(item.category)}</span>
      </td>
      <td>${inv ? escapeHtml(inv.id) : "<span class='pill danger'>missing</span>"}</td>
      <td><input class="field-input table-input" data-field="quantity_total" data-inventory-id="${inv?.id || ""}" value="${values.quantity_total}" /></td>
      <td><input class="field-input table-input" data-field="quantity_available" data-inventory-id="${inv?.id || ""}" value="${values.quantity_available}" /></td>
      <td><input class="field-input table-input" data-field="quantity_reserved" data-inventory-id="${inv?.id || ""}" value="${values.quantity_reserved}" /></td>
      <td><input class="field-input table-input" data-field="reorder_level" data-inventory-id="${inv?.id || ""}" value="${values.reorder_level}" /></td>
      <td>
        <button class="button secondary" data-save-inventory="${inv?.id || ""}" data-asset-id="${item.id}">Save</button>
      </td>
    `;
  });
}

function adminTransactionsRows() {
  return buildTableRows(state.transactions, (txn) => {
    const items = Array.isArray(txn.asset_snapshot) ? txn.asset_snapshot : [];
    return `
      <td>${escapeHtml(txn.transaction_number)}</td>
      <td>${escapeHtml(employeeNameById(txn.employee_id))}</td>
      <td>${escapeHtml(txn.status)}</td>
      <td>${escapeHtml(items.map((item) => `${item.name} x ${item.quantity}`).join(", "))}</td>
      <td>${escapeHtml(txn.requested_quantity)}</td>
      <td>${escapeHtml(txn.fulfilled_quantity)}</td>
      <td>${escapeHtml(formatDate(txn.created_at))}</td>
    `;
  });
}

function adminLogsRows() {
  return buildTableRows(state.auditLogs, (log) => {
    return `
      <td>${escapeHtml(formatDate(log.created_at))}</td>
      <td>${escapeHtml(employeeNameById(log.employee_id))}</td>
      <td>${escapeHtml(log.action)}</td>
      <td>${escapeHtml(log.entity_type || "")}</td>
      <td>${escapeHtml(log.message)}</td>
    `;
  });
}

async function renderAdminPage() {
  const auth = getAuth();
  if (auth?.role === "admin") {
    await loadDashboardData();
  }

  renderShell({
    title: "VisionAsset | Admin Console",
    subtitle: "Stock and audit control",
    nav: pageNav(auth?.username || ""),
    body: auth?.role === "admin"
      ? `
        <section class="hero">
          <div class="panel pad">
            <div class="eyebrow">Operations dashboard</div>
            <h1>Inventory, transactions, and audits in one view.</h1>
            <p class="lead">Adjust quantities, add assets, and inspect who took what item with a full trail back to the employee record.</p>
          </div>
          <div class="panel pad">
            <div class="stats-grid">
              <div class="stat-card"><span>Assets</span><strong>${state.assets.length}</strong></div>
              <div class="stat-card"><span>Inventory</span><strong>${state.inventory.length}</strong></div>
              <div class="stat-card"><span>Transactions</span><strong>${state.transactions.length}</strong></div>
              <div class="stat-card"><span>Audit logs</span><strong>${state.auditLogs.length}</strong></div>
            </div>
          </div>
        </section>

        <section class="section panel pad">
          <div class="section-title">
            <div>
              <div class="eyebrow">Assets</div>
              <h2>Restock and edit inventory</h2>
            </div>
            <button class="button primary" id="refreshAdminBtn">Refresh data</button>
          </div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Asset</th>
                  <th>Inventory id</th>
                  <th>Total</th>
                  <th>Available</th>
                  <th>Reserved</th>
                  <th>Reorder</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody id="inventoryTableBody">${adminInventoryRows(mergeAssetsAndInventory())}</tbody>
            </table>
          </div>
        </section>

        <section class="section grid-2">
          <div class="panel pad">
            <div class="section-title">
              <div>
                <div class="eyebrow">New asset</div>
                <h2>Add catalog item</h2>
              </div>
            </div>
            <form id="assetForm" class="stack">
              <div class="form-row">
                <div class="field"><label>SKU</label><input id="assetSku" placeholder="ACC-NEW-001" required /></div>
                <div class="field"><label>Name</label><input id="assetName" placeholder="New asset" required /></div>
              </div>
              <div class="form-row">
                <div class="field"><label>Category</label><input id="assetCategory" placeholder="Accessories" required /></div>
                <div class="field"><label>Model number</label><input id="assetModel" placeholder="MN-100" /></div>
              </div>
              <div class="field"><label>Description</label><textarea id="assetDescription" placeholder="Describe the asset"></textarea></div>
              <div class="form-row">
                <div class="field"><label>Checkout days</label><input id="assetDays" type="number" min="1" value="7" /></div>
                <div class="field"><label>Initial stock</label><input id="assetStock" type="number" min="0" value="0" /></div>
              </div>
              <button class="button primary" type="submit">Create asset</button>
              <div id="assetFormNotice" class="notice">Creating an asset also opens the path for a new inventory row.</div>
            </form>
          </div>
          <div class="panel pad">
            <div class="section-title">
              <div>
                <div class="eyebrow">Issues</div>
                <h2>Who took what</h2>
              </div>
            </div>
            <div class="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Txn</th>
                    <th>Employee</th>
                    <th>Status</th>
                    <th>Items</th>
                    <th>Requested</th>
                    <th>Fulfilled</th>
                    <th>Time</th>
                  </tr>
                </thead>
                <tbody>${adminTransactionsRows()}</tbody>
              </table>
            </div>
          </div>
        </section>

        <section class="section panel pad">
          <div class="section-title">
            <div>
              <div class="eyebrow">Audit</div>
              <h2>Event log</h2>
            </div>
          </div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Time</th>
                  <th>Employee</th>
                  <th>Action</th>
                  <th>Entity</th>
                  <th>Message</th>
                </tr>
              </thead>
              <tbody>${adminLogsRows()}</tbody>
            </table>
          </div>
        </section>
      `
      : `
        <section class="hero">
          <div class="panel pad">
            <div class="eyebrow">Admin access</div>
            <h1>Sign in to manage the inventory.</h1>
            <p class="lead">This demo uses a simple admin login so you can immediately edit stock and inspect checkouts without building a full identity provider first.</p>
            <div class="divider"></div>
            <form id="adminLoginForm" class="stack">
              <div class="form-row">
                <div class="field"><label>Username</label><input id="adminUser" value="admin" /></div>
                <div class="field"><label>Password</label><input id="adminPass" type="password" value="admin123" /></div>
              </div>
              <button class="button primary" type="submit">Login</button>
            </form>
            <div id="adminLoginNotice" class="notice">Demo credentials: <strong>admin / admin123</strong></div>
          </div>
          <div class="panel pad">
            <div class="eyebrow">What admin can do</div>
            <div class="stack">
              <div class="stat-card"><span>Edit inventory counts</span><strong>Yes</strong></div>
              <div class="stat-card"><span>Add new assets</span><strong>Yes</strong></div>
              <div class="stat-card"><span>Inspect employee issue history</span><strong>Yes</strong></div>
            </div>
          </div>
        </section>
      `,
  });

  bindLogout();

  const authState = getAuth();
  if (authState?.role !== "admin") {
    const form = document.getElementById("adminLoginForm");
    const notice = document.getElementById("adminLoginNotice");
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      try {
        const payload = {
          username: document.getElementById("adminUser").value.trim(),
          password: document.getElementById("adminPass").value,
        };
        const session = await apiFetch("/auth/admin/login", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        setAuth(session);
        notice.className = "notice success";
        notice.textContent = "Admin verified. Reloading dashboard...";
        location.reload();
      } catch (error) {
        notice.className = "notice error";
        notice.textContent = error.message;
      }
    });
    return;
  }

  document.getElementById("refreshAdminBtn")?.addEventListener("click", async () => {
    await loadDashboardData();
    document.getElementById("inventoryTableBody").innerHTML = adminInventoryRows(mergeAssetsAndInventory());
    attachInventoryActions();
  });

  attachInventoryActions();

  document.getElementById("assetForm")?.addEventListener("submit", async (event) => {
    event.preventDefault();
    const notice = document.getElementById("assetFormNotice");
    try {
      const assetPayload = {
        sku: document.getElementById("assetSku").value.trim(),
        name: document.getElementById("assetName").value.trim(),
        category: document.getElementById("assetCategory").value.trim(),
        model_number: document.getElementById("assetModel").value.trim() || null,
        description: document.getElementById("assetDescription").value.trim() || null,
        checkout_limit_days: Number(document.getElementById("assetDays").value || 1),
        is_active: true,
      };
      const asset = await apiFetch("/assets", {
        method: "POST",
        body: JSON.stringify(assetPayload),
      });
      const stock = Number(document.getElementById("assetStock").value || 0);
      if (stock >= 0) {
        await apiFetch("/inventory", {
          method: "POST",
          body: JSON.stringify({
            asset_id: asset.id,
            quantity_total: stock,
            quantity_available: stock,
            quantity_reserved: 0,
            reorder_level: Math.max(1, Math.floor(stock / 4)),
          }),
        });
      }
      notice.className = "notice success";
      notice.textContent = "Asset created and inventory initialized.";
      await loadDashboardData();
      document.getElementById("inventoryTableBody").innerHTML = adminInventoryRows(mergeAssetsAndInventory());
      attachInventoryActions();
      event.target.reset();
    } catch (error) {
      notice.className = "notice error";
      notice.textContent = error.message;
    }
  });
}

function attachInventoryActions() {
  document.querySelectorAll("[data-save-inventory]").forEach((button) => {
    button.addEventListener("click", async () => {
      const inventoryId = button.dataset.saveInventory;
      const assetId = button.dataset.assetId;
      const rowInputs = Array.from(document.querySelectorAll(`input[data-inventory-id="${inventoryId}"]`));
      const payload = {};
      rowInputs.forEach((input) => {
        payload[input.dataset.field] = Number(input.value);
      });

      try {
        await apiFetch(`/inventory/${inventoryId}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
        button.textContent = "Saved";
        button.classList.add("primary");
        await loadDashboardData();
        document.getElementById("inventoryTableBody").innerHTML = adminInventoryRows(mergeAssetsAndInventory());
        attachInventoryActions();
      } catch (error) {
        button.textContent = "Save";
        alert(error.message);
      }
    });
  });
}

async function boot() {
  const page = document.body.dataset.page || "home";
  if (page === "home") {
    try {
      await loadDashboardData();
    } catch {
      // Landing page can still render if API is unavailable.
    }
    landingMarkup();
  } else if (page === "register") {
    await renderRegisterPage();
  } else if (page === "kiosk") {
    await renderKioskPage();
  } else if (page === "admin") {
    await renderAdminPage();
  }
}

boot().catch((error) => {
  app.innerHTML = `<div class="page"><div class="panel pad"><h1>Unable to load VisionAsset</h1><p class="lead">${escapeHtml(error.message)}</p></div></div>`;
});
