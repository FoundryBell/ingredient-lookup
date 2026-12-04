// Demo search over data/sample_products.csv.
// The full app will read the packaged database / API instead; the search
// and ingredient-splitting behaviour here mirrors lookup.py.

const DATA_URL = "../data/sample_products.csv";

let rows = null;

function parseCsv(text) {
  // Minimal CSV parser: handles quoted fields with embedded commas,
  // quotes and newlines, which label text uses heavily.
  const out = [];
  let row = [], field = "", inQuotes = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (inQuotes) {
      if (ch === '"') {
        if (text[i + 1] === '"') { field += '"'; i++; }
        else inQuotes = false;
      } else field += ch;
    } else if (ch === '"') {
      inQuotes = true;
    } else if (ch === ",") {
      row.push(field); field = "";
    } else if (ch === "\n") {
      row.push(field); field = "";
      out.push(row); row = [];
    } else if (ch !== "\r") {
      field += ch;
    }
  }
  if (field !== "" || row.length) { row.push(field); out.push(row); }
  const header = out.shift();
  return out.filter(r => r.length === header.length)
            .map(r => Object.fromEntries(header.map((h, i) => [h, r[i]])));
}

function splitIngredients(text) {
  const parts = [];
  let depth = 0, current = "";
  for (const ch of text || "") {
    if (ch === "(" || ch === "[") depth++;
    if (ch === ")" || ch === "]") depth = Math.max(0, depth - 1);
    if (ch === "," && depth === 0) {
      parts.push(current.trim()); current = "";
    } else current += ch;
  }
  if (current.trim()) parts.push(current.trim());
  return parts.filter(Boolean);
}

async function load() {
  if (rows) return rows;
  const res = await fetch(DATA_URL);
  rows = parseCsv(await res.text());
  return rows;
}

function render(list, statusEl, resultsEl) {
  resultsEl.innerHTML = "";
  if (!list.length) {
    statusEl.textContent = "No match in the sample data.";
    return;
  }
  statusEl.textContent = list.length === 1 ? "1 product"
    : list.length + " products (showing first 20)";
  for (const r of list.slice(0, 20)) {
    const el = document.createElement("article");
    const title = document.createElement("h2");
    title.textContent = r.product_name.trim() || "(unnamed product)";
    el.appendChild(title);
    const meta = document.createElement("p");
    meta.className = "meta";
    meta.textContent = [r.brand, "UPC " + r.upc, r.source]
      .filter(Boolean).join(" · ");
    el.appendChild(meta);
    const ul = document.createElement("ul");
    for (const part of splitIngredients(r.ingredients)) {
      const li = document.createElement("li");
      li.textContent = part;
      ul.appendChild(li);
    }
    el.appendChild(ul);
    if (r.allergens && r.allergens.trim()) {
      const p = document.createElement("p");
      p.textContent = "Allergens: " + r.allergens;
      el.appendChild(p);
    }
    if (r.may_contain && r.may_contain.trim()) {
      const p = document.createElement("p");
      p.textContent = "May contain: " + r.may_contain;
      el.appendChild(p);
    }
    resultsEl.appendChild(el);
  }
}

document.getElementById("search-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const q = document.getElementById("q").value.trim();
  const statusEl = document.getElementById("status");
  const resultsEl = document.getElementById("results");
  if (!q) return;
  statusEl.textContent = "Searching...";
  const data = await load();
  const digits = q.replace(/\D/g, "");
  let list;
  if (digits.length >= 8) {
    list = data.filter(r =>
      r.upc.replace(/\D/g, "").replace(/^0+/, "") === digits.replace(/^0+/, ""));
  } else {
    list = data.filter(r =>
      (r.product_name || "").toLowerCase().includes(q.toLowerCase()));
  }
  render(list, statusEl, resultsEl);
});
