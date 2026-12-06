(() => {
  const form = document.getElementById("order-form");
  const items = JSON.parse(form.dataset.items);
  const initialLines = JSON.parse(form.dataset.lines);
  const currency = form.dataset.currency;
  const container = document.getElementById("lines");
  const totalLabel = document.getElementById("order-total");
  const priceById = Object.fromEntries(items.map((item) => [item.ItemID, Number(item.Price)]));

  const money = (value) =>
    `${currency} ${value.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

  const escapeHtml = (text) =>
    text.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

  const optionsHtml = () => {
    const groups = {};
    items.forEach((item) => (groups[item.CategoryName] ||= []).push(item));
    return Object.entries(groups)
      .map(([category, list]) => {
        const options = list
          .map((item) => `<option value="${item.ItemID}">${escapeHtml(item.ItemName)} · ${money(Number(item.Price))}</option>`)
          .join("");
        return `<optgroup label="${escapeHtml(category)}">${options}</optgroup>`;
      })
      .join("");
  };

  const refreshTotals = () => {
    let total = 0;
    container.querySelectorAll(".line").forEach((row) => {
      const price = priceById[row.querySelector("select").value] || 0;
      const quantity = parseInt(row.querySelector("input").value, 10) || 0;
      row.querySelector(".line-total").textContent = money(price * quantity);
      total += price * quantity;
    });
    totalLabel.textContent = money(total);
  };

  const addLine = (itemId = "", quantity = 1) => {
    const row = document.createElement("div");
    row.className = "line";
    row.innerHTML = `
      <select name="item_id" required><option value="">Select item…</option>${optionsHtml()}</select>
      <input name="quantity" type="number" min="1" step="1" value="${quantity}" required>
      <span class="line-total num"></span>
      <button type="button" class="btn btn-ghost btn-sm" aria-label="Remove item">Remove</button>`;
    row.querySelector("select").value = itemId;
    row.querySelector("button").addEventListener("click", () => {
      row.remove();
      if (!container.children.length) addLine();
      refreshTotals();
    });
    row.addEventListener("input", refreshTotals);
    container.appendChild(row);
    refreshTotals();
  };

  document.getElementById("add-line").addEventListener("click", () => addLine());
  if (initialLines.length) {
    initialLines.forEach((line) => addLine(line.ItemID, line.Quantity));
  } else {
    addLine();
  }
})();
