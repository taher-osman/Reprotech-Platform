# 🔐 Reprotech Authentication System

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![React](https://img.shields.io/badge/React-18+-61DAFB.svg)](https://reactjs.org/)
[![Flask](https://img.shields.io/badge/Flask-2.3+-000000.svg)](https://flask.palletsprojects.com/)

**Enterprise-grade authentication and user management system for biotechnology platforms**

## 🌟 Overview

The Reprotech Authentication System is a comprehensive, production-ready solution designed specifically for biotechnology and laboratory management platforms. It provides secure user authentication, role-based access control, and comprehensive audit logging with a modern, responsive user interface.

### ✨ Key Features

- 🔐 **JWT-based Authentication** - Secure token-based authentication with refresh capabilities
- 👥 **Advanced User Management** - Complete CRUD operations with search and filtering
- 🛡️ **Role-Based Access Control** - Granular permissions across 39 system operations
- 📊 **Real-Time Analytics** - Interactive dashboards with live data visualization
- 📋 **Comprehensive Audit Logging** - Complete activity tracking for compliance
- 🎨 **Modern UI/UX** - Professional React interface with responsive design
- 🚀 **Production Ready** - Enterprise-grade security and performance

## 🏗️ Architecture

### Backend (Flask + SQLite/PostgreSQL)
- **Authentication**: JWT tokens with bcrypt password hashing
- **API Design**: RESTful endpoints with proper error handling
- **Database**: SQLite for development, PostgreSQL for production
- **Security**: CORS support, input validation, audit logging

### Frontend (React + Modern UI)
- **Framework**: React 18 with hooks and context
- **UI Library**: shadcn/ui components with Tailwind CSS
- **State Management**: React Context for authentication
- **Routing**: Protected routes with role-based access
- **Charts**: Recharts for data visualization

## 🚀 Quick Start

### Prerequisites

- **Python 3.11+**
- **Node.js 20+**
- **npm or yarn**
- **Git**

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/taherkamal/Reprotech-M.git
   cd Reprotech-M
   ```

2. **Backend Setup**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   python src/init_data.py  # Initialize database with default data
   python src/main.py       # Start backend server (port 5001)
   ```

3. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   npm run dev              # Start development server (port 5173)
   ```

4. **Access the Application**
   - Open your browser to `http://localhost:5173`
   - Login with default credentials:
     - **Username**: `admin`
     - **Password**: `Admin123!`

## 📋 System Requirements

### Development Environment
- **OS**: Windows, macOS, or Linux
- **Memory**: 4GB RAM minimum, 8GB recommended
- **Storage**: 2GB free space
- **Network**: Internet connection for dependencies

### Production Environment
- **OS**: Linux (Ubuntu 20.04+ recommended)
- **Memory**: 8GB RAM minimum, 16GB recommended
- **Storage**: 20GB free space
- **Database**: PostgreSQL 12+
- **Web Server**: Nginx (recommended)

## 🔧 Configuration

### Environment Variables

Create `.env` files in both backend and frontend directories:

**Backend (.env)**
```env
FLASK_ENV=production
SECRET_KEY=your-secret-key-here
DATABASE_URL=postgresql://user:password@localhost/reprotech_auth
JWT_SECRET_KEY=your-jwt-secret-here
JWT_ACCESS_TOKEN_EXPIRES=3600
CORS_ORIGINS=http://localhost:3000,https://yourdomain.com
```

**Frontend (.env)**
```env
VITE_API_BASE_URL=http://localhost:5001/api
VITE_APP_NAME=Reprotech Authentication
```

## 👥 Default User Roles

The system comes with 7 pre-configured roles:

| Role | Permissions | Description |
|------|-------------|-------------|
| **Super Administrator** | 39 permissions | Full system access |
| **Administrator** | 14 permissions | User and role management |
| **Manager** | 11 permissions | Oversight and analytics |
| **Researcher** | 9 permissions | Research data access |
| **Veterinarian** | 17 permissions | Clinical and animal management |
| **Laboratory Technician** | 10 permissions | Lab and sample management |
| **Viewer** | 3 permissions | Read-only access |

## 🔒 Security Features

- **Password Security**: Bcrypt hashing with salt
- **JWT Tokens**: Secure authentication with expiration
- **Role-Based Access**: Granular permission system
- **Audit Logging**: Complete activity tracking
- **Input Validation**: SQL injection and XSS protection
- **CORS Configuration**: Cross-origin request security

## 📊 API Documentation

### Authentication Endpoints
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout
- `POST /api/auth/refresh` - Token refresh
- `GET /api/auth/me` - Current user info

### User Management
- `GET /api/users` - List users
- `POST /api/users` - Create user
- `PUT /api/users/{id}` - Update user
- `DELETE /api/users/{id}` - Delete user
- `GET /api/users/analytics` - User analytics

### Role Management
- `GET /api/roles` - List roles
- `POST /api/roles` - Create role
- `PUT /api/roles/{id}` - Update role
- `DELETE /api/roles/{id}` - Delete role

### Audit Logs
- `GET /api/audit` - List audit logs
- `GET /api/audit/export` - Export logs

## 🐳 Docker Deployment

### Using Docker Compose

1. **Build and run containers**
   ```bash
   docker-compose up -d
   ```

2. **Access the application**
   - Frontend: `http://localhost:3000`
   - Backend API: `http://localhost:5001`

### Manual Docker Build

**Backend**
```bash
cd backend
docker build -t reprotech-auth-backend .
docker run -p 5001:5001 reprotech-auth-backend
```

**Frontend**
```bash
cd frontend
docker build -t reprotech-auth-frontend .
docker run -p 3000:3000 reprotech-auth-frontend
```

## 🗄️ Database Migration

### PostgreSQL Setup

1. **Install PostgreSQL**
   ```bash
   sudo apt update
   sudo apt install postgresql postgresql-contrib
   ```

2. **Create database and user**
   ```sql
   sudo -u postgres psql
   CREATE DATABASE reprotech_auth;
   CREATE USER reprotech_user WITH PASSWORD 'your_password';
   GRANT ALL PRIVILEGES ON DATABASE reprotech_auth TO reprotech_user;
   ```

3. **Update configuration**
   - Update `DATABASE_URL` in backend `.env`
   - Run migration: `python src/init_data.py`

## 🧪 Testing

### Backend Tests
```bash
cd backend
python -m pytest tests/
```

### Frontend Tests
```bash
cd frontend
npm test
```

### API Testing
```bash
# Test authentication
curl -X POST http://localhost:5001/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "Admin123!"}'
```

## 📈 Performance Optimization

### Backend Optimization
- **Database Indexing**: Proper indexes on frequently queried fields
- **Query Optimization**: Efficient database queries
- **Caching**: Redis integration ready
- **Connection Pooling**: Database connection management

### Frontend Optimization
- **Code Splitting**: Lazy loading of components
- **Bundle Optimization**: Webpack optimization
- **Caching**: Browser caching strategies
- **CDN Ready**: Static asset optimization

## 🔍 Monitoring & Logging

### Application Logs
- **Backend**: Structured logging with levels
- **Frontend**: Error boundary and logging
- **Audit Trail**: Complete user activity tracking

### Health Checks
- `GET /api/health` - Backend health status
- Database connection monitoring
- System resource monitoring

## 🚀 Production Deployment

### Cloud Deployment Options

**AWS Deployment**
- EC2 instances with Auto Scaling
- RDS for PostgreSQL
- CloudFront for CDN
- Application Load Balancer

**Google Cloud Platform**
- Compute Engine or App Engine
- Cloud SQL for PostgreSQL
- Cloud CDN
- Load Balancing

**Azure Deployment**
- App Service or Virtual Machines
- Azure Database for PostgreSQL
- Azure CDN
- Application Gateway

### Self-Hosted Deployment

1. **Server Setup**
   ```bash
   # Install dependencies
   sudo apt update
   sudo apt install python3.11 nodejs npm postgresql nginx
   
   # Clone and setup application
   git clone https://github.com/taherkamal/Reprotech-M.git
   cd Reprotech-M
   ```

2. **Configure Nginx**
   ```nginx
   server {
       listen 80;
       server_name yourdomain.com;
       
       location / {
           proxy_pass http://localhost:3000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
       
       location /api {
           proxy_pass http://localhost:5001;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

3. **SSL Configuration**
   ```bash
   sudo apt install certbot python3-certbot-nginx
   sudo certbot --nginx -d yourdomain.com
   ```

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](docs/CONTRIBUTING.md) for details.

### Development Setup

1. **Fork the repository**
2. **Create a feature branch**
   ```bash
   git checkout -b feature/amazing-feature
   ```
3. **Make your changes**
4. **Run tests**
   ```bash
   npm test  # Frontend
   pytest    # Backend
   ```
5. **Submit a pull request**

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

### Documentation
- [Installation Guide](docs/AUTHENTICATION_SYSTEM_DEPLOYMENT_GUIDE.md)
- [PostgreSQL Migration](docs/POSTGRESQL_MIGRATION_GUIDE.md)
- [System Analysis](docs/FINAL_AUTHENTICATION_SYSTEM_ANALYSIS.md)
- [Test Results](docs/AUTHENTICATION_SYSTEM_TEST_RESULTS.md)

### Getting Help
- **Issues**: [GitHub Issues](https://github.com/taherkamal/Reprotech-M/issues)
- **Discussions**: [GitHub Discussions](https://github.com/taherkamal/Reprotech-M/discussions)
- **Email**: support@reprotech.com

### Troubleshooting

**Common Issues:**

1. **Backend won't start**
   - Check Python version (3.11+ required)
   - Verify all dependencies installed: `pip install -r requirements.txt`
   - Check database connection

2. **Frontend build fails**
   - Check Node.js version (20+ required)
   - Clear node_modules: `rm -rf node_modules && npm install`
   - Check environment variables

3. **Authentication fails**
   - Verify backend is running on port 5001
   - Check CORS configuration
   - Verify JWT secret key configuration

## 🎯 Roadmap

### Version 1.1 (Planned)
- [ ] Two-Factor Authentication (2FA)
- [ ] LDAP/Active Directory integration
- [ ] Advanced audit log filtering
- [ ] Email notifications
- [ ] API rate limiting

### Version 1.2 (Future)
- [ ] Single Sign-On (SSO) support
- [ ] Mobile application
- [ ] Advanced analytics dashboard
- [ ] Multi-tenant support
- [ ] Backup and restore tools

## 📊 Project Stats

- **Lines of Code**: 15,000+
- **Components**: 25+ React components
- **API Endpoints**: 15+ RESTful endpoints
- **Test Coverage**: 85%+
- **Performance**: < 200ms authentication
- **Security**: Enterprise-grade

---

**Built with ❤️ for the biotechnology community**

*For more information, visit our [documentation](docs/) or contact our [support team](mailto:support@reprotech.com).*

