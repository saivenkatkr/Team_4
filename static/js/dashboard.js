const dashboard = document.querySelector('#dashboard-initial');
const chartsRegion = document.querySelector('#dashboard-charts');
const empty = document.querySelector('#dashboard-empty');
const status = document.querySelector('#dashboard-status');
const form = document.querySelector('#dashboard-filters form');
const charts = new Map();
const sentiments = ['positive', 'negative', 'mixed'];
const colours = ['#28775a', '#b74a3d', '#a96a18'];
let pendingRequest;

function seriesFor(data, key) {
  if (key === 'sentiment') {
    return {
      type: 'doughnut',
      labels: ['Positive', 'Negative', 'Mixed'],
      datasets: [{ label: 'Feedback', data: sentiments.map(label => data.sentiment[label]), backgroundColor: colours }],
    };
  }
  if (key === 'rating') {
    const labels = ['1', '2', '3', '4', '5'];
    return {
      type: 'bar', labels,
      datasets: [{ label: 'Feedback', data: labels.map(label => data.rating[label]), backgroundColor: '#28775a' }],
    };
  }

  const field = key === 'monthly' ? 'month' : key;
  return {
    type: 'bar', stacked: true,
    labels: data[key].map(item => item[field]),
    datasets: sentiments.map((label, index) => ({
      label: label[0].toUpperCase() + label.slice(1),
      data: data[key].map(item => item[label]),
      backgroundColor: colours[index],
    })),
  };
}

function drawTable(table, series) {
  const header = document.createElement('thead');
  const headRow = header.insertRow();
  for (const label of ['Group', ...series.datasets.map(dataset => dataset.label)]) {
    const cell = document.createElement('th');
    cell.scope = 'col';
    cell.textContent = label;
    headRow.append(cell);
  }

  const body = document.createElement('tbody');
  series.labels.forEach((label, index) => {
    const row = body.insertRow();
    for (const value of [label, ...series.datasets.map(dataset => dataset.data[index])]) {
      row.insertCell().textContent = String(value);
    }
  });
  table.replaceChildren(header, body);
}

function render(data, hasFilters) {
  document.querySelectorAll('[data-count]').forEach(cell => {
    cell.textContent = data.counts[cell.dataset.count];
  });
  for (const chart of charts.values()) chart.destroy();
  charts.clear();

  chartsRegion.hidden = data.n === 0;
  empty.hidden = data.n !== 0;
  if (data.n === 0) {
    if (hasFilters) {
      empty.textContent = 'No analysed feedback matches these filters.';
    } else {
      const link = document.createElement('a');
      link.href = '/upload';
      link.textContent = 'Upload page';
      empty.replaceChildren('Run analysis on the ', link, ' first.');
    }
    status.textContent = '';
    return;
  }

  const canDrawCharts = typeof window.Chart === 'function';
  for (const panel of chartsRegion.querySelectorAll('[data-chart]')) {
    const key = panel.dataset.chart;
    const series = seriesFor(data, key);
    drawTable(panel.querySelector('table'), series);
    panel.querySelector('.dashboard-canvas').hidden = !canDrawCharts;
    if (!canDrawCharts) {
      panel.querySelector('details').open = true;
      continue;
    }
    const options = { responsive: true, maintainAspectRatio: false, animation: false };
    if (series.type === 'bar') {
      options.scales = {
        x: { stacked: Boolean(series.stacked) },
        y: { stacked: Boolean(series.stacked), beginAtZero: true, ticks: { precision: 0 } },
      };
    }
    charts.set(key, new window.Chart(panel.querySelector('canvas'), {
      type: series.type, data: { labels: series.labels, datasets: series.datasets }, options,
    }));
  }
  const coverage = `Charts cover ${data.n} analysed feedback rows.`;
  status.textContent = canDrawCharts ? coverage : `${coverage} Chart graphics are unavailable. The tables show the same counts.`;
}

async function applyFilters() {
  const params = new URLSearchParams();
  for (const [name, value] of new FormData(form)) {
    const text = String(value).trim();
    if (text) params.append(name, text);
  }

  pendingRequest?.abort();
  const controller = new AbortController();
  pendingRequest = controller;
  status.textContent = 'Updating dashboard…';
  try {
    const response = await fetch(`/api/stats?${params}`, { signal: controller.signal });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();
    if (controller.signal.aborted) return;
    history.replaceState(null, '', params.size ? `/?${params}` : '/');
    render(data, params.size > 0);
  } catch (error) {
    if (!controller.signal.aborted) status.textContent = 'Unable to update the dashboard. Try applying the filters again.';
  }
}

render(JSON.parse(dashboard.textContent), new URLSearchParams(location.search).size > 0);
if (form) {
  form.addEventListener('submit', event => {
    event.preventDefault();
    applyFilters();
  });
  form.addEventListener('change', event => {
    if (event.target.matches('select, input[type="checkbox"]')) applyFilters();
  });
}
