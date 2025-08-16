/**
 * User Management Service
 * Handles all user management API calls
 */

import authService from './authService.js';

const API_BASE_URL = 'http://localhost:5001/api';

class UserService {
  // Handle API responses with automatic token refresh
  async makeAuthenticatedRequest(url, options = {}) {
    try {
      const response = await fetch(url, {
        ...options,
        headers: {
          ...authService.getAuthHeaders(),
          ...options.headers
        }
      });

      if (!response.ok) {
        const error = await response.json().catch(() => ({ error: 'Network error' }));
        throw new Error(error.error || `HTTP ${response.status}`);
      }

      return response.json();
    } catch (error) {
      if (error.message.includes('401') || error.message.includes('expired')) {
        try {
          await authService.refreshAccessToken();
          // Retry the request with new token
          const retryResponse = await fetch(url, {
            ...options,
            headers: {
              ...authService.getAuthHeaders(),
              ...options.headers
            }
          });

          if (!retryResponse.ok) {
            const retryError = await retryResponse.json().catch(() => ({ error: 'Network error' }));
            throw new Error(retryError.error || `HTTP ${retryResponse.status}`);
          }

          return retryResponse.json();
        } catch (refreshError) {
          throw refreshError;
        }
      }
      throw error;
    }
  }

  // Get all users with pagination and filtering
  async getUsers(params = {}) {
    const queryParams = new URLSearchParams();
    
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== '') {
        queryParams.append(key, value);
      }
    });

    const url = `${API_BASE_URL}/users${queryParams.toString() ? `?${queryParams.toString()}` : ''}`;
    return this.makeAuthenticatedRequest(url);
  }

  // Get specific user by ID
  async getUser(userId) {
    return this.makeAuthenticatedRequest(`${API_BASE_URL}/users/${userId}`);
  }

  // Create new user
  async createUser(userData) {
    return this.makeAuthenticatedRequest(`${API_BASE_URL}/users`, {
      method: 'POST',
      body: JSON.stringify(userData)
    });
  }

  // Update existing user
  async updateUser(userId, userData) {
    return this.makeAuthenticatedRequest(`${API_BASE_URL}/users/${userId}`, {
      method: 'PUT',
      body: JSON.stringify(userData)
    });
  }

  // Delete user (soft delete)
  async deleteUser(userId) {
    return this.makeAuthenticatedRequest(`${API_BASE_URL}/users/${userId}`, {
      method: 'DELETE'
    });
  }

  // Reset user password (admin only)
  async resetUserPassword(userId, newPassword = null) {
    const body = newPassword ? { new_password: newPassword } : {};
    return this.makeAuthenticatedRequest(`${API_BASE_URL}/users/${userId}/reset-password`, {
      method: 'POST',
      body: JSON.stringify(body)
    });
  }

  // Unlock user account (admin only)
  async unlockUser(userId) {
    return this.makeAuthenticatedRequest(`${API_BASE_URL}/users/${userId}/unlock`, {
      method: 'POST'
    });
  }

  // Get user analytics
  async getUserAnalytics() {
    return this.makeAuthenticatedRequest(`${API_BASE_URL}/users/analytics`);
  }

  // Get all roles
  async getRoles(includePermissions = false) {
    const url = `${API_BASE_URL}/roles${includePermissions ? '?include_permissions=true' : ''}`;
    return this.makeAuthenticatedRequest(url);
  }

  // Get specific role by ID
  async getRole(roleId) {
    return this.makeAuthenticatedRequest(`${API_BASE_URL}/roles/${roleId}`);
  }

  // Create new role
  async createRole(roleData) {
    return this.makeAuthenticatedRequest(`${API_BASE_URL}/roles`, {
      method: 'POST',
      body: JSON.stringify(roleData)
    });
  }

  // Update existing role
  async updateRole(roleId, roleData) {
    return this.makeAuthenticatedRequest(`${API_BASE_URL}/roles/${roleId}`, {
      method: 'PUT',
      body: JSON.stringify(roleData)
    });
  }

  // Delete role
  async deleteRole(roleId) {
    return this.makeAuthenticatedRequest(`${API_BASE_URL}/roles/${roleId}`, {
      method: 'DELETE'
    });
  }

  // Get all permissions grouped by module
  async getPermissions() {
    return this.makeAuthenticatedRequest(`${API_BASE_URL}/permissions`);
  }

  // Create new permission (system admin only)
  async createPermission(permissionData) {
    return this.makeAuthenticatedRequest(`${API_BASE_URL}/permissions`, {
      method: 'POST',
      body: JSON.stringify(permissionData)
    });
  }

  // Get users assigned to a specific role
  async getRoleUsers(roleId) {
    return this.makeAuthenticatedRequest(`${API_BASE_URL}/roles/${roleId}/users`);
  }

  // Get role analytics
  async getRoleAnalytics() {
    return this.makeAuthenticatedRequest(`${API_BASE_URL}/roles/analytics`);
  }

  // Get audit logs with pagination and filtering
  async getAuditLogs(params = {}) {
    const queryParams = new URLSearchParams();
    
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== '') {
        queryParams.append(key, value);
      }
    });

    const url = `${API_BASE_URL}/audit-logs${queryParams.toString() ? `?${queryParams.toString()}` : ''}`;
    return this.makeAuthenticatedRequest(url);
  }

  // Get specific audit log by ID
  async getAuditLog(logId) {
    return this.makeAuthenticatedRequest(`${API_BASE_URL}/audit-logs/${logId}`);
  }

  // Get audit analytics
  async getAuditAnalytics(days = 30) {
    return this.makeAuthenticatedRequest(`${API_BASE_URL}/audit-logs/analytics?days=${days}`);
  }

  // Export audit logs to CSV
  async exportAuditLogs(params = {}) {
    const queryParams = new URLSearchParams();
    
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== '') {
        queryParams.append(key, value);
      }
    });

    const url = `${API_BASE_URL}/audit-logs/export${queryParams.toString() ? `?${queryParams.toString()}` : ''}`;
    
    try {
      const response = await fetch(url, {
        headers: authService.getAuthHeaders()
      });

      if (!response.ok) {
        const error = await response.json().catch(() => ({ error: 'Export failed' }));
        throw new Error(error.error || `HTTP ${response.status}`);
      }

      // Return blob for download
      const blob = await response.blob();
      const filename = response.headers.get('Content-Disposition')?.split('filename=')[1] || 'audit_logs.csv';
      
      return { blob, filename };
    } catch (error) {
      if (error.message.includes('401') || error.message.includes('expired')) {
        try {
          await authService.refreshAccessToken();
          return this.exportAuditLogs(params); // Retry with new token
        } catch (refreshError) {
          throw refreshError;
        }
      }
      throw error;
    }
  }

  // Cleanup old audit logs (system admin only)
  async cleanupAuditLogs(daysToKeep = 365) {
    return this.makeAuthenticatedRequest(`${API_BASE_URL}/audit-logs/cleanup`, {
      method: 'POST',
      body: JSON.stringify({ days_to_keep: daysToKeep })
    });
  }

  // Utility methods for common operations
  async searchUsers(searchTerm, filters = {}) {
    return this.getUsers({
      search: searchTerm,
      ...filters,
      per_page: 50
    });
  }

  async getUsersByRole(roleName) {
    return this.getUsers({
      role: roleName,
      per_page: 100
    });
  }

  async getUsersByDepartment(department) {
    return this.getUsers({
      department: department,
      per_page: 100
    });
  }

  async getActiveUsers() {
    return this.getUsers({
      status: 'active',
      per_page: 100
    });
  }

  // Download helper for audit logs export
  downloadFile(blob, filename) {
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);
  }
}

// Create and export singleton instance
const userService = new UserService();
export default userService;

