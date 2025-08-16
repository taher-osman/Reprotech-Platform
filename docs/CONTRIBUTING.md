# 🤝 Contributing to Reprotech Authentication System

Thank you for your interest in contributing to the Reprotech Authentication System! This document provides guidelines and information for contributors.

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Development Workflow](#development-workflow)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Pull Request Process](#pull-request-process)
- [Issue Reporting](#issue-reporting)
- [Development Roadmap](#development-roadmap)

## 🤝 Code of Conduct

### Our Pledge

We are committed to making participation in our project a harassment-free experience for everyone, regardless of age, body size, disability, ethnicity, gender identity and expression, level of experience, nationality, personal appearance, race, religion, or sexual identity and orientation.

### Our Standards

**Positive behavior includes:**
- Using welcoming and inclusive language
- Being respectful of differing viewpoints and experiences
- Gracefully accepting constructive criticism
- Focusing on what is best for the community
- Showing empathy towards other community members

**Unacceptable behavior includes:**
- The use of sexualized language or imagery
- Trolling, insulting/derogatory comments, and personal or political attacks
- Public or private harassment
- Publishing others' private information without explicit permission

## 🚀 Getting Started

### Prerequisites

Before contributing, ensure you have:
- **Python 3.11+** installed
- **Node.js 20+** installed
- **Git** configured with your GitHub account
- **PostgreSQL** (for production testing)
- Basic knowledge of **Flask** and **React**

### Fork and Clone

1. **Fork the repository** on GitHub
2. **Clone your fork locally**
   ```bash
   git clone https://github.com/YOUR_USERNAME/Reprotech-M.git
   cd Reprotech-M
   ```
3. **Add upstream remote**
   ```bash
   git remote add upstream https://github.com/taherkamal/Reprotech-M.git
   ```

## 🔧 Development Setup

### Backend Setup

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # Development dependencies
   ```

4. **Initialize database**
   ```bash
   python src/init_data.py
   ```

5. **Start development server**
   ```bash
   python src/main.py
   ```

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start development server**
   ```bash
   npm run dev
   ```

### Environment Configuration

Create `.env` files for both backend and frontend:

**Backend `.env`**
```env
FLASK_ENV=development
SECRET_KEY=dev-secret-key
DATABASE_URL=sqlite:///reprotech_auth.db
JWT_SECRET_KEY=dev-jwt-secret
JWT_ACCESS_TOKEN_EXPIRES=3600
CORS_ORIGINS=http://localhost:5173
```

**Frontend `.env`**
```env
VITE_API_BASE_URL=http://localhost:5001/api
VITE_APP_NAME=Reprotech Authentication (Dev)
```

## 🔄 Development Workflow

### Branch Strategy

We use **Git Flow** branching model:

- **`main`** - Production-ready code
- **`develop`** - Integration branch for features
- **`feature/*`** - Feature development branches
- **`hotfix/*`** - Critical bug fixes
- **`release/*`** - Release preparation branches

### Creating a Feature Branch

1. **Update your local repository**
   ```bash
   git checkout develop
   git pull upstream develop
   ```

2. **Create feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
4. **Commit your changes**
   ```bash
   git add .
   git commit -m "feat: add your feature description"
   ```

5. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

### Commit Message Convention

We follow **Conventional Commits** specification:

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```bash
feat(auth): add two-factor authentication
fix(api): resolve user creation validation error
docs(readme): update installation instructions
test(auth): add unit tests for login endpoint
```

## 📏 Coding Standards

### Python (Backend)

**Style Guide:**
- Follow **PEP 8** style guide
- Use **Black** for code formatting
- Use **flake8** for linting
- Maximum line length: 88 characters

**Code Quality:**
```bash
# Format code
black src/

# Lint code
flake8 src/

# Type checking
mypy src/
```

**Best Practices:**
- Use type hints for function parameters and return values
- Write docstrings for all functions and classes
- Follow RESTful API design principles
- Implement proper error handling
- Use environment variables for configuration

**Example:**
```python
from typing import Dict, List, Optional
from flask import jsonify, request

def create_user(user_data: Dict[str, str]) -> Dict[str, any]:
    """
    Create a new user in the system.
    
    Args:
        user_data: Dictionary containing user information
        
    Returns:
        Dictionary with user creation result
        
    Raises:
        ValidationError: If user data is invalid
    """
    try:
        # Implementation here
        return {"success": True, "user_id": user.id}
    except Exception as e:
        return {"success": False, "error": str(e)}
```

### JavaScript/React (Frontend)

**Style Guide:**
- Use **ESLint** and **Prettier** for formatting
- Follow **Airbnb JavaScript Style Guide**
- Use **functional components** with hooks
- Prefer **arrow functions** for components

**Code Quality:**
```bash
# Lint code
npm run lint

# Format code
npm run format

# Type checking (if using TypeScript)
npm run type-check
```

**Best Practices:**
- Use meaningful component and variable names
- Implement proper error boundaries
- Use React hooks appropriately
- Optimize performance with useMemo and useCallback
- Follow accessibility guidelines (WCAG)

**Example:**
```jsx
import React, { useState, useEffect, useCallback } from 'react';
import { Button } from '@/components/ui/button';

const UserList = ({ onUserSelect }) => {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchUsers = useCallback(async () => {
    try {
      setLoading(true);
      const response = await userService.getUsers();
      setUsers(response.users);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchUsers();
  }, [fetchUsers]);

  if (loading) return <div>Loading...</div>;
  if (error) return <div>Error: {error}</div>;

  return (
    <div className="user-list">
      {users.map(user => (
        <Button
          key={user.id}
          onClick={() => onUserSelect(user)}
          variant="outline"
        >
          {user.username}
        </Button>
      ))}
    </div>
  );
};

export default UserList;
```

### Database

**Best Practices:**
- Use proper indexing for frequently queried fields
- Implement database migrations for schema changes
- Use transactions for data consistency
- Follow normalization principles
- Implement soft deletes for audit trails

## 🧪 Testing Guidelines

### Backend Testing

**Test Structure:**
```
tests/
├── unit/
│   ├── test_auth.py
│   ├── test_users.py
│   └── test_roles.py
├── integration/
│   ├── test_api_auth.py
│   └── test_api_users.py
└── fixtures/
    └── test_data.py
```

**Writing Tests:**
```python
import pytest
from src.main import create_app
from src.models.auth import User

@pytest.fixture
def client():
    app = create_app(testing=True)
    with app.test_client() as client:
        yield client

def test_user_login(client):
    """Test user login functionality."""
    response = client.post('/api/auth/login', json={
        'username': 'testuser',
        'password': 'testpass'
    })
    
    assert response.status_code == 200
    assert 'access_token' in response.json
```

**Running Tests:**
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src

# Run specific test file
pytest tests/unit/test_auth.py
```

### Frontend Testing

**Test Structure:**
```
src/
├── components/
│   └── __tests__/
│       └── UserList.test.jsx
├── pages/
│   └── __tests__/
│       └── Dashboard.test.jsx
└── services/
    └── __tests__/
        └── authService.test.js
```

**Writing Tests:**
```jsx
import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { AuthProvider } from '@/contexts/AuthContext';
import UserList from '../UserList';

const renderWithAuth = (component) => {
  return render(
    <AuthProvider>
      {component}
    </AuthProvider>
  );
};

describe('UserList', () => {
  test('renders user list correctly', async () => {
    renderWithAuth(<UserList onUserSelect={jest.fn()} />);
    
    await waitFor(() => {
      expect(screen.getByText('Loading...')).toBeInTheDocument();
    });
    
    // Add more assertions
  });
});
```

**Running Tests:**
```bash
# Run all tests
npm test

# Run with coverage
npm run test:coverage

# Run in watch mode
npm run test:watch
```

## 📝 Pull Request Process

### Before Submitting

1. **Ensure all tests pass**
   ```bash
   # Backend
   pytest
   
   # Frontend
   npm test
   ```

2. **Check code quality**
   ```bash
   # Backend
   black src/ && flake8 src/
   
   # Frontend
   npm run lint && npm run format
   ```

3. **Update documentation** if needed
4. **Add tests** for new functionality
5. **Update CHANGELOG.md** if applicable

### Pull Request Template

When creating a pull request, use this template:

```markdown
## Description
Brief description of changes made.

## Type of Change
- [ ] Bug fix (non-breaking change which fixes an issue)
- [ ] New feature (non-breaking change which adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Tests added/updated
- [ ] No breaking changes (or clearly documented)

## Screenshots (if applicable)
Add screenshots to help explain your changes.

## Related Issues
Closes #(issue number)
```

### Review Process

1. **Automated checks** must pass (CI/CD pipeline)
2. **Code review** by at least one maintainer
3. **Testing** in development environment
4. **Documentation review** if applicable
5. **Approval** and merge by maintainer

## 🐛 Issue Reporting

### Bug Reports

Use the bug report template:

```markdown
**Bug Description**
A clear and concise description of what the bug is.

**To Reproduce**
Steps to reproduce the behavior:
1. Go to '...'
2. Click on '....'
3. Scroll down to '....'
4. See error

**Expected Behavior**
A clear and concise description of what you expected to happen.

**Screenshots**
If applicable, add screenshots to help explain your problem.

**Environment:**
- OS: [e.g. Ubuntu 20.04]
- Browser: [e.g. Chrome 91]
- Python Version: [e.g. 3.11.0]
- Node Version: [e.g. 20.0.0]

**Additional Context**
Add any other context about the problem here.
```

### Feature Requests

Use the feature request template:

```markdown
**Is your feature request related to a problem?**
A clear and concise description of what the problem is.

**Describe the solution you'd like**
A clear and concise description of what you want to happen.

**Describe alternatives you've considered**
A clear and concise description of any alternative solutions or features you've considered.

**Additional context**
Add any other context or screenshots about the feature request here.
```

## 🗺️ Development Roadmap

### Current Sprint (v1.1)
- [ ] Two-Factor Authentication (2FA)
- [ ] Advanced audit log filtering
- [ ] Email notification system
- [ ] API rate limiting
- [ ] LDAP integration

### Next Sprint (v1.2)
- [ ] Single Sign-On (SSO) support
- [ ] Mobile-responsive improvements
- [ ] Advanced analytics dashboard
- [ ] Multi-tenant support
- [ ] Automated backup system

### Future Enhancements
- [ ] Mobile application
- [ ] Machine learning insights
- [ ] Advanced reporting
- [ ] Third-party integrations
- [ ] Performance optimizations

## 📚 Resources

### Documentation
- [Flask Documentation](https://flask.palletsprojects.com/)
- [React Documentation](https://reactjs.org/docs/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [JWT Documentation](https://jwt.io/introduction/)

### Tools
- [Postman Collection](docs/postman_collection.json) - API testing
- [Database Schema](docs/database_schema.md) - Database design
- [Architecture Diagram](docs/architecture.md) - System architecture

### Community
- [GitHub Discussions](https://github.com/taherkamal/Reprotech-M/discussions)
- [Discord Server](https://discord.gg/reprotech) (Coming soon)
- [Stack Overflow Tag](https://stackoverflow.com/questions/tagged/reprotech)

## 🙏 Recognition

Contributors will be recognized in:
- **README.md** contributors section
- **CHANGELOG.md** for significant contributions
- **GitHub releases** for version contributions
- **Annual contributor report**

### Contributor Levels

- **🌟 Core Maintainer** - Full repository access and decision-making
- **🚀 Active Contributor** - Regular contributions and code reviews
- **💡 Feature Contributor** - Significant feature implementations
- **🐛 Bug Hunter** - Consistent bug reports and fixes
- **📚 Documentation Helper** - Documentation improvements
- **🧪 Testing Advocate** - Test coverage improvements

## 📞 Getting Help

If you need help with contributing:

1. **Check existing documentation** in the `docs/` folder
2. **Search existing issues** for similar questions
3. **Join our discussions** on GitHub Discussions
4. **Contact maintainers** via email: dev@reprotech.com

Thank you for contributing to the Reprotech Authentication System! 🎉

