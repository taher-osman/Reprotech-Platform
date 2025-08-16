from flask import Blueprint, request, jsonify
from datetime import datetime

from src.models.auth import db, Role, Permission, User
from src.routes.auth import token_required, permission_required, log_audit

roles_bp = Blueprint('roles', __name__)

@roles_bp.route('/roles', methods=['GET'])
@token_required
@permission_required('roles.read')
def get_roles():
    """Get all roles"""
    try:
        include_permissions = request.args.get('include_permissions', 'false').lower() == 'true'
        
        roles = Role.query.order_by(Role.name).all()
        
        roles_data = []
        for role in roles:
            role_dict = role.to_dict()
            if not include_permissions:
                role_dict.pop('permissions', None)
            roles_data.append(role_dict)
        
        return jsonify({
            'roles': roles_data,
            'total': len(roles)
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get roles'}), 500

@roles_bp.route('/roles/<int:role_id>', methods=['GET'])
@token_required
@permission_required('roles.read')
def get_role(role_id):
    """Get specific role by ID"""
    try:
        role = Role.query.get_or_404(role_id)
        
        return jsonify({
            'role': role.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get role'}), 500

@roles_bp.route('/roles', methods=['POST'])
@token_required
@permission_required('roles.create')
def create_role():
    """Create new role"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('name') or not data.get('display_name'):
            return jsonify({'error': 'Name and display name are required'}), 400
        
        # Check for existing role name
        existing_role = Role.query.filter_by(name=data['name']).first()
        if existing_role:
            return jsonify({'error': 'Role name already exists'}), 409
        
        # Create new role
        role = Role(
            name=data['name'].lower().strip(),
            display_name=data['display_name'].strip(),
            description=data.get('description', '').strip()
        )
        
        # Assign permissions if provided
        permission_names = data.get('permissions', [])
        if permission_names:
            permissions = Permission.query.filter(Permission.name.in_(permission_names)).all()
            role.permissions = permissions
        
        db.session.add(role)
        db.session.commit()
        
        log_audit(
            request.current_user.id,
            'ROLE_CREATED',
            'role',
            str(role.id),
            {'name': role.name, 'display_name': role.display_name}
        )
        
        return jsonify({
            'message': 'Role created successfully',
            'role': role.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create role'}), 500

@roles_bp.route('/roles/<int:role_id>', methods=['PUT'])
@token_required
@permission_required('roles.update')
def update_role(role_id):
    """Update existing role"""
    try:
        role = Role.query.get_or_404(role_id)
        data = request.get_json()
        
        # Prevent modification of system roles
        if role.is_system_role and not request.current_user.has_permission('system.admin'):
            return jsonify({'error': 'Cannot modify system roles'}), 403
        
        # Track changes for audit
        changes = {}
        
        # Update basic fields
        if 'display_name' in data and data['display_name'] != role.display_name:
            changes['display_name'] = {
                'old': role.display_name,
                'new': data['display_name']
            }
            role.display_name = data['display_name'].strip()
        
        if 'description' in data and data['description'] != role.description:
            changes['description'] = {
                'old': role.description,
                'new': data['description']
            }
            role.description = data['description'].strip()
        
        # Update permissions
        if 'permissions' in data:
            permission_names = data['permissions']
            new_permissions = Permission.query.filter(Permission.name.in_(permission_names)).all()
            old_permission_names = [perm.name for perm in role.permissions]
            new_permission_names = [perm.name for perm in new_permissions]
            
            if set(old_permission_names) != set(new_permission_names):
                changes['permissions'] = {
                    'old': old_permission_names,
                    'new': new_permission_names
                }
                role.permissions = new_permissions
        
        role.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        if changes:
            log_audit(
                request.current_user.id,
                'ROLE_UPDATED',
                'role',
                str(role.id),
                {'changes': changes}
            )
        
        return jsonify({
            'message': 'Role updated successfully',
            'role': role.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update role'}), 500

@roles_bp.route('/roles/<int:role_id>', methods=['DELETE'])
@token_required
@permission_required('roles.delete')
def delete_role(role_id):
    """Delete role"""
    try:
        role = Role.query.get_or_404(role_id)
        
        # Prevent deletion of system roles
        if role.is_system_role:
            return jsonify({'error': 'Cannot delete system roles'}), 403
        
        # Check if role is assigned to users
        if role.users:
            return jsonify({
                'error': f'Cannot delete role. It is assigned to {len(role.users)} users.'
            }), 400
        
        role_name = role.name
        db.session.delete(role)
        db.session.commit()
        
        log_audit(
            request.current_user.id,
            'ROLE_DELETED',
            'role',
            str(role_id),
            {'name': role_name}
        )
        
        return jsonify({'message': 'Role deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete role'}), 500

@roles_bp.route('/permissions', methods=['GET'])
@token_required
@permission_required('roles.read')
def get_permissions():
    """Get all permissions grouped by module"""
    try:
        permissions = Permission.query.order_by(Permission.module, Permission.action).all()
        
        # Group permissions by module
        grouped_permissions = {}
        for permission in permissions:
            module = permission.module
            if module not in grouped_permissions:
                grouped_permissions[module] = []
            grouped_permissions[module].append(permission.to_dict())
        
        return jsonify({
            'permissions': grouped_permissions,
            'total': len(permissions)
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get permissions'}), 500

@roles_bp.route('/permissions', methods=['POST'])
@token_required
@permission_required('system.admin')
def create_permission():
    """Create new permission (system admin only)"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'display_name', 'module', 'action']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Check for existing permission name
        existing_permission = Permission.query.filter_by(name=data['name']).first()
        if existing_permission:
            return jsonify({'error': 'Permission name already exists'}), 409
        
        # Create new permission
        permission = Permission(
            name=data['name'].lower().strip(),
            display_name=data['display_name'].strip(),
            description=data.get('description', '').strip(),
            module=data['module'].lower().strip(),
            action=data['action'].lower().strip()
        )
        
        db.session.add(permission)
        db.session.commit()
        
        log_audit(
            request.current_user.id,
            'PERMISSION_CREATED',
            'permission',
            str(permission.id),
            {'name': permission.name, 'module': permission.module, 'action': permission.action}
        )
        
        return jsonify({
            'message': 'Permission created successfully',
            'permission': permission.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create permission'}), 500

@roles_bp.route('/roles/<int:role_id>/users', methods=['GET'])
@token_required
@permission_required('roles.read')
def get_role_users(role_id):
    """Get users assigned to a specific role"""
    try:
        role = Role.query.get_or_404(role_id)
        
        users = User.query.join(User.roles).filter(Role.id == role_id).all()
        
        return jsonify({
            'role': role.to_dict(),
            'users': [user.to_dict() for user in users],
            'total_users': len(users)
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get role users'}), 500

@roles_bp.route('/roles/analytics', methods=['GET'])
@token_required
@permission_required('roles.read')
def get_role_analytics():
    """Get role analytics and statistics"""
    try:
        # Role usage statistics
        role_usage = db.session.query(
            Role.name, Role.display_name, db.func.count(User.id).label('user_count')
        ).outerjoin(User.roles).group_by(Role.id, Role.name, Role.display_name).all()
        
        # Permission usage statistics
        permission_usage = db.session.query(
            Permission.module, db.func.count(Permission.id).label('permission_count')
        ).group_by(Permission.module).all()
        
        # Most common role combinations
        from sqlalchemy import text
        role_combinations = db.session.execute(text("""
            SELECT 
                GROUP_CONCAT(r.name ORDER BY r.name) as role_combination,
                COUNT(*) as user_count
            FROM users u
            JOIN user_roles ur ON u.id = ur.user_id
            JOIN roles r ON ur.role_id = r.id
            WHERE u.status = 'active'
            GROUP BY u.id
            HAVING COUNT(*) > 1
        """)).fetchall()
        
        return jsonify({
            'role_usage': [
                {
                    'role_name': name,
                    'display_name': display_name,
                    'user_count': user_count
                }
                for name, display_name, user_count in role_usage
            ],
            'permission_modules': [
                {
                    'module': module,
                    'permission_count': count
                }
                for module, count in permission_usage
            ],
            'role_combinations': [
                {
                    'roles': combination,
                    'user_count': count
                }
                for combination, count in role_combinations
            ],
            'total_roles': Role.query.count(),
            'total_permissions': Permission.query.count(),
            'system_roles': Role.query.filter_by(is_system_role=True).count()
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get role analytics'}), 500

