// Upload JavaScript

let currentMedia = null
let currentMediaType = null
let videoElement = null

// File input change handler
document.getElementById("fileInput").addEventListener("change", handleFileSelect)

// Drag and drop handlers
const uploadArea = document.getElementById("uploadArea")

uploadArea.addEventListener("dragover", (e) => {
  e.preventDefault()
  uploadArea.classList.add("dragover")
})

uploadArea.addEventListener("dragleave", () => {
  uploadArea.classList.remove("dragover")
})

uploadArea.addEventListener("drop", (e) => {
  e.preventDefault()
  uploadArea.classList.remove("dragover")

  const files = e.dataTransfer.files
  handleFiles(files)
})

uploadArea.addEventListener("click", () => {
  document.getElementById("fileInput").click()
})

function handleFileSelect(e) {
  const files = e.target.files
  handleFiles(files)
}

function handleFiles(files) {
  if (files.length === 0) return

  const file = files[0]
  const fileType = file.type

  // Validate file type
  if (!fileType.startsWith("image/") && !fileType.startsWith("video/")) {
    showToast("Please upload an image or video file", "danger")
    return
  }

  // Validate file size (100MB max)
  if (file.size > 100 * 1024 * 1024) {
    showToast("File size must be less than 100MB", "danger")
    return
  }

  // Show upload progress
  simulateUpload(file)
}

function simulateUpload(file) {
  const progressDiv = document.getElementById("uploadProgress")
  const progressBar = document.getElementById("progressBar")
  const progressPercent = document.getElementById("progressPercent")

  progressDiv.style.display = "block"

  let progress = 0
  const interval = setInterval(() => {
    progress += 10
    progressBar.style.width = progress + "%"
    progressPercent.textContent = progress + "%"

    if (progress >= 100) {
      clearInterval(interval)
      setTimeout(() => {
        progressDiv.style.display = "none"
        loadMedia(file)
        addUploadedFile(file)
      }, 500)
    }
  }, 200)
}

function loadMedia(file) {
  const reader = new FileReader()

  reader.onload = (e) => {
    const previewContainer = document.getElementById("previewContainer")
    const mediaTypeBadge = document.getElementById("mediaType")
    const analyzeBtn = document.getElementById("analyzeBtn")

    currentMedia = e.target.result

    if (file.type.startsWith("image/")) {
      currentMediaType = "image"
      previewContainer.innerHTML = `<img src="${e.target.result}" class="camera-feed" alt="Uploaded Image">`
      mediaTypeBadge.textContent = "Image"
      mediaTypeBadge.className = "badge bg-info"
      document.getElementById("videoControls").style.display = "none"
    } else if (file.type.startsWith("video/")) {
      currentMediaType = "video"
      previewContainer.innerHTML = `<video id="videoPreview" class="camera-feed" src="${e.target.result}"></video>`
      mediaTypeBadge.textContent = "Video"
      mediaTypeBadge.className = "badge bg-success"
      document.getElementById("videoControls").style.display = "flex"
      videoElement = document.getElementById("videoPreview")
    }

    analyzeBtn.disabled = false
    showToast("Media loaded successfully!", "success")
  }

  reader.readAsDataURL(file)
}

function addUploadedFile(file) {
  const container = document.getElementById("uploadedFiles")
  const fileItem = document.createElement("div")
  fileItem.className = "d-flex justify-content-between align-items-center p-3 bg-light rounded mb-2"

  const fileIcon = file.type.startsWith("image/") ? "bi-image" : "bi-camera-video"

  fileItem.innerHTML = `
    <div class="d-flex align-items-center gap-2">
      <i class="bi ${fileIcon} text-primary" style="font-size: 1.5rem;"></i>
      <div>
        <div class="fw-bold">${file.name}</div>
        <div class="text-secondary small">${formatFileSize(file.size)}</div>
      </div>
    </div>
    <span class="badge bg-success">Uploaded</span>
  `

  container.appendChild(fileItem)
}

function formatFileSize(bytes) {
  if (bytes < 1024) return bytes + " B"
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + " KB"
  return (bytes / (1024 * 1024)).toFixed(1) + " MB"
}

// Video Controls
function togglePlayPause() {
  if (!videoElement) return

  const btn = document.getElementById("playPauseBtn")

  if (videoElement.paused) {
    videoElement.play()
    btn.innerHTML = '<i class="bi bi-pause-fill"></i> Pause'
  } else {
    videoElement.pause()
    btn.innerHTML = '<i class="bi bi-play-fill"></i> Play'
  }
}

function captureFrame() {
  if (!videoElement) return

  const canvas = document.createElement("canvas")
  canvas.width = videoElement.videoWidth
  canvas.height = videoElement.videoHeight

  const ctx = canvas.getContext("2d")
  ctx.drawImage(videoElement, 0, 0)

  const frameData = canvas.toDataURL("image/png")

  // Create download link
  const link = document.createElement("a")
  link.href = frameData
  link.download = `frame-${Date.now()}.png`
  link.click()

  showToast("Frame captured successfully!", "success")
}

function resetVideo() {
  if (!videoElement) return

  videoElement.currentTime = 0
  videoElement.pause()
  document.getElementById("playPauseBtn").innerHTML = '<i class="bi bi-play-fill"></i> Play'
}

// Analyze Media
async function analyzeMedia() {
  if (!currentMedia) return

  showToast("Analyzing media for defects...", "info")

  try {
    // Get the file from the file input
    const fileInput = document.getElementById("fileInput")
    if (!fileInput.files || fileInput.files.length === 0) {
      showToast("Please select a file first", "warning")
      return
    }

    const file = fileInput.files[0]
    const formData = new FormData()
    formData.append('file', file)

    // Send to backend API
    const response = await fetch('/api/upload', {
      method: 'POST',
      body: formData
    })

    const data = await response.json()

    if (data.success) {
      const resultsDiv = document.getElementById("detectionResults")
      const resultsContainer = document.getElementById("resultsContainer")

      // Update preview with annotated image
      if (data.type === 'image' && data.image) {
        document.getElementById("previewContainer").innerHTML = 
          `<img src="${data.image}" class="camera-feed" alt="Detection Result">`
        currentMedia = data.image // Update current media
      }

      // Display detections with clickable image
      if (data.detections && data.detections.length > 0) {
        let imageHtml = ''
        if (data.image) {
          imageHtml = `
            <div class="mb-3 text-center">
              <img src="${data.image}" 
                   alt="Detection Result" 
                   class="img-fluid rounded border" 
                   style="max-height: 400px; cursor: pointer;"
                   onclick="viewImage('${data.image}')"
                   title="Click to view full size">
              <p class="small text-muted mt-2">Click image to view full size</p>
            </div>
          `
        }
        
        resultsContainer.innerHTML = imageHtml + data.detections
          .map((detection) => {
            const severityClass = detection.severity ? detection.severity.toLowerCase() : 'medium'
            const defectClass = detection.class || detection.defect_class || 'Unknown'
            const location = detection.location_cm ? `${detection.location_cm}cm from start` : 'Location unknown'
            return `
              <div class="detection-item mb-2 p-2 border rounded">
                <div class="detection-info">
                  <h5 class="mb-1">${defectClass}</h5>
                  <p class="mb-1 small">Location: ${location}</p>
                  <p class="small text-muted mb-0">Confidence: ${(detection.confidence || 0).toFixed(1)}%</p>
                </div>
                <span class="badge badge-${severityClass}">${detection.severity || 'Detected'}</span>
              </div>
            `
          }).join("")
      } else {
        resultsContainer.innerHTML = '<p class="text-success">No defects detected! Cable is in good condition.</p>'
      }

      resultsDiv.style.display = "block"
      showToast(`Analysis complete! Found ${data.detections?.length || 0} defects`, "success")
      
      // Store inspection ID for feedback
      if (data.inspection_id) {
        window.lastInspectionId = data.inspection_id
      }
    } else {
      showToast(data.error || "Analysis failed", "danger")
    }
  } catch (error) {
    console.error('Error:', error)
    showToast("Error analyzing media: " + error.message, "danger")
  }
}

// Feedback Form
document.getElementById("feedbackForm").addEventListener("submit", async (e) => {
  e.preventDefault()

  const name = document.getElementById("feedbackName").value
  const rating = document.getElementById("feedbackRating").value
  const comments = document.getElementById("feedbackComments").value

  if (!name) {
    showToast("Please enter your name", "warning")
    return
  }

  try {
    // Get current inspection ID if available (from last analysis)
    const inspectionId = window.lastInspectionId || null

    const response = await fetch('/api/feedback', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        user_name: name,
        rating: parseInt(rating),
        comments: comments,
        inspection_id: inspectionId
      })
    })

    const data = await response.json()

    if (data.success) {
      // Add feedback to list
      const feedbackList = document.getElementById("feedbackList")
      const feedbackItem = document.createElement("div")
      feedbackItem.className = "activity-item"

      const stars = Array(5)
        .fill(0)
        .map((_, i) => (i < data.feedback.rating ? '<i class="bi bi-star-fill"></i>' : '<i class="bi bi-star"></i>'))
        .join("")

      feedbackItem.innerHTML = `
        <div class="activity-icon bg-success-subtle text-success">
          <i class="bi bi-person"></i>
        </div>
        <div class="activity-content flex-grow-1">
          <div class="d-flex justify-content-between">
            <h4>${name}</h4>
            <span class="text-warning">${stars}</span>
          </div>
          <p>${comments || 'No comments'}</p>
        </div>
      `

      feedbackList.insertBefore(feedbackItem, feedbackList.firstChild)

      // Reset form
      document.getElementById("feedbackForm").reset()

      showToast("Feedback submitted successfully!", "success")
    } else {
      showToast(data.error || "Failed to submit feedback", "danger")
    }
  } catch (error) {
    console.error('Error:', error)
    showToast("Error submitting feedback: " + error.message, "danger")
  }
})

// Image Viewer Function (same as dashboard.js)
function viewImage(imageSrc) {
  // Create modal if it doesn't exist
  let modal = document.getElementById("imageViewerModal")
  if (!modal) {
    // Create modal dynamically
    const modalHtml = `
      <div class="modal fade" id="imageViewerModal" tabindex="-1">
        <div class="modal-dialog modal-xl modal-dialog-centered">
          <div class="modal-content bg-dark">
            <div class="modal-header border-secondary">
              <h5 class="modal-title text-white">Detection Result</h5>
              <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
            </div>
            <div class="modal-body p-0 text-center">
              <img id="viewerImage" src="" alt="Detection Result" class="img-fluid" style="max-height: 90vh;">
            </div>
            <div class="modal-footer border-secondary">
              <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
              <button type="button" class="btn btn-primary" onclick="downloadViewedImage()">Download</button>
            </div>
          </div>
        </div>
      </div>
    `
    document.body.insertAdjacentHTML('beforeend', modalHtml)
    modal = document.getElementById("imageViewerModal")
  }
  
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

// Make viewImage globally accessible
window.viewImage = viewImage
window.downloadViewedImage = downloadViewedImage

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
