"""
Initialize default roles, permissions, and admin user for the authentication system
"""
from src.models.auth import db, User, Role, Permission, UserStatus

def init_permissions():
    """Initialize default permissions"""
    permissions_data = [
        # System permissions
        {'name': 'system.admin', 'display_name': 'System Administration', 'module': 'system', 'action': 'admin', 'description': 'Full system administration access'},
        
        # User management permissions
        {'name': 'users.create', 'display_name': 'Create Users', 'module': 'users', 'action': 'create', 'description': 'Create new user accounts'},
        {'name': 'users.read', 'display_name': 'View Users', 'module': 'users', 'action': 'read', 'description': 'View user information'},
        {'name': 'users.update', 'display_name': 'Update Users', 'module': 'users', 'action': 'update', 'description': 'Update user information'},
        {'name': 'users.delete', 'display_name': 'Delete Users', 'module': 'users', 'action': 'delete', 'description': 'Delete user accounts'},
        {'name': 'users.admin', 'display_name': 'User Administration', 'module': 'users', 'action': 'admin', 'description': 'Advanced user management (reset passwords, unlock accounts)'},
        
        # Role management permissions
        {'name': 'roles.create', 'display_name': 'Create Roles', 'module': 'roles', 'action': 'create', 'description': 'Create new roles'},
        {'name': 'roles.read', 'display_name': 'View Roles', 'module': 'roles', 'action': 'read', 'description': 'View role information'},
        {'name': 'roles.update', 'display_name': 'Update Roles', 'module': 'roles', 'action': 'update', 'description': 'Update role information'},
        {'name': 'roles.delete', 'display_name': 'Delete Roles', 'module': 'roles', 'action': 'delete', 'description': 'Delete roles'},
        
        # Audit permissions
        {'name': 'audit.read', 'display_name': 'View Audit Logs', 'module': 'audit', 'action': 'read', 'description': 'View audit logs'},
        {'name': 'audit.export', 'display_name': 'Export Audit Logs', 'module': 'audit', 'action': 'export', 'description': 'Export audit logs'},
        
        # Animal management permissions
        {'name': 'animals.create', 'display_name': 'Create Animals', 'module': 'animals', 'action': 'create', 'description': 'Add new animals to the system'},
        {'name': 'animals.read', 'display_name': 'View Animals', 'module': 'animals', 'action': 'read', 'description': 'View animal information'},
        {'name': 'animals.update', 'display_name': 'Update Animals', 'module': 'animals', 'action': 'update', 'description': 'Update animal information'},
        {'name': 'animals.delete', 'display_name': 'Delete Animals', 'module': 'animals', 'action': 'delete', 'description': 'Delete animal records'},
        
        # Reproduction permissions
        {'name': 'reproduction.create', 'display_name': 'Create Reproduction Records', 'module': 'reproduction', 'action': 'create', 'description': 'Create breeding and reproduction records'},
        {'name': 'reproduction.read', 'display_name': 'View Reproduction Records', 'module': 'reproduction', 'action': 'read', 'description': 'View breeding and reproduction data'},
        {'name': 'reproduction.update', 'display_name': 'Update Reproduction Records', 'module': 'reproduction', 'action': 'update', 'description': 'Update breeding and reproduction records'},
        {'name': 'reproduction.delete', 'display_name': 'Delete Reproduction Records', 'module': 'reproduction', 'action': 'delete', 'description': 'Delete breeding and reproduction records'},
        
        # Clinical permissions
        {'name': 'clinical.create', 'display_name': 'Create Clinical Records', 'module': 'clinical', 'action': 'create', 'description': 'Create clinical and medical records'},
        {'name': 'clinical.read', 'display_name': 'View Clinical Records', 'module': 'clinical', 'action': 'read', 'description': 'View clinical and medical data'},
        {'name': 'clinical.update', 'display_name': 'Update Clinical Records', 'module': 'clinical', 'action': 'update', 'description': 'Update clinical and medical records'},
        {'name': 'clinical.delete', 'display_name': 'Delete Clinical Records', 'module': 'clinical', 'action': 'delete', 'description': 'Delete clinical and medical records'},
        
        # Laboratory permissions
        {'name': 'laboratory.create', 'display_name': 'Create Lab Records', 'module': 'laboratory', 'action': 'create', 'description': 'Create laboratory test records'},
        {'name': 'laboratory.read', 'display_name': 'View Lab Records', 'module': 'laboratory', 'action': 'read', 'description': 'View laboratory test results'},
        {'name': 'laboratory.update', 'display_name': 'Update Lab Records', 'module': 'laboratory', 'action': 'update', 'description': 'Update laboratory test records'},
        {'name': 'laboratory.delete', 'display_name': 'Delete Lab Records', 'module': 'laboratory', 'action': 'delete', 'description': 'Delete laboratory test records'},
        
        # Genomics permissions
        {'name': 'genomics.create', 'display_name': 'Create Genomic Records', 'module': 'genomics', 'action': 'create', 'description': 'Create genetic analysis records'},
        {'name': 'genomics.read', 'display_name': 'View Genomic Records', 'module': 'genomics', 'action': 'read', 'description': 'View genetic analysis data'},
        {'name': 'genomics.update', 'display_name': 'Update Genomic Records', 'module': 'genomics', 'action': 'update', 'description': 'Update genetic analysis records'},
        {'name': 'genomics.delete', 'display_name': 'Delete Genomic Records', 'module': 'genomics', 'action': 'delete', 'description': 'Delete genetic analysis records'},
        
        # Customer permissions
        {'name': 'customers.create', 'display_name': 'Create Customers', 'module': 'customers', 'action': 'create', 'description': 'Add new customer records'},
        {'name': 'customers.read', 'display_name': 'View Customers', 'module': 'customers', 'action': 'read', 'description': 'View customer information'},
        {'name': 'customers.update', 'display_name': 'Update Customers', 'module': 'customers', 'action': 'update', 'description': 'Update customer information'},
        {'name': 'customers.delete', 'display_name': 'Delete Customers', 'module': 'customers', 'action': 'delete', 'description': 'Delete customer records'},
        
        # Analytics permissions
        {'name': 'analytics.read', 'display_name': 'View Analytics', 'module': 'analytics', 'action': 'read', 'description': 'View system analytics and reports'},
        {'name': 'analytics.export', 'display_name': 'Export Analytics', 'module': 'analytics', 'action': 'export', 'description': 'Export analytics data'},
        
        # Dashboard permissions
        {'name': 'dashboard.read', 'display_name': 'View Dashboard', 'module': 'dashboard', 'action': 'read', 'description': 'Access main dashboard'},
    ]
    
    created_permissions = []
    for perm_data in permissions_data:
        existing_perm = Permission.query.filter_by(name=perm_data['name']).first()
        if not existing_perm:
            permission = Permission(**perm_data)
            db.session.add(permission)
            created_permissions.append(permission)
    
    db.session.commit()
    return created_permissions

def init_roles():
    """Initialize default roles"""
    roles_data = [
        {
            'name': 'super_admin',
            'display_name': 'Super Administrator',
            'description': 'Full system access with all permissions',
            'is_system_role': True,
            'permissions': ['system.admin']  # Super admin gets all permissions
        },
        {
            'name': 'admin',
            'display_name': 'Administrator',
            'description': 'System administrator with user and role management',
            'is_system_role': True,
            'permissions': [
                'users.create', 'users.read', 'users.update', 'users.delete', 'users.admin',
                'roles.create', 'roles.read', 'roles.update', 'roles.delete',
                'audit.read', 'audit.export',
                'dashboard.read', 'analytics.read', 'analytics.export'
            ]
        },
        {
            'name': 'veterinarian',
            'display_name': 'Veterinarian',
            'description': 'Veterinary professional with clinical and animal management access',
            'is_system_role': True,
            'permissions': [
                'animals.create', 'animals.read', 'animals.update',
                'clinical.create', 'clinical.read', 'clinical.update',
                'laboratory.create', 'laboratory.read', 'laboratory.update',
                'reproduction.create', 'reproduction.read', 'reproduction.update',
                'genomics.read',
                'customers.read', 'customers.update',
                'dashboard.read', 'analytics.read'
            ]
        },
        {
            'name': 'technician',
            'display_name': 'Laboratory Technician',
            'description': 'Laboratory technician with lab and sample management access',
            'is_system_role': True,
            'permissions': [
                'animals.read',
                'laboratory.create', 'laboratory.read', 'laboratory.update',
                'reproduction.read', 'reproduction.update',
                'genomics.create', 'genomics.read', 'genomics.update',
                'dashboard.read'
            ]
        },
        {
            'name': 'researcher',
            'display_name': 'Researcher',
            'description': 'Research scientist with read access to most data',
            'is_system_role': True,
            'permissions': [
                'animals.read',
                'clinical.read',
                'laboratory.read',
                'reproduction.read',
                'genomics.read',
                'customers.read',
                'dashboard.read', 'analytics.read', 'analytics.export'
            ]
        },
        {
            'name': 'manager',
            'display_name': 'Manager',
            'description': 'Management role with oversight and analytics access',
            'is_system_role': True,
            'permissions': [
                'animals.read',
                'clinical.read',
                'laboratory.read',
                'reproduction.read',
                'genomics.read',
                'customers.read', 'customers.update',
                'users.read',
                'dashboard.read', 'analytics.read', 'analytics.export'
            ]
        },
        {
            'name': 'viewer',
            'display_name': 'Viewer',
            'description': 'Read-only access to basic information',
            'is_system_role': True,
            'permissions': [
                'animals.read',
                'customers.read',
                'dashboard.read'
            ]
        }
    ]
    
    created_roles = []
    for role_data in roles_data:
        existing_role = Role.query.filter_by(name=role_data['name']).first()
        if not existing_role:
            # Create role
            role = Role(
                name=role_data['name'],
                display_name=role_data['display_name'],
                description=role_data['description'],
                is_system_role=role_data['is_system_role']
            )
            
            # Add permissions
            if role_data['name'] == 'super_admin':
                # Super admin gets all permissions
                all_permissions = Permission.query.all()
                role.permissions = all_permissions
            else:
                # Add specific permissions
                permissions = Permission.query.filter(
                    Permission.name.in_(role_data['permissions'])
                ).all()
                role.permissions = permissions
            
            db.session.add(role)
            created_roles.append(role)
    
    db.session.commit()
    return created_roles

def init_admin_user():
    """Initialize default admin user"""
    admin_username = 'admin'
    admin_email = 'admin@reprotech.com'
    
    # Check if admin user already exists
    existing_admin = User.query.filter(
        (User.username == admin_username) | (User.email == admin_email)
    ).first()
    
    if existing_admin:
        print(f"Admin user already exists: {existing_admin.username}")
        return existing_admin
    
    # Create admin user
    admin_user = User(
        username=admin_username,
        email=admin_email,
        first_name='System',
        last_name='Administrator',
        department='IT',
        employee_id='ADMIN001',
        status=UserStatus.ACTIVE
    )
    
    # Set default password (should be changed on first login)
    admin_user.set_password('Admin123!')
    
    # Assign super admin role
    super_admin_role = Role.query.filter_by(name='super_admin').first()
    if super_admin_role:
        admin_user.roles = [super_admin_role]
    
    db.session.add(admin_user)
    db.session.commit()
    
    print(f"Created admin user: {admin_username} / Admin123!")
    return admin_user

def initialize_auth_system():
    """Initialize the complete authentication system"""
    print("Initializing authentication system...")
    
    # Create all tables
    db.create_all()
    
    # Initialize permissions
    print("Creating permissions...")
    permissions = init_permissions()
    print(f"Created {len(permissions)} permissions")
    
    # Initialize roles
    print("Creating roles...")
    roles = init_roles()
    print(f"Created {len(roles)} roles")
    
    # Initialize admin user
    print("Creating admin user...")
    admin_user = init_admin_user()
    
    print("Authentication system initialized successfully!")
    print(f"Admin login: {admin_user.username} / Admin123!")
    print("Please change the default admin password after first login.")
    
    return {
        'permissions': len(permissions),
        'roles': len(roles),
        'admin_user': admin_user.username
    }

if __name__ == '__main__':
    from flask import Flask
    from src.models.auth import db
    
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///auth_system.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    
    with app.app_context():
        initialize_auth_system()

