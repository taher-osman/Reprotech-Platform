import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext.jsx';
import Layout from './components/layout/Layout.jsx';
import LoginForm from './components/auth/LoginForm.jsx';
import ProtectedRoute from './components/auth/ProtectedRoute.jsx';
import Dashboard from './pages/Dashboard.jsx';
import Users from './pages/Users.jsx';
import Roles from './pages/SimpleRoles.jsx';
import AuditLogs from './pages/SimpleAuditLogs.jsx';
import './App.css';

// Placeholder page component (will be implemented)
const Profile = () => (
  <div className="space-y-6">
    <h1 className="text-3xl font-bold text-gray-900">Profile</h1>
    <div className="bg-white p-6 rounded-lg shadow">
      <p className="text-gray-600">User profile interface will be implemented next.</p>
    </div>
  </div>
);

// Login page component
const LoginPage = () => {
  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-md w-full space-y-8">
        <div className="text-center">
          <div className="mx-auto h-12 w-12 bg-blue-600 rounded-lg flex items-center justify-center">
            <svg className="h-8 w-8 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
            </svg>
          </div>
          <h2 className="mt-6 text-3xl font-extrabold text-gray-900">
            Reprotech Authentication
          </h2>
          <p className="mt-2 text-sm text-gray-600">
            Secure access to the biotechnology management platform
          </p>
        </div>
        
        <LoginForm onSuccess={() => window.location.href = '/dashboard'} />
      </div>
    </div>
  );
};

function App() {
  return (
    <AuthProvider>
      <Router>
        <Routes>
          {/* Public routes */}
          <Route path="/login" element={<LoginPage />} />
          
          {/* Protected routes */}
          <Route path="/" element={<Layout />}>
            <Route index element={<Navigate to="/dashboard" replace />} />
            
            <Route 
              path="/dashboard" 
              element={
                <ProtectedRoute requiredPermissions={['dashboard.read']}>
                  <Dashboard />
                </ProtectedRoute>
              } 
            />
            
            <Route 
              path="/users" 
              element={
                <ProtectedRoute requiredPermissions={['users.read']}>
                  <Users />
                </ProtectedRoute>
              } 
            />
            
            <Route 
              path="/roles" 
              element={
                <ProtectedRoute requiredPermissions={['roles.read']}>
                  <Roles />
                </ProtectedRoute>
              } 
            />
            
            <Route 
              path="/audit" 
              element={
                <ProtectedRoute requiredPermissions={['audit.read']}>
                  <AuditLogs />
                </ProtectedRoute>
              } 
            />
            
            <Route 
              path="/profile" 
              element={
                <ProtectedRoute>
                  <Profile />
                </ProtectedRoute>
              } 
            />
            
            {/* Catch all route */}
            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Route>
        </Routes>
      </Router>
    </AuthProvider>
  );
}

export default App;

