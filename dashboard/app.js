// Firebase config
const firebaseConfig = {
    apiKey: "AIzaSyAdAk4YfxGwR4uiZF_VRJ9hDEsRKgLcKrM",
    authDomain: "visionguard-13914.firebaseapp.com",
    databaseURL: "https://visionguard-13914-default-rtdb.firebaseio.com",
    projectId: "visionguard-13914",
    storageBucket: "visionguard-13914.firebasestorage.app",
    messagingSenderId: "713910286070",
    appId: "1:713910286070:web:8520347b772ad1019c5ed7"
};

firebase.initializeApp(firebaseConfig);
const db = firebase.database();

// Charts
const barCtx = document.getElementById('barChart').getContext('2d');
const pieCtx = document.getElementById('pieChart').getContext('2d');
const violationCtx = document.getElementById('violationChart').getContext('2d');

const barChart = new Chart(barCtx, {
    type: 'bar',
    data: {
        labels: [],
        datasets: [
            {
                label: 'PASS',
                data: [],
                backgroundColor: '#00ff8855',
                borderColor: '#00ff88',
                borderWidth: 1,
                borderRadius: 4
            },
            {
                label: 'FAIL',
                data: [],
                backgroundColor: '#ff444455',
                borderColor: '#ff4444',
                borderWidth: 1,
                borderRadius: 4
            }
        ]
    },
    options: {
        responsive: true,
        plugins: { legend: { labels: { color: '#555' } } },
        scales: {
            x: { ticks: { color: '#444' }, grid: { color: '#111' } },
            y: { ticks: { color: '#444' }, grid: { color: '#111' } }
        }
    }
});

const pieChart = new Chart(pieCtx, {
    type: 'doughnut',
    data: {
        labels: ['Compliant', 'Violations'],
        datasets: [{
            data: [0, 0],
            backgroundColor: ['#00ff8888', '#ff444488'],
            borderColor: ['#00ff88', '#ff4444'],
            borderWidth: 2
        }]
    },
    options: {
        responsive: true,
        cutout: '65%',
        plugins: { legend: { display: false } }
    }
});

const violationChart = new Chart(violationCtx, {
    type: 'bar',
    data: {
        labels: ['No Helmet', 'No Vest', 'No Helmet & No Vest'],
        datasets: [{
            label: 'Count',
            data: [0, 0, 0],
            backgroundColor: ['#ff444466', '#ffaa0066', '#ff000066'],
            borderColor: ['#ff4444', '#ffaa00', '#ff0000'],
            borderWidth: 1,
            borderRadius: 4
        }]
    },
    options: {
        responsive: true,
        plugins: { legend: { display: false } },
        scales: {
            x: { ticks: { color: '#444' }, grid: { color: '#111' } },
            y: { ticks: { color: '#444' }, grid: { color: '#111' } }
        }
    }
});

const trendCtx = document.getElementById('trendChart').getContext('2d');
const trendChart = new Chart(trendCtx, {
    type: 'line',
    data: {
        labels: [],
        datasets: [
            {
                label: 'PASS Events',
                data: [],
                borderColor: '#00ff88',
                backgroundColor: '#00ff8833',
                borderWidth: 2,
                fill: true,
                tension: 0.4
            },
            {
                label: 'FAIL Events',
                data: [],
                borderColor: '#ff4444',
                backgroundColor: '#ff444433',
                borderWidth: 2,
                fill: true,
                tension: 0.4
            }
        ]
    },
    options: {
        responsive: true,
        plugins: { legend: { labels: { color: '#555' } } },
        scales: {
            x: { ticks: { color: '#444' }, grid: { color: '#111' } },
            y: { ticks: { color: '#444' }, grid: { color: '#111' } }
        }
    }
});

// Clock
function updateClock() {
    document.getElementById('current-time').textContent =
        new Date().toLocaleString();
}
setInterval(updateClock, 1000);
updateClock();

// Navigation
function showPage(page) {
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    document.getElementById('page-' + page).classList.add('active');
    document.getElementById('page-title').textContent =
        page.charAt(0).toUpperCase() + page.slice(1);
    event.target.classList.add('active');
}

// Manual gate control
function manualGate(command) {
    db.ref('manual_command').set({
        command: command,
        timestamp: new Date().toLocaleString()
    });
    alert(command === 'PASS' ? '🟢 Gate Open command sent' : '🔴 Gate Close command sent');
}

// Violation counts
const violationCounts = {
    'No Helmet': 0,
    'No Safety Vest': 0,
    'No Helmet and No Vest': 0
};

// Listen to stats
db.ref('stats').on('value', (snap) => {
    const data = snap.val();
    if (!data) return;

    document.getElementById('conn-dot').classList.add('connected');
    document.getElementById('conn-text').textContent = 'Connected';
    document.getElementById('last-updated').textContent =
        'Last updated: ' + data.last_updated;

    const rate = data.compliance_rate || 0;
    const rateEl = document.getElementById('compliance-rate');
    rateEl.textContent = rate + '%';
    rateEl.style.color = rate >= 80 ? '#00ff88' : rate >= 60 ? '#ffaa00' : '#ff4444';

    document.getElementById('total-scanned').textContent = data.total_scanned || 0;
    document.getElementById('total-violations').textContent = data.total_violations || 0;

    const passed = (data.total_scanned || 0) - (data.total_violations || 0);
    document.getElementById('total-passed').textContent = passed;
    document.getElementById('total-failed').textContent = data.total_violations || 0;

    const gateOpen = data.gate_status === 'OPEN';
    const gateEl = document.getElementById('gate-status');
    const gateBigEl = document.getElementById('gate-status-big');
    gateEl.textContent = gateOpen ? '🟢 OPEN' : '🔴 CLOSED';
    gateEl.style.color = gateOpen ? '#00ff88' : '#ff4444';
    gateBigEl.textContent = gateOpen ? '🟢 OPEN' : '🔴 CLOSED';
    gateBigEl.style.color = gateOpen ? '#00ff88' : '#ff4444';

    pieChart.data.datasets[0].data = [passed, data.total_violations || 0];
    pieChart.update();
});

// Listen to events
db.ref('events').on('value', (snap) => {
    const data = snap.val();
    if (!data) return;

    const events = Object.values(data).reverse();
    const recent = events.slice(0, 10);

    // Update recent events table
    const tbody = document.getElementById('events-tbody');
    tbody.innerHTML = recent.map(e => `
    <tr>
      <td>${e.timestamp || '—'}</td>
      <td>
        <span class="badge ${e.result === 'PASS' ? 'badge-pass' : 'badge-fail'}">
          ${e.result || '—'}
        </span>
      </td>
      <td>${e.violation_type || '—'}</td>
      <td>${e.confidence ? (e.confidence * 100).toFixed(0) + '%' : '—'}</td>
    </tr>
  `).join('');

    // Update all events table
    const allTbody = document.getElementById('all-events-tbody');
    allTbody.innerHTML = events.map(e => `
    <tr>
      <td>${e.timestamp || '—'}</td>
      <td>
        <span class="badge ${e.result === 'PASS' ? 'badge-pass' : 'badge-fail'}">
          ${e.result || '—'}
        </span>
      </td>
      <td>${e.violation_type || '—'}</td>
      <td>${e.confidence ? (e.confidence * 100).toFixed(0) + '%' : '—'}</td>
    </tr>
  `).join('');

    // Bar chart
    const last10 = recent.slice(0, 10).reverse();
    barChart.data.labels = last10.map((e, i) => '#' + (i + 1));
    barChart.data.datasets[0].data = last10.map(e => e.result === 'PASS' ? 1 : 0);
    barChart.data.datasets[1].data = last10.map(e => e.result === 'FAIL' ? 1 : 0);
    barChart.update();

    // Violation breakdown
    const violations = events.filter(e => e.result === 'FAIL');
    violationCounts['No Helmet'] = violations.filter(
        e => e.violation_type === 'No Helmet').length;
    violationCounts['No Safety Vest'] = violations.filter(
        e => e.violation_type === 'No Safety Vest').length;
    violationCounts['No Helmet and No Vest'] = violations.filter(
        e => e.violation_type === 'No Helmet and No Vest').length;

    violationChart.data.datasets[0].data = Object.values(violationCounts);
    violationChart.update();

    // Trend chart (hourly breakdown)
    const hourlyData = {};
    events.slice(0, 24).forEach(e => {
        const hour = new Date(e.timestamp).getHours() + ':00';
        if (!hourlyData[hour]) hourlyData[hour] = { pass: 0, fail: 0 };
        if (e.result === 'PASS') hourlyData[hour].pass++;
        else if (e.result === 'FAIL') hourlyData[hour].fail++;
    });

    const hourlyLabels = Object.keys(hourlyData);
    const passData = Object.values(hourlyData).map(h => h.pass);
    const failData = Object.values(hourlyData).map(h => h.fail);

    trendChart.data.labels = hourlyLabels;
    trendChart.data.datasets[0].data = passData;
    trendChart.data.datasets[1].data = failData;
    trendChart.update();

    // Most common violation
    const most = Object.entries(violationCounts).sort((a, b) => b[1] - a[1])[0];
    document.getElementById('common-violation').textContent =
        most[1] > 0 ? most[0] : 'None yet';
});