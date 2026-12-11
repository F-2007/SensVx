/**
 * Dashboard Core - Base utilities and configuration
 * Optimized for performance and maintainability
 */

// Configuration
const CONFIG = {
  DETECTION_INTERVAL: 1000, // Process frame every 1 second
  STATS_REFRESH_INTERVAL: 30000, // Refresh stats every 30 seconds
  ACTIVITY_REFRESH_INTERVAL: 30000, // Refresh activity every 30 seconds
  API_BASE_URL: '/api',
  TOAST_DURATION: 3000
};

// State management (singleton pattern)
class AppState {
  constructor() {
    this.isLiveMode = false;
    this.isAnnotationMode = false;
    this.currentFrame = null;
    this.savedImages = [];
    this.boundingBoxes = [];
    this.selectedBoxIndex = -1;
    this.stream = null;
    this.detectionInterval = null;
    this.stats = {
      totalInspections: 0,
      defectsDetected: 0,
      qualityRate: 0,
      systemStatus: 'Active'
    };
  }

  // Getters
  getState(key) {
    return this[key];
  }

  // Setters with change notifications
  setState(key, value) {
    const oldValue = this[key];
    this[key] = value;
    
    // Dispatch custom event for state changes
    window.dispatchEvent(new CustomEvent('stateChange', {
      detail: { key, oldValue, newValue: value }
    }));
  }
}

// Global state instance
const appState = new AppState();

// Utility functions
const Utils = {
  // Debounce function for performance
  debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
      const later = () => {
        clearTimeout(timeout);
        func(...args);
      };
      clearTimeout(timeout);
      timeout = setTimeout(later, wait);
    };
  },

  // Throttle function for performance
  throttle(func, limit) {
    let inThrottle;
    return function(...args) {
      if (!inThrottle) {
        func.apply(this, args);
        inThrottle = true;
        setTimeout(() => inThrottle = false, limit);
      }
    };
  },

  // Format file size
  formatFileSize(bytes) {
    if (bytes < 1024) return bytes + " B";
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + " KB";
    return (bytes / (1024 * 1024)).toFixed(1) + " MB";
  },

  // Format date
  formatDate(date) {
    return new Date(date).toLocaleString();
  },

  // Generate unique ID
  generateId() {
    return Date.now().toString(36) + Math.random().toString(36).substr(2);
  },

  // Convert data URL to blob
  async dataURLtoBlob(dataurl) {
    const arr = dataurl.split(',');
    const mime = arr[0].match(/:(.*?);/)[1];
    const bstr = atob(arr[1]);
    let n = bstr.length;
    const u8arr = new Uint8Array(n);
    while (n--) {
      u8arr[n] = bstr.charCodeAt(n);
    }
    return new Blob([u8arr], { type: mime });
  }
};

// Toast notification system (optimized)
class ToastManager {
  constructor() {
    this.container = document.getElementById('toastContainer') || this.createContainer();
    this.activeToasts = new Set();
  }

  createContainer() {
    const container = document.createElement('div');
    container.id = 'toastContainer';
    container.className = 'position-fixed top-0 end-0 p-3';
    container.style.zIndex = '9999';
    container.setAttribute('aria-live', 'polite');
    container.setAttribute('aria-atomic', 'true');
    document.body.appendChild(container);
    return container;
  }

  show(message, type = 'info', duration = CONFIG.TOAST_DURATION) {
    const toastId = Utils.generateId();
    const toast = document.createElement('div');
    toast.id = toastId;
    toast.className = `alert alert-${type} alert-dismissible fade show`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
      ${message}
      <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;

    this.container.appendChild(toast);
    this.activeToasts.add(toastId);

    // Auto remove
    setTimeout(() => {
      this.remove(toastId);
    }, duration);

    return toastId;
  }

  remove(toastId) {
    const toast = document.getElementById(toastId);
    if (toast) {
      toast.classList.remove('show');
      setTimeout(() => {
        toast.remove();
        this.activeToasts.delete(toastId);
      }, 150);
    }
  }

  success(message) {
    return this.show(message, 'success');
  }

  error(message) {
    return this.show(message, 'danger');
  }

  warning(message) {
    return this.show(message, 'warning');
  }

  info(message) {
    return this.show(message, 'info');
  }
}

// Global toast manager
const toast = new ToastManager();

// Export for use in other modules
window.AppState = AppState;
window.appState = appState;
window.Utils = Utils;
window.CONFIG = CONFIG;
window.toast = toast;


