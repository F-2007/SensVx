/**
 * Dashboard API - Optimized API communication layer
 * Handles all backend communication with caching and error handling
 */

// API cache for performance
const apiCache = new Map();
const CACHE_DURATION = 5000; // 5 seconds cache

class APIClient {
  constructor(baseURL = CONFIG.API_BASE_URL) {
    this.baseURL = baseURL;
    this.requestQueue = new Map();
  }

  // Generic request method with caching
  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;
    const cacheKey = `${url}_${JSON.stringify(options)}`;
    
    // Check cache for GET requests
    if (options.method === 'GET' || !options.method) {
      const cached = apiCache.get(cacheKey);
      if (cached && Date.now() - cached.timestamp < CACHE_DURATION) {
        return cached.data;
      }
    }

    // Prevent duplicate requests
    if (this.requestQueue.has(cacheKey)) {
      return this.requestQueue.get(cacheKey);
    }

    const requestPromise = fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers
      }
    })
      .then(async response => {
        if (!response.ok) {
          const error = await response.json().catch(() => ({ error: response.statusText }));
          throw new Error(error.error || `HTTP ${response.status}`);
        }
        return response.json();
      })
      .then(data => {
        // Cache successful GET requests
        if (options.method === 'GET' || !options.method) {
          apiCache.set(cacheKey, {
            data,
            timestamp: Date.now()
          });
        }
        return data;
      })
      .finally(() => {
        this.requestQueue.delete(cacheKey);
      });

    this.requestQueue.set(cacheKey, requestPromise);
    return requestPromise;
  }

  // GET request
  async get(endpoint) {
    return this.request(endpoint, { method: 'GET' });
  }

  // POST request
  async post(endpoint, data, useFormData = false) {
    const options = {
      method: 'POST'
    };

    if (useFormData) {
      options.body = data; // FormData
      delete options.headers; // Let browser set Content-Type for FormData
    } else {
      options.body = JSON.stringify(data);
      options.headers = { 'Content-Type': 'application/json' };
    }

    return this.request(endpoint, options);
  }

  // Clear cache
  clearCache() {
    apiCache.clear();
  }

  // Clear specific cache entry
  clearCacheEntry(endpoint) {
    for (const [key] of apiCache) {
      if (key.startsWith(`${this.baseURL}${endpoint}`)) {
        apiCache.delete(key);
      }
    }
  }
}

// API methods
const API = {
  client: new APIClient(),

  // Stats
  async getStats() {
    try {
      const data = await this.client.get('/stats');
      appState.setState('stats', data);
      return data;
    } catch (error) {
      console.error('Error fetching stats:', error);
      toast.error('Failed to load statistics');
      throw error;
    }
  },

  // Inspections
  async getInspections(page = 1, perPage = 20) {
    try {
      return await this.client.get(`/inspections?page=${page}&per_page=${perPage}`);
    } catch (error) {
      console.error('Error fetching inspections:', error);
      toast.error('Failed to load inspections');
      throw error;
    }
  },

  // Upload file
  async uploadFile(file, cableId = null) {
    try {
      const formData = new FormData();
      formData.append('file', file);
      if (cableId) {
        formData.append('cable_id', cableId);
      }

      const data = await this.client.post('/upload', formData, true);
      this.client.clearCacheEntry('/stats'); // Invalidate stats cache
      return data;
    } catch (error) {
      console.error('Error uploading file:', error);
      toast.error('Failed to upload file: ' + error.message);
      throw error;
    }
  },

  // Detect frame
  async detectFrame(frameBlob, cableId = null, autoSave = true) {
    try {
      const formData = new FormData();
      formData.append('frame', frameBlob, 'frame.jpg');
      formData.append('auto_save', autoSave.toString());
      if (cableId) {
        formData.append('cable_id', cableId);
      }

      const data = await this.client.post('/detect_frame', formData, true);
      if (data.saved) {
        this.client.clearCacheEntry('/stats'); // Invalidate stats cache
      }
      return data;
    } catch (error) {
      console.error('Error detecting frame:', error);
      toast.error('Detection failed: ' + error.message);
      throw error;
    }
  },

  // Save annotation
  async saveAnnotation(imageBlob, annotations, imageWidth, imageHeight) {
    try {
      const formData = new FormData();
      formData.append('image', imageBlob, 'annotation.jpg');
      formData.append('annotations', JSON.stringify(annotations));
      formData.append('image_width', imageWidth);
      formData.append('image_height', imageHeight);

      const data = await this.client.post('/save_annotation', formData, true);
      this.client.clearCacheEntry('/stats'); // Invalidate stats cache
      return data;
    } catch (error) {
      console.error('Error saving annotation:', error);
      toast.error('Failed to save annotation: ' + error.message);
      throw error;
    }
  }
};

// Export
window.API = API;


