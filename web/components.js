export const $ = (selector, root = document) => root.querySelector(selector);
export const esc = value => String(value ?? '—').replace(/[&<>"']/g, c =>
  ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c])
);
const decimals = new Map();
export function num(value, digits = 2) {
  if (!Number.isFinite(value)) return 'Unavailable';
  if (!decimals.has(digits)) {
    decimals.set(digits, new Intl.NumberFormat('en-US', {
      minimumFractionDigits: digits, maximumFractionDigits: digits
    }));
  }
  return decimals.get(digits).format(Math.abs(value) < 0.5 * 10 ** -digits ? 0 : value);
}
export const pct = (value, digits = 1) => Number.isFinite(value) ? num(value * 100, digits) + '%' : 'Unavailable';
export const pp = value => num(value * 100, 2) + ' pp';
export const dateLabel = value => value ? new Intl.DateTimeFormat('en-US', {
  dateStyle: 'medium', timeZone: 'UTC'
}).format(new Date(value + 'T00:00:00Z')) : 'Unavailable';
export const plans = {
  'Striking priority': { label: 'Striking', id: 'striking' },
  'Grappling priority': { label: 'Grappling', id: 'grappling' },
  'Balanced priority': { label: 'Balanced', id: 'balanced' }
};
export const planName = key => plans[key]?.label ?? key;
export function table(headers, rows, description) {
  return `<div class="table-wrap" tabindex="0" role="region" aria-label="${esc(description)}"><table>
    <thead><tr>${headers.map(header => `<th scope="col">${esc(header)}</th>`).join('')}</tr></thead>
    <tbody>${rows.map(row => `<tr>${row.map((value, i) => i
      ? `<td>${esc(value)}</td>` : `<th scope="row">${esc(value)}</th>`).join('')}</tr>`).join('')}</tbody>
  </table></div>`;
}
export function details(title, body) {
  return `<details class="disclosure"><summary>${title}</summary><div class="disclosure-body">${body}</div></details>`;
}
export function heading(title, copy, brief = '') {
  return `<div class="page-heading"><div><h1 id="page-title" tabindex="-1">${title}</h1>
    ${copy ? `<p>${copy}</p>` : ''}</div>${brief}</div>`;
}
export function icon(name) {
  const path = {
    next: '<path d="M4 8h8m-3.5-3.5L12 8l-3.5 3.5"/>',
    download: '<path d="M8 2.5v7m-3-3 3 3 3-3M3 10v3.5h10V10"/>',
    swap: '<path d="M2.5 5h10.5m-3-3 3 3-3 3M13.5 11H3m3-3-3 3 3 3"/>'
  }[name];
  return `<svg class="ui-icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">${path}</svg>`;
}
export function action(label, type, secondary = false) {
  return `<button class="button ${secondary ? 'secondary' : 'primary'}" type="button" data-action="${type}">${label}${secondary ? '' : icon('next')}</button>`;
}
