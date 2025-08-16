/**
 * Main Layout Component
 * Provides consistent layout structure for authenticated pages
 */

import React from 'react';
import { Outlet } from 'react-router-dom';
import Navbar from './Navbar.jsx';
import { useAuth } from '../../contexts/AuthContext.jsx';

const Layout = ({ children }) => {
  const { isAuthenticated } = useAuth();

  if (!isAuthenticated) {
    return children || <Outlet />;
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      
      <main className="flex-1">
        <div className="max-w-7xl mx-auto py-6 px-4 sm:px-6 lg:px-8">
          {children || <Outlet />}
        </div>
      </main>
      
      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 mt-auto">
        <div className="max-w-7xl mx-auto py-4 px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center text-sm text-gray-500">
            <div>
              © 2025 Reprotech Platform. All rights reserved.
            </div>
            <div className="flex space-x-4">
              <span>Version 1.0.0</span>
              <span>•</span>
              <span>Authentication System</span>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default Layout;

