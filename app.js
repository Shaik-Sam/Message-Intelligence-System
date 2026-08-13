const searchInput = document.getElementById('search');
const categorySelect = document.getElementById('category-select');
const explorerBody = document.getElementById('explorer-body');

function renderRows(rows) {
  explorerBody.innerHTML = '';
  rows.forEach((row) => {
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td class="mono">${row.message_id}</td>
      <td class="mono">${row.timestamp}</td>
      <td>${row.sender}</td>
      <td>${row.text}</td>
      <td><span class="chip cat-${row.category}">${row.category.replace('_', ' ')}</span></td>
      <td class="mono">${row.confidence.toFixed(2)}</td>
    `;
    explorerBody.appendChild(tr);
  });
}

async function loadRows() {
  const params = new URLSearchParams();
  if (searchInput.value) params.set('q', searchInput.value);
  if (categorySelect.value) params.set('category', categorySelect.value);
  const response = await fetch(`/api/messages?${params.toString()}`);
  const rows = await response.json();
  renderRows(rows);
}

let debounceTimer;
searchInput.addEventListener('input', () => {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(loadRows, 200);
});
categorySelect.addEventListener('change', loadRows);

loadRows();
