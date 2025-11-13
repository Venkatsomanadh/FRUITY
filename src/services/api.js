/**
 * API service for communicating with the backend.
 */
import axios from 'axios';
import { API_CONFIG } from '../config/constants.js';

// Create axios instance with default config
const apiClient = axios.create({
  baseURL: API_CONFIG.BASE_URL,
  timeout: API_CONFIG.TIMEOUT,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
apiClient.interceptors.request.use(
  (config) => {
    // Add auth token to requests if available
    const token = localStorage.getItem('auth_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
apiClient.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    // Handle common errors
    if (error.response) {
      // Server responded with error status
      const { status, data } = error.response;
      
      switch (status) {
        case 400:
          console.error('Bad request:', data.error || data.message);
          break;
        case 404:
          console.error('Not found:', data.error || data.message);
          break;
        case 500:
          console.error('Server error:', data.error || data.message);
          break;
        default:
          console.error('API error:', data.error || data.message);
      }
    } else if (error.request) {
      // Request made but no response received
      console.error('No response from server. Is the backend running?');
    } else {
      // Error setting up request
      console.error('Request error:', error.message);
    }
    
    return Promise.reject(error);
  }
);

/**
 * API service methods
 */
export const apiService = {
  /**
   * Analyze a fruit image
   * @param {File} imageFile - The image file to analyze
   * @returns {Promise<Object>} Analysis result with fruit, freshness, confidence, and nutrition
   */
  async analyzeImage(imageFile) {
    const formData = new FormData();
    formData.append('image', imageFile);
    
    const response = await apiClient.post('/api/analyze', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    
    return response.data;
  },

  /**
   * Get nutrition data for all fruits
   * @returns {Promise<Object>} Nutrition data for all fruits
   */
  async getAllNutrition() {
    const response = await apiClient.get('/api/nutrition');
    return response.data;
  },

  /**
   * Get nutrition data for a specific fruit
   * @param {string} fruitName - Name of the fruit
   * @returns {Promise<Object>} Nutrition data for the fruit
   */
  async getFruitNutrition(fruitName) {
    const response = await apiClient.get(`/api/nutrition/${fruitName}`);
    return response.data;
  },

  /**
   * Get AI-generated recipes for a fruit and freshness
   * @param {string} fruitName
   * @param {string} freshness
   * @param {number} confidence
   * @returns {Promise<Object>}
   */
  async getRecipeSuggestion(fruitName, freshness, confidence) {
    const response = await apiClient.get(
      `/api/recipe/${encodeURIComponent(fruitName)}/${encodeURIComponent(freshness)}`,
      {
        params: {
          confidence,
        },
      }
    );
    return response.data;
  },

  /**
   * Get AI-generated recipes with image (for vision models like LLaVA)
   * @param {string} fruitName
   * @param {string} freshness
   * @param {number} confidence
   * @param {File} imageFile
   * @returns {Promise<Object>}
   */
  async getRecipeSuggestionWithImage(fruitName, freshness, confidence, imageFile) {
    const formData = new FormData();
    formData.append('confidence', String(confidence ?? 100));
    if (imageFile) {
      formData.append('image', imageFile);
    }
    const response = await apiClient.post(
      `/api/recipe/${encodeURIComponent(fruitName)}/${encodeURIComponent(freshness)}`,
      formData,
      {
        headers: { 'Content-Type': 'multipart/form-data' },
      }
    );
    return response.data;
  },

  /**
   * Health check endpoint
   * @returns {Promise<Object>} Health status
   */
  async healthCheck() {
    const response = await apiClient.get('/api/health');
    return response.data;
  },

  /**
   * Register a new user
   * @param {string} username
   * @param {string} password
   * @param {string} email - Optional email
   * @returns {Promise<Object>} Registration result
   */
  async register(username, password, email = null) {
    const response = await apiClient.post('/api/auth/register', {
      username,
      password,
      email,
    });
    return response.data;
  },

  /**
   * Login a user
   * @param {string} username
   * @param {string} password
   * @returns {Promise<Object>} Login result with token
   */
  async login(username, password) {
    const response = await apiClient.post('/api/auth/login', {
      username,
      password,
    });
    return response.data;
  },

  /**
   * Logout a user
   * @returns {Promise<Object>} Logout result
   */
  async logout() {
    const response = await apiClient.post('/api/auth/logout');
    return response.data;
  },

  /**
   * Verify if token is valid
   * @returns {Promise<Object>} Verification result
   */
  async verifyToken() {
    const response = await apiClient.get('/api/auth/verify');
    return response.data;
  },
};

export default apiService;


