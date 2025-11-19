function abrirPopup(id) {
  document.getElementById(id).style.display = "flex";
}

function cerrarPopup(id) {
  document.getElementById(id).style.display = "none";
}

(function () {
  const input = document.getElementById('filtroInput');
  const tbody = document.querySelector('#tablaOT tbody');
  if (!input || !tbody) return;

  const norm = s => (s || '').toString()
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '');

  input.addEventListener('input', () => {
    const q = norm(input.value);
    for (const row of tbody.rows) {
      const isEmptyRow = row.querySelector('td[colspan]');
      if (isEmptyRow) { row.style.display = q ? 'none' : ''; continue; }
      const equipo  = norm(row.cells[1]?.textContent);
      const patente = norm(row.cells[2]?.textContent);
      const cliente = norm(row.cells[3]?.textContent);
      row.style.display = (equipo.includes(q) || patente.includes(q) || cliente.includes(q)) ? '' : 'none';
    }
  });
})();
