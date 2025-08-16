/**
 * Authentication Service
 * Handles all authentication-related API calls and token management
 */

const API_BASE_URL = 'http://localhost:5001/api';

class AuthService {
  constructor() {
    this.token = localStorage.getItem('auth_token');
    this.refreshToken = localStorage.getItem('refresh_token');
    this.user = JSON.parse(localStorage.getItem('user') || 'null');
  }

  // Set authentication headers
  getAuthHeaders() {
    return {
      'Content-Type': 'application/json',
      ...(this.token && { 'Authorization': `Bearer ${this.token}` })
    };
  }

  // Handle API responses
  async handleResponse(response) {
    if (!response.ok) {
      const error = await response.json().catch(() => ({ error: 'Network error' }));
      throw new Error(error.error || `HTTP ${response.status}`);
    }
    return response.json();
  }

  // Login user
  async login(username, password) {
    try {
      const response = await fetch(`${API_BASE_URL}/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
      });

      const data = await this.handleResponse(response);
      
      // Store tokens and user data
      this.token = data.access_token;
      this.refreshToken = data.refresh_token;
      this.user = data.user;
      
      localStorage.setItem('auth_token', this.token);
      localStorage.setItem('refresh_token', this.refreshToken);
      localStorage.setItem('user', JSON.stringify(this.user));
      
      return data;
    } catch (error) {
      throw error;
    }
  }

  // Logout user
  async logout() {
    try {
      if (this.token) {
        await fetch(`${API_BASE_URL}/auth/logout`, {
          method: 'POST',
          headers: this.getAuthHeaders()
        });
      }
    } catch (error) {
      console.error('Logout error:', error);
    } finally {
      // Clear local storage regardless of API call success
      this.token = null;
      this.refreshToken = null;
      this.user = null;
      localStorage.removeItem('auth_token');
      localStorage.removeItem('refresh_token');
      localStorage.removeItem('user');
    }
  }

  // Refresh access token
  async refreshAccessToken() {
    try {
      if (!this.refreshToken) {
        throw new Error('No refresh token available');
      }

      const response = await fetch(`${API_BASE_URL}/auth/refresh`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh_token: this.refreshToken })
      });

      const data = await this.handleResponse(response);
      
      // Update tokens
      this.token = data.access_token;
      this.refreshToken = data.refresh_token;
      
      localStorage.setItem('auth_token', this.token);
      localStorage.setItem('refresh_token', this.refreshToken);
      
      return data;
    } catch (error) {
      // If refresh fails, logout user
      await this.logout();
      throw error;
    }
  }

  // Get current user info
  async getCurrentUser() {
    try {
      const response = await fetch(`${API_BASE_URL}/auth/me`, {
        headers: this.getAuthHeaders()
      });

      const data = await this.handleResponse(response);
      this.user = data.user;
      localStorage.setItem('user', JSON.stringify(this.user));
      
      return data;
    } catch (error) {
      if (error.message.includes('401') || error.message.includes('expired')) {
        try {
          await this.refreshAccessToken();
          return this.getCurrentUser(); // Retry with new token
        } catch (refreshError) {
          throw refreshError;
        }
      }
      throw error;
    }
  }

  // Change password
  async changePassword(currentPassword, newPassword) {
    try {
      const response = await fetch(`${API_BASE_URL}/auth/change-password`, {
        method: 'POST',
        headers: this.getAuthHeaders(),
        body: JSON.stringify({
          current_password: currentPassword,
          new_password: newPassword
        })
      });

      return this.handleResponse(response);
    } catch (error) {
      if (error.message.includes('401') || error.message.includes('expired')) {
        try {
          await this.refreshAccessToken();
          return this.changePassword(currentPassword, newPassword);
        } catch (refreshError) {
          throw refreshError;
        }
      }
      throw error;
    }
  }

  // Check permissions
  async checkPermissions(permissions) {
    try {
      const response = await fetch(`${API_BASE_URL}/auth/permissions/check`, {
        method: 'POST',
        headers: this.getAuthHeaders(),
        body: JSON.stringify({ permissions })
      });

      return this.handleResponse(response);
    } catch (error) {
      if (error.message.includes('401') || error.message.includes('expired')) {
        try {
          await this.refreshAccessToken();
          return this.checkPermissions(permissions);
        } catch (refreshError) {
          throw refreshError;
        }
      }
      throw error;
    }
  }

  // Get user sessions
  async getUserSessions() {
    try {
      const response = await fetch(`${API_BASE_URL}/auth/sessions`, {
        headers: this.getAuthHeaders()
      });

      return this.handleResponse(response);
    } catch (error) {
      if (error.message.includes('401') || error.message.includes('expired')) {
        try {
          await this.refreshAccessToken();
          return this.getUserSessions();
        } catch (refreshError) {
          throw refreshError;
        }
      }
      throw error;
    }
  }

  // Revoke session
  async revokeSession(sessionId) {
    try {
      const response = await fetch(`${API_BASE_URL}/auth/sessions/${sessionId}`, {
        method: 'DELETE',
        headers: this.getAuthHeaders()
      });

      return this.handleResponse(response);
    } catch (error) {
      if (error.message.includes('401') || error.message.includes('expired')) {
        try {
          await this.refreshAccessToken();
          return this.revokeSession(sessionId);
        } catch (refreshError) {
          throw refreshError;
        }
      }
      throw error;
    }
  }

  // Utility methods
  isAuthenticated() {
    return !!this.token && !!this.user;
  }

  getUser() {
    return this.user;
  }

  hasPermission(permission) {
    return this.user?.permissions?.includes(permission) || false;
  }

  hasRole(role) {
    return this.user?.roles?.some(r => r.name === role) || false;
  }

  getUserRoles() {
    return this.user?.roles || [];
  }

  getUserPermissions() {
    return this.user?.permissions || [];
  }
}

// Create and export singleton instance
const authService = new AuthService();
export default authService;

