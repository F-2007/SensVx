// Dashboard JavaScript

// Import Bootstrap
const bootstrap = window.bootstrap

let isLiveMode = false
let stream = null
let detectionInterval = null
let currentFrame = null
const savedImages = []
let lastDetectionTime = 0
const DETECTION_INTERVAL = 1000 // Process frame every 1 second

// Video and canvas elements
const videoElement = document.getElementById("cameraFeed")
const canvas = document.getElementById("canvas")
const ctx = canvas.getContext("2d")

// Annotation mode variables
let isAnnotationMode = false
let annotationCanvas = null
let annotationCtx = null
let boundingBoxes = []
let selectedBoxIndex = -1
let isDrawing = false
let startX = 0
let startY = 0
let currentBox = null
let currentImageElement = null
let currentImageWidth = 0
let currentImageHeight = 0

// Import Image
function importImage() {
  const modal = new bootstrap.Modal(document.getElementById("importModal"))
  modal.show()
}

function loadImportedImage() {
  const input = document.getElementById("imageInput")
  const file = input.files[0]
  const placeholder = document.getElementById("cameraPlaceholder")

  if (file) {
    // Stop live mode if active
    if (isLiveMode) {
      toggleLiveMode()
    }

    const reader = new FileReader()
    reader.onload = (e) => {
      // Hide placeholder
      if (placeholder) placeholder.style.display = "none"
      
      // Create image element
      const img = document.createElement("img")
      img.src = e.target.result
      img.className = "camera-feed imported-image"
      img.style.width = "100%"
      img.style.height = "auto"
      img.style.display = "block"
      
      // Replace video with image
      videoElement.style.display = "none"
      const container = videoElement.parentElement
      if (container.querySelector("img.imported-image")) {
        container.querySelector("img.imported-image").remove()
      }
      container.appendChild(img)
      
      currentFrame = e.target.result
      isLiveMode = false
      updateLiveModeButton()
      updateButtonStates()
      addPhotoActivity("Image Imported", file.name, "upload", "warning")
      
      const modal = bootstrap.Modal.getInstance(document.getElementById("importModal"))
      if (modal) modal.hide()
      
      // Process the imported image
      processImportedImage(file)
      
      // Re-setup annotation canvas if in annotation mode
      setTimeout(() => {
        if (isAnnotationMode) {
          setupAnnotationCanvas()
        }
      }, 100)
    }
    reader.readAsDataURL(file)
  } else {
    showToast("Please select an image file", "warning")
  }
}

async function processImportedImage(file) {
  try {
    const formData = new FormData()
    formData.append('file', file)
    
    const response = await fetch('/api/upload', {
      method: 'POST',
      body: formData
    })
    
    const data = await response.json()
    if (data.success && data.detections) {
      updateDetectionResults(data.detections)
    }
  } catch (error) {
    console.error('Error processing imported image:', error)
  }
}

// Save Image
async function saveImage() {
  if (!currentFrame) {
    showToast("No image to save", "warning")
    return
  }

  try {
    // Convert current frame to blob
    const blob = await dataURLtoBlob(currentFrame)
    const formData = new FormData()
    formData.append('file', blob, `saved_frame_${Date.now()}.jpg`)
    
    const cableId = document.getElementById("cableIdInput").value || null
    if (cableId) {
      formData.append('cable_id', cableId)
    }

    const response = await fetch('/api/upload', {
      method: 'POST',
      body: formData
    })

    const data = await response.json()
    if (data.success) {
  const timestamp = new Date().toISOString().replace(/[:.]/g, "-")
  const filename = `cable_inspection_${timestamp}.jpg`

  savedImages.push({
    filename: filename,
    timestamp: new Date(),
        src: currentFrame,
        inspection_id: data.inspection_id
  })

  addPhotoActivity("Image Saved", filename, "save", "success")
  showToast("Image saved successfully!", "success")
      updateGallery()
    } else {
      showToast("Failed to save image: " + (data.error || "Unknown error"), "danger")
    }
  } catch (error) {
    console.error('Error saving image:', error)
    showToast("Error saving image: " + error.message, "danger")
  }
}

// Export Image
function exportImage() {
  if (!currentFrame) {
    showToast("No image to export", "warning")
    return
  }

  const link = document.createElement("a")
  const timestamp = new Date().toISOString().replace(/[:.]/g, "-")
  link.href = currentFrame
  link.download = `defect_report_${timestamp}.jpg`
  link.click()

  addPhotoActivity("Image Exported", link.download, "download", "info")
  showToast("Image exported successfully!", "success")
}

// Show Gallery
function showGallery() {
  const modal = new bootstrap.Modal(document.getElementById("galleryModal"))
  updateGallery()
  modal.show()
}

function updateGallery() {
  const container = document.getElementById("galleryContainer")
  if (savedImages.length === 0) {
    container.innerHTML = '<p class="text-muted text-center w-100">No saved images yet.</p>'
    return
  }

  container.innerHTML = savedImages.map((img, idx) => `
    <div class="col-md-4">
      <div class="card">
        <img src="${img.src}" class="card-img-top" style="height: 200px; object-fit: cover; cursor: pointer;" 
             onclick="loadImageFromGallery('${img.src}')">
        <div class="card-body">
          <h6 class="card-title">${img.filename}</h6>
          <p class="card-text small text-muted">${img.timestamp.toLocaleString()}</p>
        </div>
      </div>
    </div>
  `).join("")
}

function loadImageFromGallery(src) {
  if (isLiveMode) {
    toggleLiveMode()
  }

  const img = document.createElement("img")
  img.src = src
  img.className = "camera-feed imported-image"
  img.style.width = "100%"
  img.style.height = "auto"
  
  videoElement.style.display = "none"
  const container = videoElement.parentElement
  if (container.querySelector("img.imported-image")) {
    container.querySelector("img.imported-image").remove()
  }
  container.appendChild(img)
  
  currentFrame = src
  updateButtonStates()
  bootstrap.Modal.getInstance(document.getElementById("galleryModal")).hide()
}

// Toggle Live Mode
async function toggleLiveMode() {
  const placeholder = document.getElementById("cameraPlaceholder")
  const liveStatusBadge = document.getElementById("liveStatusBadge")
  const liveStatusText = document.getElementById("liveStatusText")

  if (isLiveMode) {
    // Stop live mode
    isLiveMode = false
    
    if (stream) {
      stream.getTracks().forEach(track => track.stop())
      stream = null
    }
    
    if (detectionInterval) {
      clearInterval(detectionInterval)
      detectionInterval = null
    }
    
    videoElement.srcObject = null
    videoElement.style.display = "none"
    
    // Show placeholder
    if (placeholder) placeholder.style.display = "flex"
    
    // Update status badge
    if (liveStatusBadge) {
      liveStatusBadge.classList.remove("bg-success")
      liveStatusBadge.classList.add("bg-secondary")
    }
    if (liveStatusText) liveStatusText.textContent = "Offline"
    
    // Remove imported image if exists
    const container = videoElement.parentElement
    const importedImg = container.querySelector("img.imported-image")
    if (importedImg) {
      importedImg.remove()
  }

  updateLiveModeButton()
    updateButtonStates()
    showToast("Live mode stopped", "info")
  } else {
    // Start live mode
    try {
      showToast("Accessing camera...", "info")
      
      stream = await navigator.mediaDevices.getUserMedia({ 
        video: { 
          width: { ideal: 1280 },
          height: { ideal: 720 },
          facingMode: 'environment' // Use back camera if available
        } 
      })
      
      videoElement.srcObject = stream
      videoElement.style.display = "block"
      
      // Hide placeholder
      if (placeholder) placeholder.style.display = "none"
      
      // Update status badge
      if (liveStatusBadge) {
        liveStatusBadge.classList.remove("bg-secondary")
        liveStatusBadge.classList.add("bg-success")
      }
      if (liveStatusText) liveStatusText.textContent = "Live"
      
      // Wait for video to be ready
      videoElement.onloadedmetadata = () => {
        // Remove imported image if exists
        const container = videoElement.parentElement
        const importedImg = container.querySelector("img.imported-image")
        if (importedImg) {
          importedImg.remove()
        }
        
        isLiveMode = true
        updateLiveModeButton()
        updateButtonStates()
        showToast("Live mode started successfully", "success")
        
        // Start detection loop
        startDetectionLoop()
      }
    } catch (error) {
      console.error('Error accessing camera:', error)
      let errorMsg = "Failed to access camera"
      if (error.name === 'NotAllowedError') {
        errorMsg = "Camera permission denied. Please allow camera access."
      } else if (error.name === 'NotFoundError') {
        errorMsg = "No camera found. Please connect a camera."
      } else {
        errorMsg = error.message
      }
      showToast(errorMsg, "danger")
      
      // Show placeholder on error
      if (placeholder) placeholder.style.display = "flex"
    }
  }
}

function startDetectionLoop() {
  if (detectionInterval) {
    clearInterval(detectionInterval)
  }
  
  // Process first frame immediately, then use interval
  if (isLiveMode && videoElement.readyState === videoElement.HAVE_ENOUGH_DATA) {
    processFrame()
  }
  
  detectionInterval = setInterval(() => {
    if (isLiveMode && videoElement.readyState === videoElement.HAVE_ENOUGH_DATA) {
      processFrame()
    }
  }, DETECTION_INTERVAL)
}

// Track if frame is being processed to prevent overlapping requests
let isProcessingFrame = false

async function processFrame() {
  // Skip if already processing
  if (isProcessingFrame || !isLiveMode) {
    return
  }
  
  try {
    isProcessingFrame = true
    
    // Set canvas size to match video (resize for faster processing)
    const scale = 0.75  // Process at 75% size for speed
    canvas.width = Math.floor(videoElement.videoWidth * scale)
    canvas.height = Math.floor(videoElement.videoHeight * scale)
    
    // Draw current frame to canvas (scaled)
    ctx.drawImage(videoElement, 0, 0, canvas.width, canvas.height)
    
    // Convert canvas to blob with lower quality for faster upload
    canvas.toBlob(async (blob) => {
      if (!blob) {
        isProcessingFrame = false
        return
      }
      
      const formData = new FormData()
      formData.append('frame', blob, 'frame.jpg')
      formData.append('auto_save', 'true') // Auto-save when defects detected
      
      const cableId = document.getElementById("cableIdInput")?.value || null
      if (cableId) {
        formData.append('cable_id', cableId)
      }

      try {
        const response = await fetch('/api/detect_frame', {
          method: 'POST',
          body: formData
        })

        const data = await response.json()
        
        if (data.success) {
          // Update current frame with annotated image
          currentFrame = data.image
          
          // Display annotated image on canvas overlay
          if (data.image) {
            const img = new Image()
            img.onload = () => {
              // Draw annotated image on canvas
              const canvas = document.getElementById("canvas")
              const ctx = canvas.getContext("2d")
              
              // Match canvas size to video element for proper overlay
              const videoElement = document.getElementById("cameraFeed")
              if (videoElement && isLiveMode) {
                // In live mode, overlay on video
                canvas.width = videoElement.videoWidth || img.width
                canvas.height = videoElement.videoHeight || img.height
              } else {
                // For imported images, use image dimensions
                canvas.width = img.width
                canvas.height = img.height
              }
              
              // Scale and draw image to fit canvas
              ctx.drawImage(img, 0, 0, canvas.width, canvas.height)
              canvas.style.display = "block"
              canvas.style.position = "absolute"
              canvas.style.top = "0"
              canvas.style.left = "0"
              canvas.style.zIndex = "10"
              
              // Hide video if not in live mode (for imported images)
              if (!isLiveMode && videoElement) {
                videoElement.style.display = "none"
              }
            }
            img.src = data.image
          }
          
          // Update detection results
          if (data.detections && data.detections.length > 0) {
            updateDetectionResults(data.detections, data.image)
            
            // Auto-save notification
            if (data.saved) {
              const timestamp = new Date().toISOString().replace(/[:.]/g, "-")
              const filename = `auto_saved_${timestamp}.jpg`
              
              savedImages.push({
                filename: filename,
                timestamp: new Date(),
                src: data.image,
                inspection_id: data.inspection_id
              })
              
              addPhotoActivity("Auto-saved (Defect Detected)", filename, "save", "danger")
              addActivity(
                `${data.detections.length} defect(s) detected`,
                `Cable ${cableId || 'N/A'}`,
                data.detections[0].severity || 'medium'
              )
              updateGallery()
              
              // Refresh stats
              loadDashboardStats()
            }
          } else {
            // Clear detection results if no defects
            const resultsEl = document.getElementById("detectionResults")
            if (resultsEl) {
              resultsEl.innerHTML = '<p class="text-success text-center">No defects detected</p>'
            }
          }
        } else {
          console.error('Detection failed:', data.error)
          showToast(data.error || 'Detection failed', 'danger')
        }
      } catch (error) {
        console.error('Error processing frame:', error)
      } finally {
        isProcessingFrame = false
      }
    }, 'image/jpeg', 0.7)  // Lower quality (0.7) for faster processing
  } catch (error) {
    console.error('Error capturing frame:', error)
    isProcessingFrame = false
  }
}

function updateDetectionResults(detections, imageSrc = null) {
  const container = document.getElementById("detectionResults")
  
  if (!detections || detections.length === 0) {
    container.innerHTML = '<p class="text-success text-center">No defects detected</p>'
    return
  }
  
  // Show clickable image if provided
  let imageHtml = ''
  if (imageSrc) {
    imageHtml = `
      <div class="mb-3 text-center">
        <img src="${imageSrc}" 
             alt="Detection Result" 
             class="img-fluid rounded border" 
             style="max-height: 300px; cursor: pointer;"
             onclick="viewImage('${imageSrc}')"
             title="Click to view full size">
        <p class="small text-muted mt-2">Click image to view full size</p>
      </div>
    `
  }
  
  container.innerHTML = imageHtml + detections.map((detection, index) => {
    const severityClass = (detection.severity || 'medium').toLowerCase()
    const location = detection.location_cm ? `${detection.location_cm}cm from start` : 'Location unknown'
    const defectClass = detection.class || detection.defect_class || 'Unknown'
    
    return `
      <div class="detection-item mb-2 p-2 border rounded">
        <div class="detection-info">
          <h5 class="mb-1">${defectClass}</h5>
          <p class="mb-1 small">Location: ${location}</p>
          <p class="small text-muted mb-0">Confidence: ${detection.confidence || 0}%</p>
        </div>
        <span class="badge badge-${severityClass}">${detection.severity || 'Detected'}</span>
      </div>
    `
  }).join("")
}

function updateLiveModeButton() {
  const btn = document.getElementById("liveModeBtn")
  const text = document.getElementById("liveModeText")

  if (isLiveMode) {
    btn.classList.remove("btn-primary")
    btn.classList.add("btn-danger")
    text.textContent = "Stop Live"
  } else {
    btn.classList.remove("btn-danger")
    btn.classList.add("btn-primary")
    text.textContent = "Start Live"
  }
}

function updateButtonStates() {
  const saveBtn = document.getElementById("saveBtn")
  const exportBtn = document.getElementById("exportBtn")
  
  if (currentFrame) {
    saveBtn.disabled = false
    exportBtn.disabled = false
  } else {
    saveBtn.disabled = true
    exportBtn.disabled = true
  }
}

// Add Photo Activity
function addPhotoActivity(action, filename, icon, color) {
  const container = document.getElementById("photoActivities")
  if (!container) return
  
  const activityItem = document.createElement("div")
  activityItem.className = "activity-item"

  const iconMap = {
    upload: "bi-upload",
    save: "bi-save",
    download: "bi-download",
  }

  activityItem.innerHTML = `
    <div class="activity-icon bg-${color}-subtle text-${color}">
      <i class="bi ${iconMap[icon]}"></i>
    </div>
    <div class="activity-content flex-grow-1">
      <h4>${action}</h4>
      <p>${filename} - Just now</p>
    </div>
  `

  container.insertBefore(activityItem, container.firstChild)

  // Keep only last 5 activities
  while (container.children.length > 5) {
    container.removeChild(container.lastChild)
  }
}

function addActivity(action, cable, type) {
  const container = document.getElementById("recentActivity")
  if (!container) return
  
  const item = document.createElement("div")
  item.className = "activity-item"

  const iconMap = {
    critical: { icon: "bi-exclamation-triangle", color: "danger" },
    high: { icon: "bi-exclamation-circle", color: "warning" },
    medium: { icon: "bi-info-circle", color: "info" },
    low: { icon: "bi-check-circle", color: "success" },
  }

  const config = iconMap[type] || iconMap["medium"]

  item.innerHTML = `
    <div class="activity-icon bg-${config.color}-subtle text-${config.color}">
      <i class="bi ${config.icon}"></i>
    </div>
    <div class="activity-content">
      <h4>${action}</h4>
      <p>${cable} - Just now</p>
    </div>
  `

  container.insertBefore(item, container.firstChild)

  // Keep only last 5 activities
  while (container.children.length > 5) {
    container.removeChild(container.lastChild)
  }
}

// Show Toast Notification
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

// Load Dashboard Stats
async function loadDashboardStats() {
  try {
    const response = await fetch('/api/stats')
    const data = await response.json()
    
    // Update stats
    const totalEl = document.getElementById("statTotalInspections")
    const defectsEl = document.getElementById("statDefectsDetected")
    const qualityEl = document.getElementById("statQualityRate")
    
    if (totalEl) totalEl.textContent = data.total_inspections.toLocaleString()
    if (defectsEl) defectsEl.textContent = data.defects_detected || 0
    if (qualityEl) qualityEl.textContent = data.quality_rate + '%'
    
    // Update change indicators (simplified)
    const totalChange = document.getElementById("statTotalChange")
    const defectsChange = document.getElementById("statDefectsChange")
    const qualityChange = document.getElementById("statQualityChange")
    
    if (totalChange) {
      totalChange.textContent = `${data.recent_inspections || 0} this week`
    }
    if (defectsChange) {
      defectsChange.textContent = `${data.recent_defects || 0} this week`
    }
    if (qualityChange) {
      qualityChange.textContent = "Updated"
    }
  } catch (error) {
    console.error('Error loading stats:', error)
  }
}

// Load Recent Activity
async function loadRecentActivity() {
  try {
    const response = await fetch('/api/inspections?per_page=5')
    const data = await response.json()
    
    const container = document.getElementById("recentActivity")
    if (!container) return
    
    if (data.inspections && data.inspections.length > 0) {
        container.innerHTML = data.inspections.map(inspection => {
          const statusIcon = inspection.status === 'completed' ? 'bi-check-circle' : 'bi-clock'
          const statusColor = inspection.status === 'completed' ? 'success' : 'warning'
          const defects = inspection.total_defects || 0
        const cableId = inspection.cable_id || 'N/A'
          
          return `
            <div class="activity-item">
              <div class="activity-icon bg-${statusColor}-subtle text-${statusColor}">
                <i class="bi ${statusIcon}"></i>
              </div>
              <div class="activity-content">
                <h4>Inspection ${inspection.id} - ${defects} defect${defects !== 1 ? 's' : ''} found</h4>
              <p>Cable ${cableId} - ${new Date(inspection.created_at).toLocaleString()}</p>
              </div>
            </div>
          `
        }).join('')
    } else {
      container.innerHTML = '<p class="text-muted text-center">No recent activity</p>'
    }
  } catch (error) {
    console.error('Error loading activity:', error)
    const container = document.getElementById("recentActivity")
    if (container) {
      container.innerHTML = '<p class="text-muted text-center">Error loading activity</p>'
    }
  }
}

// Helper function to convert data URL to blob
function dataURLtoBlob(dataurl) {
  return new Promise((resolve, reject) => {
    const arr = dataurl.split(',')
    const mime = arr[0].match(/:(.*?);/)[1]
    const bstr = atob(arr[1])
    let n = bstr.length
    const u8arr = new Uint8Array(n)
    while (n--) {
      u8arr[n] = bstr.charCodeAt(n)
    }
    resolve(new Blob([u8arr], { type: mime }))
  })
}

// Toggle Annotation Mode
function toggleAnnotationMode() {
  isAnnotationMode = !isAnnotationMode
  const controls = document.getElementById("annotationControls")
  const btn = document.getElementById("annotationModeBtn")
  const text = document.getElementById("annotationModeText")
  const annotationCanvasEl = document.getElementById("annotationCanvas")
  
  if (isAnnotationMode) {
    // Initialize annotation canvas
    if (!annotationCanvas) {
      annotationCanvas = annotationCanvasEl
      annotationCtx = annotationCanvas.getContext("2d")
    }
    
    // Setup canvas
    setupAnnotationCanvas()
    
    controls.style.display = "block"
    btn.classList.remove("btn-outline-primary")
    btn.classList.add("btn-primary")
    text.textContent = "Exit Annotation"
    
    // Clear existing boxes
    boundingBoxes = []
    selectedBoxIndex = -1
    redrawBoxes()
    
    showToast("Annotation mode enabled. Draw boxes on the image.", "info")
  } else {
    controls.style.display = "none"
    btn.classList.remove("btn-primary")
    btn.classList.add("btn-outline-primary")
    text.textContent = "Annotation Mode"
    annotationCanvasEl.style.display = "none"
    
    showToast("Annotation mode disabled", "info")
  }
}

function setupAnnotationCanvas() {
  const container = document.querySelector(".camera-container")
  const img = container.querySelector("img.imported-image") || videoElement
  const annotationCanvasEl = document.getElementById("annotationCanvas")
  
  if (!img || (!img.complete && img.tagName !== "VIDEO")) {
    showToast("Please load an image first", "warning")
    isAnnotationMode = false
    toggleAnnotationMode()
    return
  }
  
  // Get image dimensions
  if (img.tagName === "VIDEO") {
    currentImageWidth = videoElement.videoWidth || videoElement.clientWidth
    currentImageHeight = videoElement.videoHeight || videoElement.clientHeight
  } else {
    currentImageWidth = img.naturalWidth || img.clientWidth
    currentImageHeight = img.naturalHeight || img.clientHeight
  }
  
  // Set canvas size to match displayed image
  const displayWidth = img.clientWidth
  const displayHeight = img.clientHeight
  
  annotationCanvasEl.width = displayWidth
  annotationCanvasEl.height = displayHeight
  annotationCanvasEl.style.width = displayWidth + "px"
  annotationCanvasEl.style.height = displayHeight + "px"
  annotationCanvasEl.style.display = "block"
  annotationCanvasEl.style.pointerEvents = "auto"
  annotationCanvasEl.style.cursor = "crosshair"
  
  currentImageElement = img
  
  // Add event listeners
  annotationCanvasEl.addEventListener("mousedown", onAnnotationMouseDown)
  annotationCanvasEl.addEventListener("mousemove", onAnnotationMouseMove)
  annotationCanvasEl.addEventListener("mouseup", onAnnotationMouseUp)
  annotationCanvasEl.addEventListener("click", onAnnotationClick)
  
  redrawBoxes()
}

function onAnnotationMouseDown(e) {
  if (!isAnnotationMode) return
  
  const rect = annotationCanvas.getBoundingClientRect()
  const x = e.clientX - rect.left
  const y = e.clientY - rect.top
  
  // Check if clicking on existing box
  const clickedBox = getBoxAt(x, y)
  if (clickedBox !== -1) {
    selectedBoxIndex = clickedBox
    updateDeleteButton()
    redrawBoxes()
    return
  }
  
  // Start drawing new box
  isDrawing = true
  startX = x
  startY = y
  selectedBoxIndex = -1
  updateDeleteButton()
}

function onAnnotationMouseMove(e) {
  if (!isAnnotationMode || !isDrawing) return
  
  const rect = annotationCanvas.getBoundingClientRect()
  const x = e.clientX - rect.left
  const y = e.clientY - rect.top
  
  // Draw temporary box
  redrawBoxes()
  drawBox(startX, startY, x - startX, y - startY, "rgba(255, 0, 0, 0.5)", true)
}

function onAnnotationMouseUp(e) {
  if (!isAnnotationMode || !isDrawing) return
  
  const rect = annotationCanvas.getBoundingClientRect()
  const endX = e.clientX - rect.left
  const endY = e.clientY - rect.top
  
  // Create box (ensure positive width/height)
  const x = Math.min(startX, endX)
  const y = Math.min(startY, endY)
  const width = Math.abs(endX - startX)
  const height = Math.abs(endY - startY)
  
  // Only add if box is large enough
  if (width > 10 && height > 10) {
    const classId = parseInt(document.getElementById("defectClassSelect").value)
    boundingBoxes.push({
      x: x,
      y: y,
      width: width,
      height: height,
      classId: classId
    })
  }
  
  isDrawing = false
  redrawBoxes()
}

function onAnnotationClick(e) {
  // Click to select box (handled in mousedown)
}

function getBoxAt(x, y) {
  for (let i = boundingBoxes.length - 1; i >= 0; i--) {
    const box = boundingBoxes[i]
    if (x >= box.x && x <= box.x + box.width &&
        y >= box.y && y <= box.y + box.height) {
      return i
    }
  }
  return -1
}

function drawBox(x, y, width, height, color, isTemporary = false) {
  annotationCtx.strokeStyle = color
  annotationCtx.lineWidth = 2
  annotationCtx.strokeRect(x, y, width, height)
  
  if (!isTemporary) {
    // Draw class label
    const classNames = ["Patches", "Pitted_surface", "Scratch"]
    const box = boundingBoxes[boundingBoxes.length - 1]
    if (box) {
      annotationCtx.fillStyle = color
      annotationCtx.fillRect(x, y - 20, 100, 20)
      annotationCtx.fillStyle = "white"
      annotationCtx.font = "12px Arial"
      annotationCtx.fillText(classNames[box.classId], x + 5, y - 5)
    }
  }
}

function redrawBoxes() {
  if (!annotationCtx) return
  
  annotationCtx.clearRect(0, 0, annotationCanvas.width, annotationCanvas.height)
  
  boundingBoxes.forEach((box, index) => {
    const color = index === selectedBoxIndex ? "rgba(0, 255, 0, 0.8)" : "rgba(255, 0, 0, 0.8)"
    drawBox(box.x, box.y, box.width, box.height, color)
    
    // Draw class label
    const classNames = ["Patches", "Pitted_surface", "Scratch"]
    annotationCtx.fillStyle = color
    annotationCtx.fillRect(box.x, box.y - 20, 120, 20)
    annotationCtx.fillStyle = "white"
    annotationCtx.font = "12px Arial"
    annotationCtx.fillText(classNames[box.classId], box.x + 5, box.y - 5)
  })
}

function deleteSelectedBox() {
  if (selectedBoxIndex >= 0 && selectedBoxIndex < boundingBoxes.length) {
    boundingBoxes.splice(selectedBoxIndex, 1)
    selectedBoxIndex = -1
    updateDeleteButton()
    redrawBoxes()
  }
}

function clearAllBoxes() {
  if (boundingBoxes.length > 0) {
    if (confirm("Clear all bounding boxes?")) {
      boundingBoxes = []
      selectedBoxIndex = -1
      updateDeleteButton()
      redrawBoxes()
    }
  }
}

function updateDeleteButton() {
  const btn = document.getElementById("deleteBoxBtn")
  btn.disabled = selectedBoxIndex < 0
}

async function saveAnnotation() {
  if (!currentImageElement || boundingBoxes.length === 0) {
    showToast("Please draw at least one bounding box", "warning")
    return
  }
  
  try {
    // Get image data
    let imageData = null
    let imageBlob = null
    
    if (currentImageElement.tagName === "VIDEO") {
      // Capture frame from video
      canvas.width = videoElement.videoWidth
      canvas.height = videoElement.videoHeight
      ctx.drawImage(videoElement, 0, 0)
      canvas.toBlob((blob) => {
        imageBlob = blob
        processAnnotationSave()
      }, "image/jpeg", 0.9)
      return
    } else {
      // Convert image to blob
      const response = await fetch(currentImageElement.src)
      imageBlob = await response.blob()
    }
    
    await processAnnotationSave(imageBlob)
  } catch (error) {
    console.error("Error saving annotation:", error)
    showToast("Error saving annotation: " + error.message, "danger")
  }
  
  async function processAnnotationSave(imgBlob) {
    // Convert bounding boxes to YOLO format (normalized)
    const displayWidth = annotationCanvas.width
    const displayHeight = annotationCanvas.height
    
    // Get actual image dimensions
    let actualWidth, actualHeight
    if (currentImageElement.tagName === "VIDEO") {
      actualWidth = videoElement.videoWidth
      actualHeight = videoElement.videoHeight
    } else {
      actualWidth = currentImageElement.naturalWidth
      actualHeight = currentImageElement.naturalHeight
    }
    
    const yoloAnnotations = boundingBoxes.map(box => {
      // Convert display coordinates to actual image coordinates
      const scaleX = actualWidth / displayWidth
      const scaleY = actualHeight / displayHeight
      
      const x = box.x * scaleX
      const y = box.y * scaleY
      const width = box.width * scaleX
      const height = box.height * scaleY
      
      // Convert to YOLO format (normalized center_x, center_y, width, height)
      const centerX = (x + width / 2) / actualWidth
      const centerY = (y + height / 2) / actualHeight
      const normWidth = width / actualWidth
      const normHeight = height / actualHeight
      
      return `${box.classId} ${centerX.toFixed(6)} ${centerY.toFixed(6)} ${normWidth.toFixed(6)} ${normHeight.toFixed(6)}`
    })
    
    // Create form data
    const formData = new FormData()
    formData.append("image", imgBlob || await (await fetch(currentImageElement.src)).blob(), "annotation.jpg")
    formData.append("annotations", JSON.stringify(yoloAnnotations))
    formData.append("image_width", actualWidth)
    formData.append("image_height", actualHeight)
    
    // Send to backend
    const response = await fetch("/api/save_annotation", {
      method: "POST",
      body: formData
    })
    
    const data = await response.json()
    if (data.success) {
      showToast(`Annotation saved! Image: ${data.image_filename}, Label: ${data.label_filename}`, "success")
      addPhotoActivity("Annotation Saved", data.image_filename, "save", "success")
      
      // Clear boxes
      boundingBoxes = []
      selectedBoxIndex = -1
      redrawBoxes()
    } else {
      showToast("Failed to save annotation: " + (data.error || "Unknown error"), "danger")
    }
  }
}

// Image Viewer Functions
function viewImage(imageSrc) {
  const modal = document.getElementById("imageViewerModal")
  const img = document.getElementById("viewerImage")
  if (modal && img) {
    img.src = imageSrc
    const bsModal = new bootstrap.Modal(modal)
    bsModal.show()
  }
}

function downloadViewedImage() {
  const img = document.getElementById("viewerImage")
  if (img && img.src) {
    const link = document.createElement('a')
    link.href = img.src
    link.download = `detection_result_${new Date().getTime()}.jpg`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    showToast("Image downloaded", "success")
  }
}

// Make functions globally accessible
window.toggleLiveMode = toggleLiveMode
window.saveImage = saveImage
window.exportImage = exportImage
window.importImage = importImage
window.loadImportedImage = loadImportedImage
window.showGallery = showGallery
window.toggleAnnotationMode = toggleAnnotationMode
window.deleteSelectedBox = deleteSelectedBox
window.clearAllBoxes = clearAllBoxes
window.saveAnnotation = saveAnnotation
window.viewImage = viewImage
window.downloadViewedImage = downloadViewedImage

// Initialize
document.addEventListener("DOMContentLoaded", () => {
  console.log("[Dashboard] Initializing...")
  
  // Verify elements exist
  const liveBtn = document.getElementById("liveModeBtn")
  if (!liveBtn) {
    console.error("[Dashboard] ERROR: Camera buttons not found in DOM!")
  } else {
    console.log("[Dashboard] Camera buttons found:", liveBtn)
  }
  
  // Load dashboard data
  loadDashboardStats()
  loadRecentActivity()
  
  // Refresh stats every 30 seconds
  setInterval(loadDashboardStats, 30000)
  setInterval(loadRecentActivity, 30000)
  
  // Initialize button states
  updateButtonStates()
  
  console.log("[Dashboard] Initialization complete")
})
