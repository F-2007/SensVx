// Reports JavaScript

const bootstrap = window.bootstrap

// Set default dates
document.addEventListener("DOMContentLoaded", () => {
  const today = new Date()
  const endDate = today.toISOString().split("T")[0]
  const startDate = new Date(today.setDate(today.getDate() - 7)).toISOString().split("T")[0]

  document.getElementById("startDate").value = startDate
  document.getElementById("endDate").value = endDate
  
  // Load existing reports
  loadReports()
})

// Load Reports
async function loadReports() {
  const tableBody = document.getElementById("reportsTable")
  if (!tableBody) {
    console.error('Reports table not found')
    return
  }
  
  // Show loading state
  tableBody.innerHTML = `
    <tr>
      <td colspan="7" class="text-center py-4">
        <div class="spinner-border text-primary" role="status">
          <span class="visually-hidden">Loading...</span>
        </div>
        <p class="text-muted mt-2">Loading reports...</p>
      </td>
    </tr>
  `
  
  try {
    const response = await fetch('/api/reports')
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }
    
    const data = await response.json()
    
    if (data.reports && data.reports.length > 0) {
      tableBody.innerHTML = data.reports.map(report => {
        const statusClass = report.status === 'completed' ? 'success' : 
                           report.status === 'generating' ? 'warning' : 'danger'
        const statusText = report.status || 'unknown'
        return `
          <tr>
            <td><strong>${report.report_id || 'N/A'}</strong></td>
            <td>${formatReportType(report.report_type)}</td>
            <td>${formatDateRange(report.start_date, report.end_date)}</td>
            <td>${report.created_at ? new Date(report.created_at).toLocaleString() : 'N/A'}</td>
            <td>${report.total_defects || 0}</td>
            <td><span class="badge bg-${statusClass}">${statusText}</span></td>
            <td>
              <button class="btn btn-sm btn-secondary" onclick="viewReport('${report.report_id}')">
                <i class="bi bi-eye"></i>
              </button>
              <button class="btn btn-sm btn-secondary" onclick="downloadReport('${report.report_id}')">
                <i class="bi bi-download"></i>
              </button>
              <button class="btn btn-sm btn-secondary" onclick="printReport('${report.report_id}')">
                <i class="bi bi-printer"></i>
              </button>
            </td>
          </tr>
        `
      }).join('')
    } else {
      tableBody.innerHTML = `
        <tr>
          <td colspan="7" class="text-center py-4">
            <i class="bi bi-inbox" style="font-size: 3rem; color: #6b7280;"></i>
            <p class="text-muted mt-2">No reports generated yet. Create your first report above.</p>
          </td>
        </tr>
      `
    }
  } catch (error) {
    console.error('Error loading reports:', error)
    tableBody.innerHTML = `
      <tr>
        <td colspan="7" class="text-center py-4">
          <div class="alert alert-danger">
            <i class="bi bi-exclamation-triangle"></i>
            Error loading reports: ${error.message}
            <br><small>Please check your connection and try again.</small>
          </div>
        </td>
      </tr>
    `
  }
}

// Handle report form submission
document.getElementById("reportForm").addEventListener("submit", async (e) => {
  e.preventDefault()

  const reportType = document.getElementById("reportType").value
  const startDate = document.getElementById("startDate").value
  const endDate = document.getElementById("endDate").value

  await generateReport(reportType, startDate, endDate)
})

async function generateReport(type, startDate, endDate) {
  // Show loading state
  showToast("Generating report...", "info")

  try {
    const response = await fetch('/api/reports/generate', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        type: type,
        start_date: startDate,
        end_date: endDate
      })
    })

    const data = await response.json()

    if (data.success) {
      showToast("Report generated successfully!", "success")
      // Reload reports list
      await loadReports()
    } else {
      showToast(data.error || "Failed to generate report", "danger")
    }
  } catch (error) {
    console.error('Error generating report:', error)
    showToast("Error generating report: " + error.message, "danger")
  }
}

function formatReportType(type) {
  const types = {
    daily: "Daily Summary",
    weekly: "Weekly Analysis",
    monthly: "Monthly Overview",
    custom: "Custom Range",
  }
  return types[type] || type
}

function formatDateRange(start, end) {
  const startDate = new Date(start)
  const endDate = new Date(end)

  if (start === end) {
    return startDate.toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" })
  }

  return `${startDate.toLocaleDateString("en-US", { month: "short", day: "numeric" })} - ${endDate.toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" })}`
}

async function viewReport(reportId) {
  const modal = new bootstrap.Modal(document.getElementById("viewReportModal"))
  const content = document.getElementById("reportViewContent")
  
  // Load report data from API
  try {
    const response = await fetch(`/api/reports/${reportId}`)
    const report = await response.json()
    
    // Parse summary data
    const summary = report.summary_data ? JSON.parse(report.summary_data) : {}
    const defectsByType = report.defects_by_type ? JSON.parse(report.defects_by_type) : {}

    // Generate report content
    const totalDefects = report.total_defects || 0
    const totalInspections = report.total_inspections || 0
    const qualityRate = summary.quality_rate || 0
    
    const defectsTableRows = Object.entries(defectsByType).map(([type, count]) => {
      const percentage = totalDefects > 0 ? ((count / totalDefects) * 100).toFixed(1) : 0
      return `
        <tr>
          <td>${type}</td>
          <td>${count}</td>
          <td>${percentage}%</td>
          <td><span class="badge badge-medium">Detected</span></td>
        </tr>
      `
    }).join('')
    
    content.innerHTML = `
    <div class="text-center mb-4">
      <img src="/images/elswady.png" alt="Elsewedy Cables" style="max-width: 200px; margin-bottom: 1rem;">
      <h2>Cable Defect Detection Report</h2>
      <p class="text-secondary">Report ID: ${reportId}</p>
      <p class="text-secondary">Generated on ${new Date(report.generated_at || report.created_at).toLocaleString()}</p>
    </div>

    <div class="mb-4">
      <h4 class="mb-3">Executive Summary</h4>
      <div class="row g-3">
        <div class="col-md-3">
          <div class="p-3 bg-light rounded text-center border-1 shadow-sm">
            <div class="text-secondary small mb-1">Total Inspections</div>
            <div class="h4 mb-0">${totalInspections}</div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="p-3 bg-light rounded text-center border-1 shadow-sm">
            <div class="text-secondary small mb-1">Defects Found</div>
            <div class="h4 mb-0">${totalDefects}</div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="p-3 bg-light rounded text-center border-1 shadow-sm">
            <div class="text-secondary small mb-1">Quality Rate</div>
            <div class="h4 mb-0">${qualityRate}%</div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="p-3 bg-light rounded text-center border-1 shadow-sm">
            <div class="text-secondary small mb-1">Date Range</div>
            <div class="h6 mb-0">${formatDateRange(report.start_date, report.end_date)}</div>
          </div>
        </div>
      </div>
    </div>

    <div class="mb-4">
      <h4 class="mb-3">Defect Breakdown by Type</h4>
      <table class="table table-bordered">
        <thead>
          <tr>
            <th>Defect Type</th>
            <th>Count</th>
            <th>Percentage</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          ${defectsTableRows || '<tr><td colspan="4" class="text-center">No defects found</td></tr>'}
        </tbody>
      </table>
    </div>

    <div class="mb-4">
      <h4 class="mb-3">Recommendations</h4>
      <ul class="list-unstyled">
        <li class="mb-2">
          <i class="bi bi-check-circle text-success me-2"></i>
          Continue monitoring defects based on detected patterns
        </li>
        <li class="mb-2">
          <i class="bi bi-check-circle text-success me-2"></i>
          Review production processes for areas with high defect rates
        </li>
        <li class="mb-2">
          <i class="bi bi-check-circle text-success me-2"></i>
          Maintain regular calibration of detection system
        </li>
      </ul>
    </div>
  `
  } catch (error) {
    console.error('Error loading report:', error)
    content.innerHTML = `<div class="alert alert-danger">Error loading report: ${error.message}</div>`
  }

  modal.show()
}

function downloadReport(reportId) {
  showToast(`Downloading report ${reportId}...`, "info")

  // Simulate download
  setTimeout(() => {
    const reportData = {
      reportId: reportId,
      generatedDate: new Date().toISOString(),
      summary: {
        totalInspections: Math.floor(Math.random() * 5000) + 1000,
        defectsFound: Math.floor(Math.random() * 500) + 50,
        qualityRate: (Math.random() * 5 + 90).toFixed(1) + "%",
        accuracy: (Math.random() * 2 + 97).toFixed(1) + "%",
      },
    }

    const blob = new Blob([JSON.stringify(reportData, null, 2)], { type: "application/json" })
    const url = URL.createObjectURL(blob)
    const link = document.createElement("a")
    link.href = url
    link.download = `${reportId}.json`
    link.click()
    URL.revokeObjectURL(url)

    showToast("Report downloaded successfully!", "success")
  }, 1000)
}

function printReport(reportId) {
  showToast(`Preparing report ${reportId} for printing...`, "info")

  // Open view modal first, then print
  viewReport(reportId)

  setTimeout(() => {
    printCurrentReport()
  }, 500)
}

function printCurrentReport() {
  const printContent = document.getElementById("reportViewContent").innerHTML

  const printWindow = window.open("", "", "width=800,height=600")
  printWindow.document.write(`
    <html>
      <head>
        <title>Print Report</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link rel="stylesheet" href="/assets/css/style.css">
        <style>
          @media print {
            body { background: white; color: black; }
            .bg-secondary { background-color: #f0f0f0 !important; }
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
  `)
  printWindow.document.close()
  printWindow.print()
}

function downloadCurrentReport() {
  const reportContent = document.getElementById("reportViewContent").innerText

  const blob = new Blob([reportContent], { type: "text/plain" })
  const url = URL.createObjectURL(blob)
  const link = document.createElement("a")
  link.href = url
  link.download = `report-${new Date().toISOString().split("T")[0]}.txt`
  link.click()
  URL.revokeObjectURL(url)

  showToast("Report downloaded successfully!", "success")
}

async function refreshReports() {
  showToast("Refreshing reports...", "info")
  await loadReports()
  showToast("Reports refreshed!", "success")
}

function showToast(message, type) {
  const toast = document.createElement("div")
  toast.className = `alert alert-${type} position-fixed top-0 end-0 m-3`
  toast.style.zIndex = "9999"
  toast.textContent = message

  document.body.appendChild(toast)

  setTimeout(() => {
    toast.remove()
  }, 3000)
}
