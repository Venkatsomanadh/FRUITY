/**
 * Authentication utilities for managing user sessions.
 */

const AUTH_TOKEN_KEY = 'auth_token';
const AUTH_USER_KEY = 'auth_user';

/**
 * Save authentication token to localStorage
 */
export function saveAuthToken(token) {
  localStorage.setItem(AUTH_TOKEN_KEY, token);
}

/**
 * Get authentication token from localStorage
 */
export function getAuthToken() {
  return localStorage.getItem(AUTH_TOKEN_KEY);
}

/**
 * Remove authentication token from localStorage
 */
export function removeAuthToken() {
  localStorage.removeItem(AUTH_TOKEN_KEY);
  localStorage.removeItem(AUTH_USER_KEY);
}

/**
 * Save user info to localStorage
 */
export function saveUserInfo(user) {
  localStorage.setItem(AUTH_USER_KEY, JSON.stringify(user));
}

/**
 * Get user info from localStorage
 */
export function getUserInfo() {
  const userStr = localStorage.getItem(AUTH_USER_KEY);
  return userStr ? JSON.parse(userStr) : null;
}

/**
 * Check if user is authenticated
 */
export function isAuthenticated() {
  return !!getAuthToken();
}

/**
 * Clear all authentication data
 */
export function clearAuth() {
  removeAuthToken();
}

