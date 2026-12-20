const API_BASE = "http://127.0.0.1:8000";

const apiStatusEl = document.getElementById("api-status");
const alertForm = document.getElementById("alert-form");
const productUrlInput = document.getElementById("product-url");
const targetPriceInput = document.getElementById("target-price");
const submitBtn = document.getElementById("submit-btn");
const formMessage = document.getElementById("form-message");
const activeOnlyCheckbox = document.getElementById("active-only");
const refreshBtn = document.getElementById("refresh-btn");
const alertsListEl = document.getElementById("alerts-list");

async function checkApiHealth() {
  try {
    const res = await fetch(`${API_BASE}/`);
    if (!res.ok) throw new Error("API error");
    apiStatusEl.textContent = "API Online";
    apiStatusEl.className = "status-pill online";
  } catch {
    apiStatusEl.textContent = "API Offline";
    apiStatusEl.className = "status-pill offline";
  }
}

function formatPrice(value) {
  if (value === null || value === undefined) return "N/A";
  return Number(value).toFixed(2);
}

async function loadAlerts() {
  const activeOnly = activeOnlyCheckbox.checked;
  alertsListEl.innerHTML = '<p class="empty">Loading trackers...</p>';

  try {
    const res = await fetch(`${API_BASE}/alerts?active_only=${activeOnly}`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const alerts = await res.json();

    if (alerts.length === 0) {
      alertsListEl.innerHTML = '<p class="empty">No trackers found.</p>';
      return;
    }

    alertsListEl.innerHTML = alerts
      .map(
        (alert) => `
        <div class="alert-item">
          <div class="alert-info">
            <div class="alert-title">${escapeHtml(alert.product_name)}</div>
            <a class="alert-url" href="${escapeHtml(alert.product_url)}" target="_blank" rel="noopener noreferrer">
              ${escapeHtml(alert.product_url)}
            </a>
          </div>
          <div class="alert-prices">
            <div class="price-box">
              <span class="price-label">Current</span>
              <span class="price-value">${formatPrice(alert.current_price)}</span>
            </div>
            <div class="price-box">
              <span class="price-label">Target</span>
              <span class="price-value">${formatPrice(alert.target_price)}</span>
            </div>
            <span class="badge ${alert.is_triggered ? "triggered" : "active"}">
              ${alert.is_triggered ? "Triggered" : "Active"}
            </span>
          </div>
        </div>
      `
      )
      .join("");
  } catch (err) {
    alertsListEl.innerHTML = `<p class="empty">Failed to load trackers: ${escapeHtml(err.message)}</p>`;
  }
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = String(str);
  return div.innerHTML;
}

alertForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  formMessage.textContent = "";
  formMessage.className = "message";
  submitBtn.disabled = true;
  submitBtn.textContent = "Adding...";

  try {
    const res = await fetch(`${API_BASE}/alerts`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        product_url: productUrlInput.value.trim(),
        target_price: parseFloat(targetPriceInput.value),
      }),
    });

    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.detail || `HTTP ${res.status}`);
    }

    formMessage.textContent = `Tracker added for "${data.product_name}"!`;
    formMessage.className = "message success";
    alertForm.reset();
    await loadAlerts();
  } catch (err) {
    formMessage.textContent = `Error: ${err.message}`;
    formMessage.className = "message error";
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Track Price";
  }
});

activeOnlyCheckbox.addEventListener("change", loadAlerts);
refreshBtn.addEventListener("click", loadAlerts);

checkApiHealth();
loadAlerts();
