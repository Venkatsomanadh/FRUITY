/**
 * Application constants and configuration.
 */

// API Configuration
export const API_CONFIG = {
  BASE_URL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000',
  TIMEOUT: 120000, // allow initial AI warm-up
};

// Local Storage Keys
export const STORAGE_KEYS = {
  DETECTION_HISTORY: 'fruity_history',
  MAX_HISTORY_ITEMS: 50,
};

// File Upload Configuration
export const UPLOAD_CONFIG = {
  MAX_FILE_SIZE: 10 * 1024 * 1024, // 10MB
  ALLOWED_TYPES: ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp'],
  ALLOWED_EXTENSIONS: ['.jpg', '.jpeg', '.png', '.gif', '.webp'],
};

// Fruit Types (matching backend)
export const FRUIT_TYPES = [
  'Apple',
  'Banana',
  'Cherry',
  'Chickoo',
  'Grapes',
  'Guava',
  'Kiwi',
  'Mango',
  'Orange',
  'Pomegranate',
  'Strawberry',
];

// Freshness Types
export const FRESHNESS_TYPES = {
  FRESH: 'Fresh',
  NOT_FRESH: 'Not Fresh',
  MIXED: 'Mixed',
};

// Error Messages
export const ERROR_MESSAGES = {
  NO_FILE_SELECTED: '⚠️ Please select an image before analyzing!',
  FILE_TOO_LARGE: '⚠️ File is too large. Maximum size is 10MB.',
  INVALID_FILE_TYPE: '⚠️ Invalid file type. Please upload an image (JPG, PNG, GIF, or WEBP).',
  ANALYSIS_ERROR: '⚠️ Error analyzing image. Please make sure the backend server is running.',
  NETWORK_ERROR: '⚠️ Network error. Please check your connection and try again.',
  SERVER_ERROR: '⚠️ Server error. Please try again later.',
};

// Success Messages
export const SUCCESS_MESSAGES = {
  ANALYSIS_COMPLETE: 'Analysis complete!',
  IMAGE_UPLOADED: 'Image uploaded successfully!',
};

