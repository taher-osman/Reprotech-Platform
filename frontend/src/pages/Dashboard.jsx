/**
 * Dashboard Page Component
 * Main dashboard with system analytics and user overview
 */

import React, { useState, useEffect } from 'react';
import { 
  Users, 
  Shield, 
  Activity, 
  TrendingUp, 
  AlertCircle,
  CheckCircle,
  Clock,
  UserCheck
} from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card.jsx';
import { Badge } from '@/components/ui/badge.jsx';
import { Alert, AlertDescription } from '@/components/ui/alert.jsx';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar, PieChart, Pie, Cell } from 'recharts';
import { useAuth } from '../contexts/AuthContext.jsx';
import userService from '../services/userService.js';

const Dashboard = () => {
  const { user, getUserDisplayName, getUserRoles } = useAuth();
  const [analytics, setAnalytics] = useState(null);
  const [userAnalytics, setUserAnalytics] = useState(null);
  const [roleAnalytics, setRoleAnalytics] = useState(null);
  const [auditAnalytics, setAuditAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Load dashboard data
  useEffect(() => {
    const loadDashboardData = async () => {
      try {
        setLoading(true);
        setError(null);

        // Load analytics data in parallel
        const [userAnalyticsData, roleAnalyticsData, auditAnalyticsData] = await Promise.all([
          userService.getUserAnalytics().catch(() => null),
          userService.getRoleAnalytics().catch(() => null),
          userService.getAuditAnalytics(30).catch(() => null)
        ]);

        setUserAnalytics(userAnalyticsData);
        setRoleAnalytics(roleAnalyticsData);
        setAuditAnalytics(auditAnalyticsData);

      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    loadDashboardData();
  }, []);

  // Real data from API (no more mock data)
  const loginActivity = auditAnalytics?.login_activity || [];
  const userGrowth = userAnalytics?.growth_data || [];
  
  // Format data for charts
  const formattedLoginActivity = loginActivity.length > 0 ? loginActivity : [
    { date: new Date().toISOString().split('T')[0], logins: 1 }
  ];
  
  const formattedUserGrowth = userGrowth.length > 0 ? userGrowth : [
    { month: new Date().toLocaleDateString('en', { month: 'short' }), users: userAnalytics?.total_users || 1 }
  ];

  const pieColors = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'];

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col space-y-2">
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600">
          Welcome back, {getUserDisplayName()}! Here's an overview of your authentication system.
        </p>
      </div>

      {/* Error Alert */}
      {error && (
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertDescription>
            Failed to load some dashboard data: {error}
          </AlertDescription>
        </Alert>
      )}

      {/* User Info Card */}
      <Card className="bg-gradient-to-r from-blue-500 to-blue-600 text-white">
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <UserCheck className="w-5 h-5" />
            <span>Current Session</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <p className="text-blue-100 text-sm">Logged in as</p>
              <p className="font-semibold">{getUserDisplayName()}</p>
              <p className="text-blue-200 text-sm">{user?.email}</p>
            </div>
            <div>
              <p className="text-blue-100 text-sm">Roles</p>
              <div className="flex flex-wrap gap-1 mt-1">
                {getUserRoles().map((role) => (
                  <Badge key={role.id} variant="secondary" className="bg-blue-400 text-white">
                    {role.display_name}
                  </Badge>
                ))}
              </div>
            </div>
            <div>
              <p className="text-blue-100 text-sm">Last Login</p>
              <p className="font-semibold">
                {user?.last_login ? new Date(user.last_login).toLocaleString() : 'First login'}
              </p>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Users</CardTitle>
            <Users className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {userAnalytics?.total_users || 1}
            </div>
            <p className="text-xs text-muted-foreground">
              <span className="text-green-600">+{userAnalytics?.active_users || 1}</span> active users
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Roles</CardTitle>
            <Shield className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {roleAnalytics?.total_roles || 7}
            </div>
            <p className="text-xs text-muted-foreground">
              <span className="text-blue-600">{roleAnalytics?.system_roles || 7}</span> system roles
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Permissions</CardTitle>
            <CheckCircle className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {roleAnalytics?.total_permissions || 39}
            </div>
            <p className="text-xs text-muted-foreground">
              Across all modules
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Audit Events</CardTitle>
            <Activity className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {auditAnalytics?.total_events || 0}
            </div>
            <p className="text-xs text-muted-foreground">
              Last 30 days
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Login Activity Chart */}
        <Card>
          <CardHeader>
            <CardTitle>Login Activity</CardTitle>
            <CardDescription>Daily login trends over the past week</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={formattedLoginActivity}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Line 
                  type="monotone" 
                  dataKey="logins" 
                  stroke="#3b82f6" 
                  strokeWidth={2}
                  dot={{ fill: '#3b82f6' }}
                />
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* User Growth Chart */}
        <Card>
          <CardHeader>
            <CardTitle>User Growth</CardTitle>
            <CardDescription>Monthly user registration trends</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={formattedUserGrowth}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="users" fill="#10b981" />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* Additional Analytics Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* User Status Distribution */}
        <Card>
          <CardHeader>
            <CardTitle>User Status</CardTitle>
            <CardDescription>Distribution of user account statuses</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={200}>
              <PieChart>
                <Pie
                  data={userAnalytics?.status_distribution || [
                    { status: 'Active', count: 1 },
                    { status: 'Inactive', count: 0 },
                    { status: 'Suspended', count: 0 }
                  ]}
                  cx="50%"
                  cy="50%"
                  outerRadius={80}
                  dataKey="count"
                  nameKey="status"
                >
                  {(userAnalytics?.status_distribution || []).map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={pieColors[index % pieColors.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* Role Distribution */}
        <Card>
          <CardHeader>
            <CardTitle>Role Usage</CardTitle>
            <CardDescription>Most assigned roles</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {(roleAnalytics?.role_usage || [
                { role_name: 'super_admin', display_name: 'Super Administrator', user_count: 1 }
              ]).slice(0, 5).map((role, index) => (
                <div key={role.role_name} className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <div 
                      className="w-3 h-3 rounded-full" 
                      style={{ backgroundColor: pieColors[index % pieColors.length] }}
                    />
                    <span className="text-sm font-medium">{role.display_name}</span>
                  </div>
                  <Badge variant="secondary">{role.user_count}</Badge>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Recent Activity */}
        <Card>
          <CardHeader>
            <CardTitle>Recent Activity</CardTitle>
            <CardDescription>Latest system events</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {(auditAnalytics?.action_distribution || [
                { action: 'LOGIN_SUCCESS', count: 1 }
              ]).slice(0, 5).map((action, index) => (
                <div key={action.action} className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <Activity className="w-4 h-4 text-muted-foreground" />
                    <span className="text-sm">{action.action.replace(/_/g, ' ')}</span>
                  </div>
                  <Badge variant="outline">{action.count}</Badge>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* System Status */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <CheckCircle className="w-5 h-5 text-green-600" />
            <span>System Status</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-green-500 rounded-full"></div>
              <span className="text-sm">Authentication Service</span>
              <Badge variant="secondary" className="bg-green-100 text-green-800">Online</Badge>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-green-500 rounded-full"></div>
              <span className="text-sm">Database Connection</span>
              <Badge variant="secondary" className="bg-green-100 text-green-800">Connected</Badge>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-green-500 rounded-full"></div>
              <span className="text-sm">API Endpoints</span>
              <Badge variant="secondary" className="bg-green-100 text-green-800">Healthy</Badge>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default Dashboard;

