// analytics.js - plain browser JS (no imports)

// Use global Chart from Chart.js and global bootstrap from bootstrap.bundle
const bootstrap = window.bootstrap || (window.bootstrap = null);

// Chart.js default configuration
if (window.Chart) {
  Chart.defaults.color = "#a0a0a0";
  Chart.defaults.borderColor = "#2a2a2a";
  Chart.defaults.font.family = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif";
}

// Color palette
const colors = {
  red: "#c41e3a",
  blue: "#3b82f6",
  green: "#10b981",
  yellow: "#f59e0b",
  purple: "#8b5cf6",
  orange: "#f97316",
};

// Helper to safely get 2d context
function getCtxById(id) {
  const el = document.getElementById(id);
  if (!el) return null;
  try {
    return el.getContext && el.getContext("2d");
  } catch (e) {
    return null;
  }
}

// Load Analytics Data
async function loadAnalyticsData() {
  try {
    // Load stats first
    const statsResponse = await fetch('/api/stats')
    const stats = await statsResponse.json()
    
    // Update stat cards with real data
    updateStatCard('statTotalDefects', stats.defects_detected || 0)
    updateStatCard('statTotalInspections', stats.total_inspections || 0)
    
    // Calculate accuracy (simplified - would need more data)
    const accuracy = stats.total_inspections > 0 ? 
      ((stats.total_inspections - stats.defects_detected) / stats.total_inspections * 100).toFixed(1) : 0
    updateStatCard('statDetectionAccuracy', accuracy + '%')
    
    // Update change indicators
    const recentChange = document.getElementById('statTotalDefectsChange')
    if (recentChange) {
      recentChange.textContent = `${stats.recent_defects || 0} this week`
    }
    
    // Load analytics data
    const response = await fetch('/api/analytics')
    const data = await response.json()
    
    // Update trend chart
    if (trendChart && data.trend_data) {
      const labels = data.trend_data.labels || []
      const defects = data.trend_data.defects || []
      const inspections = data.trend_data.inspections || []
      
      if (labels.length > 0) {
        trendChart.data.labels = labels
        trendChart.data.datasets[0].data = defects.length > 0 ? defects : new Array(labels.length).fill(0)
        trendChart.data.datasets[1].data = inspections.length > 0 ? inspections : new Array(labels.length).fill(0)
      } else {
        // No data - show placeholder
        trendChart.data.labels = ['No data available']
        trendChart.data.datasets[0].data = [0]
        trendChart.data.datasets[1].data = [0]
      }
      trendChart.update()
    }
    
    // Update distribution chart (severity)
    if (distributionChart && data.severity_distribution) {
      const severityLabels = Object.keys(data.severity_distribution)
      const severityData = Object.values(data.severity_distribution)
      if (severityLabels.length > 0) {
        distributionChart.data.labels = severityLabels
        distributionChart.data.datasets[0].data = severityData
        distributionChart.update()
      }
    } else if (distributionChart && data.distribution) {
      // Fallback to defect type distribution
      distributionChart.data.labels = data.distribution.labels.length > 0 ? data.distribution.labels : ['No data']
      distributionChart.data.datasets[0].data = data.distribution.data.length > 0 ? data.distribution.data : [0]
      distributionChart.update()
    }
    
    // Update type chart
    if (typeChart && data.defects_by_type) {
      const labels = Object.keys(data.defects_by_type)
      const values = Object.values(data.defects_by_type)
      if (labels.length > 0) {
        typeChart.data.labels = labels
        typeChart.data.datasets[0].data = values
        typeChart.update()
      }
    }
    
    // Load performance metrics
    const perfResponse = await fetch('/api/performance')
    const perf = await perfResponse.json()
    
    // Update performance metrics in HTML
    updatePerformanceMetrics(perf)
    
  } catch (error) {
    console.error('Error loading analytics:', error)
    showToast('Failed to load analytics data', 'danger')
  }
}

function updateStatCard(id, value) {
  const el = document.getElementById(id)
  if (el) {
    el.textContent = typeof value === 'number' ? value.toLocaleString() : value
  }
}

function updatePerformanceMetrics(perf) {
  // Update performance cards if they exist
  const imagesEl = document.querySelector('[data-metric="images"]')
  const fpRateEl = document.querySelector('[data-metric="fp-rate"]')
  const uptimeEl = document.querySelector('[data-metric="uptime"]')
  const avgTimeEl = document.querySelector('[data-metric="avg-time"]')
  
  if (imagesEl) imagesEl.textContent = (perf.total_images_processed || 0).toLocaleString()
  if (fpRateEl) fpRateEl.textContent = (perf.false_positive_rate || 0) + '%'
  if (uptimeEl) uptimeEl.textContent = (perf.system_uptime || 0) + '%'
  if (avgTimeEl) avgTimeEl.textContent = (perf.avg_processing_time || 0) + 's'
}

// Defect Trend Chart
const trendCtx = getCtxById("trendChart");
let trendChart = null;
if (trendCtx && window.Chart) {
  trendChart = new Chart(trendCtx, {
    type: "line",
    data: {
      labels: [],
      datasets: [
        {
          label: "Total Defects",
          data: [],
          borderColor: colors.red,
          backgroundColor: colors.red + "20",
          tension: 0.4,
          fill: true,
        },
        {
          label: "Inspections",
          data: [],
          borderColor: colors.blue,
          backgroundColor: colors.blue + "20",
          tension: 0.4,
          fill: true,
        },
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: true, position: "top" }
      },
      scales: {
        y: {
          beginAtZero: true,
          grid: { color: "#2a2a2a" }
        },
        x: {
          grid: { color: "#2a2a2a" }
        }
      }
    }
  });
}

// Distribution Chart (Doughnut)
const distributionCtx = getCtxById("distributionChart");
let distributionChart = null;
if (distributionCtx && window.Chart) {
  distributionChart = new Chart(distributionCtx, {
    type: "doughnut",
    data: {
      labels: [],
      datasets: [
        {
          data: [],
          backgroundColor: [colors.red, colors.yellow, colors.blue, colors.green, colors.orange, colors.purple],
          borderWidth: 2,
          borderColor: "#1a1a1a"
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: true, position: "bottom" } }
    }
  });
}

// Defects by Type Chart
const typeCtx = getCtxById("typeChart");
let typeChart = null;
if (typeCtx && window.Chart) {
  typeChart = new Chart(typeCtx, {
    type: "bar",
    data: {
      labels: [],
      datasets: [
        {
          label: "Count",
          data: [],
          backgroundColor: [colors.blue, colors.red, colors.yellow, colors.orange, colors.green, colors.purple],
          borderWidth: 0
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        y: { beginAtZero: true, grid: { color: "#2a2a2a" } },
        x: { grid: { display: false } }
      }
    }
  });
}

// Quality Rate Chart
const qualityCtx = getCtxById("qualityChart");
let qualityChart = null;
if (qualityCtx && window.Chart) {
  qualityChart = new Chart(qualityCtx, {
    type: "line",
    data: {
      labels: [],
      datasets: [
        {
          label: "Quality Rate (%)",
          data: [],
          borderColor: colors.green,
          backgroundColor: colors.green + "20",
          tension: 0.4,
          fill: true
        },
        {
          label: "Target (%)",
          data: [],
          borderColor: colors.blue,
          borderDash: [5,5],
          tension: 0,
          fill: false
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: true, position: "top" } },
      scales: {
        y: {
          beginAtZero: false,
          min: 88,
          max: 96,
          grid: { color: "#2a2a2a" }
        },
        x: { grid: { color: "#2a2a2a" } }
      }
    }
  });
}

// Export Modal Functions
function openExportModal() {
  // Set report date
  const now = new Date();
  const reportDateEl = document.getElementById("reportDate");
  if (reportDateEl) {
    reportDateEl.textContent = now.toLocaleDateString("en-US", {
      year: "numeric",
      month: "long",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit"
    });
  }

  if (bootstrap && document.getElementById("exportModal")) {
    const modal = new bootstrap.Modal(document.getElementById("exportModal"));
    modal.show();
  } else {
    // fallback: just open the modal element as visible if bootstrap is not available
    const m = document.getElementById("exportModal");
    if (m) m.style.display = "block";
  }
}

function printReport() {
  const reportContentEl = document.getElementById("reportContent");
  if (!reportContentEl) {
    showToast("No report content to print.", "warning");
    return;
  }
  const printContent = reportContentEl.innerHTML;
  const originalContent = document.body.innerHTML;

  // Create print-friendly version
  document.body.innerHTML = `
    <html>
      <head>
        <title>Defect Detection Report</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
          @media print {
            body { background: white; color: black; }
            .bg-light { background-color: #f0f0f0 !important; }
            .text-secondary { color: #666 !important; }
          }
        </style>
      </head>
      <body>
        <div class="container py-4">
          ${printContent}
        </div>
      </body>
    </html>
  `;

  window.print();

  // Restore original content
  document.body.innerHTML = originalContent;
  window.location.reload();
}

function downloadReport() {
  const reportData = {
    title: "Cable Defect Detection Report",
    date: new Date().toISOString(),
    summary: {
      totalInspections: 24567,
      defectsFound: 1847,
      qualityRate: "92.5%",
      accuracy: "98.5%"
    },
    defectsByType: {
      "Surface Scratch": 687,
      "Pin Hole": 423,
      Cut: 389,
      Crack: 234,
      "Surface Irregularity": 114
    },
    severityDistribution: {
      Critical: 127,
      High: 623,
      Medium: 983,
      Low: 114
    }
  };

  const blob = new Blob([JSON.stringify(reportData, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `defect-report-${new Date().toISOString().split("T")[0]}.json`;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);

  showToast("Report downloaded successfully!", "success");
}

function showToast(message, type) {
  const toast = document.createElement("div");
  toast.className = `alert alert-${type || "info"} position-fixed top-0 end-0 m-3`;
  toast.style.zIndex = "9999";
  toast.textContent = message;

  document.body.appendChild(toast);

  setTimeout(() => {
    toast.remove();
  }, 3000);
}

// Load analytics on page load
document.addEventListener("DOMContentLoaded", () => {
  // Load immediately
  loadAnalyticsData()
  
  // Update performance metrics
  fetch('/api/performance')
    .then(res => res.json())
    .then(perf => {
      updateStatCard('statAvgProcessingTime', (perf.avg_processing_time || 0).toFixed(1) + 's')
      updateStatCard('statCriticalDefects', perf.total_images_processed || 0) // Placeholder
    })
    .catch(err => console.error('Error loading performance:', err))
  
  // Refresh every 5 minutes
  setInterval(loadAnalyticsData, 300000)
})

// Optional: expose functions for button handlers
window.analytics = {
  openExportModal,
  printReport,
  downloadReport,
  showToast,
  loadAnalyticsData
};
