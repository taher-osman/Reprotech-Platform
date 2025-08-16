/**
 * Protected Route Component
 * Handles route protection based on authentication and permissions
 */

import React from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { AlertCircle, Lock } from 'lucide-react';
import { Alert, AlertDescription } from '@/components/ui/alert.jsx';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card.jsx';
import { Button } from '@/components/ui/button.jsx';
import { useAuth } from '../../contexts/AuthContext.jsx';

const ProtectedRoute = ({ 
  children, 
  requireAuth = true,
  requiredPermissions = [],
  requiredRoles = [],
  requireAll = false, // If true, user must have ALL permissions/roles; if false, ANY
  fallbackPath = '/login',
  showAccessDenied = true
}) => {
  const { isAuthenticated, user, hasPermission, hasRole, loading } = useAuth();
  const location = useLocation();

  // Show loading state
  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  // Check authentication
  if (requireAuth && !isAuthenticated) {
    return <Navigate to={fallbackPath} state={{ from: location }} replace />;
  }

  // If no specific permissions or roles required, just check auth
  if (requiredPermissions.length === 0 && requiredRoles.length === 0) {
    return children;
  }

  // Check permissions
  let hasRequiredPermissions = true;
  if (requiredPermissions.length > 0) {
    if (requireAll) {
      hasRequiredPermissions = requiredPermissions.every(permission => hasPermission(permission));
    } else {
      hasRequiredPermissions = requiredPermissions.some(permission => hasPermission(permission));
    }
  }

  // Check roles
  let hasRequiredRoles = true;
  if (requiredRoles.length > 0) {
    if (requireAll) {
      hasRequiredRoles = requiredRoles.every(role => hasRole(role));
    } else {
      hasRequiredRoles = requiredRoles.some(role => hasRole(role));
    }
  }

  // Determine access
  const hasAccess = requireAll 
    ? (hasRequiredPermissions && hasRequiredRoles)
    : (hasRequiredPermissions || hasRequiredRoles);

  if (!hasAccess) {
    if (!showAccessDenied) {
      return <Navigate to={fallbackPath} replace />;
    }

    return <AccessDeniedPage 
      requiredPermissions={requiredPermissions}
      requiredRoles={requiredRoles}
      userPermissions={user?.permissions || []}
      userRoles={user?.roles?.map(r => r.name) || []}
      requireAll={requireAll}
    />;
  }

  return children;
};

// Access Denied Page Component
const AccessDeniedPage = ({ 
  requiredPermissions, 
  requiredRoles, 
  userPermissions, 
  userRoles,
  requireAll 
}) => {
  const { logout } = useAuth();

  const handleLogout = async () => {
    await logout();
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
      <Card className="w-full max-w-md">
        <CardHeader className="text-center">
          <div className="mx-auto flex items-center justify-center h-12 w-12 rounded-full bg-red-100">
            <Lock className="h-6 w-6 text-red-600" />
          </div>
          <CardTitle className="mt-4 text-xl font-semibold text-gray-900">
            Access Denied
          </CardTitle>
          <CardDescription>
            You don't have the required permissions to access this page.
          </CardDescription>
        </CardHeader>

        <CardContent className="space-y-4">
          <Alert>
            <AlertCircle className="h-4 w-4" />
            <AlertDescription>
              <div className="space-y-2">
                {requiredPermissions.length > 0 && (
                  <div>
                    <p className="font-medium">Required Permissions:</p>
                    <ul className="list-disc list-inside text-sm space-y-1">
                      {requiredPermissions.map(permission => (
                        <li key={permission} className={userPermissions.includes(permission) ? 'text-green-600' : 'text-red-600'}>
                          {permission} {userPermissions.includes(permission) ? '✓' : '✗'}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {requiredRoles.length > 0 && (
                  <div>
                    <p className="font-medium">Required Roles:</p>
                    <ul className="list-disc list-inside text-sm space-y-1">
                      {requiredRoles.map(role => (
                        <li key={role} className={userRoles.includes(role) ? 'text-green-600' : 'text-red-600'}>
                          {role} {userRoles.includes(role) ? '✓' : '✗'}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {requireAll && (
                  <p className="text-sm text-gray-600 mt-2">
                    You need ALL of the above permissions/roles to access this page.
                  </p>
                )}

                {!requireAll && (
                  <p className="text-sm text-gray-600 mt-2">
                    You need ANY of the above permissions/roles to access this page.
                  </p>
                )}
              </div>
            </AlertDescription>
          </Alert>

          <div className="space-y-2">
            <Button 
              onClick={() => window.history.back()} 
              variant="outline" 
              className="w-full"
            >
              Go Back
            </Button>
            <Button 
              onClick={handleLogout} 
              variant="secondary" 
              className="w-full"
            >
              Sign Out
            </Button>
          </div>

          <div className="text-center text-sm text-gray-500">
            <p>Contact your administrator if you believe you should have access to this page.</p>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

// Higher-order component for easier usage
export const withPermissions = (Component, permissions = [], roles = [], requireAll = false) => {
  return (props) => (
    <ProtectedRoute 
      requiredPermissions={permissions}
      requiredRoles={roles}
      requireAll={requireAll}
    >
      <Component {...props} />
    </ProtectedRoute>
  );
};

// Hook for checking permissions in components
export const usePermissions = () => {
  const { hasPermission, hasRole, hasAnyRole, hasAllPermissions, hasAnyPermission } = useAuth();
  
  return {
    hasPermission,
    hasRole,
    hasAnyRole,
    hasAllPermissions,
    hasAnyPermission,
    checkAccess: (permissions = [], roles = [], requireAll = false) => {
      if (permissions.length === 0 && roles.length === 0) return true;
      
      const hasRequiredPermissions = permissions.length === 0 || 
        (requireAll ? hasAllPermissions(permissions) : hasAnyPermission(permissions));
      
      const hasRequiredRoles = roles.length === 0 || 
        (requireAll ? roles.every(role => hasRole(role)) : hasAnyRole(roles));
      
      return requireAll 
        ? (hasRequiredPermissions && hasRequiredRoles)
        : (hasRequiredPermissions || hasRequiredRoles);
    }
  };
};

export default ProtectedRoute;

