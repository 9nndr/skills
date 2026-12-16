const tableBody = document.querySelector('#stations');
const rows = [...tableBody.rows];
const search = document.querySelector('#station-search');
const status = document.querySelector('#table-status');
const sort = document.querySelector('#sort-hours');
const hours = document.querySelector('#hours');
let direction = 0;

function update() {
  const query = search.value.trim().toLowerCase();
  let matches = 0;
  for (const row of rows) {
    row.hidden = !row.cells[0].textContent.toLowerCase().includes(query);
    if (!row.hidden) matches++;
  }
  const count = matches === 1 ? '1 station shown.' : `${matches} stations shown.`;
  const order = direction === 1 ? ' Shortest turnaround first.' : direction === -1 ? ' Longest turnaround first.' : '';
  status.textContent = matches ? count + order : 'No stations match. Clear the filter to see all stations.';
}

search.addEventListener('input', update);
document.querySelector('#clear-filter').addEventListener('click', () => {
  search.value = '';
  search.focus();
  update();
});
sort.addEventListener('click', () => {
  direction = direction === 1 ? -1 : 1;
  rows.sort((one, two) => direction * (Number(one.dataset.hours) - Number(two.dataset.hours)));
  tableBody.append(...rows);
  hours.setAttribute('aria-sort', direction === 1 ? 'ascending' : 'descending');
  update();
});
document.querySelector('#filters').hidden = false;
document.querySelector('#hours-label').hidden = true;
sort.hidden = false;
