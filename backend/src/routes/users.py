from flask import Blueprint, request, jsonify, current_app
from datetime import datetime
import secrets

from src.models.auth import db, User, Role, Permission, AuditLog, UserStatus
from src.routes.auth import token_required, permission_required, log_audit

users_bp = Blueprint('users', __name__)

@users_bp.route('/users', methods=['GET'])
@token_required
@permission_required('users.read')
def get_users():
    """Get all users with pagination and filtering"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('per_page', 20, type=int), 100)
        search = request.args.get('search', '').strip()
        status_filter = request.args.get('status', '')
        role_filter = request.args.get('role', '')
        department_filter = request.args.get('department', '')
        
        query = User.query
        
        # Apply filters
        if search:
            query = query.filter(
                (User.username.contains(search)) |
                (User.email.contains(search)) |
                (User.first_name.contains(search)) |
                (User.last_name.contains(search)) |
                (User.employee_id.contains(search))
            )
        
        if status_filter:
            try:
                status = UserStatus(status_filter)
                query = query.filter(User.status == status)
            except ValueError:
                pass
        
        if department_filter:
            query = query.filter(User.department == department_filter)
        
        if role_filter:
            query = query.join(User.roles).filter(Role.name == role_filter)
        
        # Execute query with pagination
        pagination = query.order_by(User.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        users = pagination.items
        
        # Get summary statistics
        total_users = User.query.count()
        active_users = User.query.filter(User.status == UserStatus.ACTIVE).count()
        departments = db.session.query(User.department).distinct().filter(
            User.department.isnot(None)
        ).all()
        
        return jsonify({
            'users': [user.to_dict() for user in users],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': pagination.total,
                'pages': pagination.pages,
                'has_next': pagination.has_next,
                'has_prev': pagination.has_prev
            },
            'summary': {
                'total_users': total_users,
                'active_users': active_users,
                'departments': [dept[0] for dept in departments if dept[0]]
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get users'}), 500

@users_bp.route('/users/<int:user_id>', methods=['GET'])
@token_required
@permission_required('users.read')
def get_user(user_id):
    """Get specific user by ID"""
    try:
        user = User.query.get_or_404(user_id)
        
        # Include sensitive information if user has admin permissions
        include_sensitive = request.current_user.has_permission('users.admin')
        
        return jsonify({
            'user': user.to_dict(include_sensitive=include_sensitive)
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get user'}), 500

@users_bp.route('/users', methods=['POST'])
@token_required
@permission_required('users.create')
def create_user():
    """Create new user"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['username', 'email', 'password', 'first_name', 'last_name']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Validate password strength
        password = data['password']
        if len(password) < 8:
            return jsonify({'error': 'Password must be at least 8 characters long'}), 400
        
        # Check for existing username/email
        existing_user = User.query.filter(
            (User.username == data['username'].lower()) |
            (User.email == data['email'].lower())
        ).first()
        
        if existing_user:
            return jsonify({'error': 'Username or email already exists'}), 409
        
        # Create new user
        user = User(
            username=data['username'].lower().strip(),
            email=data['email'].lower().strip(),
            first_name=data['first_name'].strip(),
            last_name=data['last_name'].strip(),
            phone=data.get('phone', '').strip(),
            department=data.get('department', '').strip(),
            employee_id=data.get('employee_id', '').strip(),
            status=UserStatus(data.get('status', 'active')),
            created_by=request.current_user.id
        )
        
        user.set_password(password)
        
        # Assign roles if provided
        role_names = data.get('roles', [])
        if role_names:
            roles = Role.query.filter(Role.name.in_(role_names)).all()
            user.roles = roles
        
        db.session.add(user)
        db.session.commit()
        
        log_audit(
            request.current_user.id,
            'USER_CREATED',
            'user',
            str(user.id),
            {'username': user.username, 'email': user.email}
        )
        
        return jsonify({
            'message': 'User created successfully',
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create user'}), 500

@users_bp.route('/users/<int:user_id>', methods=['PUT'])
@token_required
@permission_required('users.update')
def update_user(user_id):
    """Update existing user"""
    try:
        user = User.query.get_or_404(user_id)
        data = request.get_json()
        
        # Track changes for audit
        changes = {}
        
        # Update basic fields
        updatable_fields = ['first_name', 'last_name', 'phone', 'department', 'employee_id']
        for field in updatable_fields:
            if field in data and data[field] != getattr(user, field):
                changes[field] = {
                    'old': getattr(user, field),
                    'new': data[field]
                }
                setattr(user, field, data[field])
        
        # Update email (check for uniqueness)
        if 'email' in data and data['email'] != user.email:
            existing_user = User.query.filter(
                User.email == data['email'].lower(),
                User.id != user_id
            ).first()
            
            if existing_user:
                return jsonify({'error': 'Email already exists'}), 409
            
            changes['email'] = {'old': user.email, 'new': data['email']}
            user.email = data['email'].lower().strip()
        
        # Update status (admin only)
        if 'status' in data and request.current_user.has_permission('users.admin'):
            new_status = UserStatus(data['status'])
            if new_status != user.status:
                changes['status'] = {'old': user.status.value, 'new': new_status.value}
                user.status = new_status
        
        # Update roles (admin only)
        if 'roles' in data and request.current_user.has_permission('users.admin'):
            role_names = data['roles']
            new_roles = Role.query.filter(Role.name.in_(role_names)).all()
            old_role_names = [role.name for role in user.roles]
            new_role_names = [role.name for role in new_roles]
            
            if set(old_role_names) != set(new_role_names):
                changes['roles'] = {
                    'old': old_role_names,
                    'new': new_role_names
                }
                user.roles = new_roles
        
        user.updated_at = datetime.utcnow()
        user.updated_by = request.current_user.id
        
        db.session.commit()
        
        if changes:
            log_audit(
                request.current_user.id,
                'USER_UPDATED',
                'user',
                str(user.id),
                {'changes': changes}
            )
        
        return jsonify({
            'message': 'User updated successfully',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update user'}), 500

@users_bp.route('/users/<int:user_id>', methods=['DELETE'])
@token_required
@permission_required('users.delete')
def delete_user(user_id):
    """Delete user (soft delete by setting status to inactive)"""
    try:
        user = User.query.get_or_404(user_id)
        
        # Prevent self-deletion
        if user.id == request.current_user.id:
            return jsonify({'error': 'Cannot delete your own account'}), 400
        
        # Soft delete by setting status to inactive
        user.status = UserStatus.INACTIVE
        user.updated_at = datetime.utcnow()
        user.updated_by = request.current_user.id
        
        # Deactivate all user sessions
        from src.models.auth import UserSession
        UserSession.query.filter_by(user_id=user.id, is_active=True).update({
            'is_active': False
        })
        
        db.session.commit()
        
        log_audit(
            request.current_user.id,
            'USER_DELETED',
            'user',
            str(user.id),
            {'username': user.username}
        )
        
        return jsonify({'message': 'User deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete user'}), 500

@users_bp.route('/users/<int:user_id>/reset-password', methods=['POST'])
@token_required
@permission_required('users.admin')
def reset_user_password(user_id):
    """Reset user password (admin only)"""
    try:
        user = User.query.get_or_404(user_id)
        data = request.get_json()
        
        new_password = data.get('new_password')
        if not new_password:
            # Generate random password if not provided
            new_password = secrets.token_urlsafe(12)
        
        if len(new_password) < 8:
            return jsonify({'error': 'Password must be at least 8 characters long'}), 400
        
        user.set_password(new_password)
        user.updated_at = datetime.utcnow()
        user.updated_by = request.current_user.id
        
        # Force user to change password on next login
        user.password_reset_token = 'force_change'
        
        # Deactivate all user sessions
        from src.models.auth import UserSession
        UserSession.query.filter_by(user_id=user.id, is_active=True).update({
            'is_active': False
        })
        
        db.session.commit()
        
        log_audit(
            request.current_user.id,
            'PASSWORD_RESET',
            'user',
            str(user.id),
            {'target_user': user.username}
        )
        
        return jsonify({
            'message': 'Password reset successfully',
            'new_password': new_password if not data.get('new_password') else None
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to reset password'}), 500

@users_bp.route('/users/<int:user_id>/unlock', methods=['POST'])
@token_required
@permission_required('users.admin')
def unlock_user(user_id):
    """Unlock user account (admin only)"""
    try:
        user = User.query.get_or_404(user_id)
        
        user.unlock_account()
        user.updated_at = datetime.utcnow()
        user.updated_by = request.current_user.id
        
        db.session.commit()
        
        log_audit(
            request.current_user.id,
            'ACCOUNT_UNLOCKED',
            'user',
            str(user.id),
            {'target_user': user.username}
        )
        
        return jsonify({'message': 'User account unlocked successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to unlock user'}), 500

@users_bp.route('/users/analytics', methods=['GET'])
@token_required
@permission_required('users.read')
def get_user_analytics():
    """Get user analytics and statistics"""
    try:
        # User status distribution
        status_stats = db.session.query(
            User.status, db.func.count(User.id)
        ).group_by(User.status).all()
        
        # Department distribution
        dept_stats = db.session.query(
            User.department, db.func.count(User.id)
        ).filter(User.department.isnot(None)).group_by(User.department).all()
        
        # Role distribution
        role_stats = db.session.query(
            Role.display_name, db.func.count(User.id)
        ).join(User.roles).group_by(Role.id, Role.display_name).all()
        
        # Recent activity
        recent_users = User.query.order_by(User.created_at.desc()).limit(10).all()
        
        # Login activity (last 30 days)
        from datetime import timedelta
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        recent_logins = db.session.query(
            db.func.date(User.last_login), db.func.count(User.id)
        ).filter(
            User.last_login >= thirty_days_ago
        ).group_by(db.func.date(User.last_login)).all()
        
        return jsonify({
            'status_distribution': [
                {'status': status.value, 'count': count} 
                for status, count in status_stats
            ],
            'department_distribution': [
                {'department': dept, 'count': count} 
                for dept, count in dept_stats
            ],
            'role_distribution': [
                {'role': role, 'count': count} 
                for role, count in role_stats
            ],
            'recent_users': [user.to_dict() for user in recent_users],
            'login_activity': [
                {'date': str(date), 'logins': count} 
                for date, count in recent_logins
            ],
            'total_users': User.query.count(),
            'active_users': User.query.filter(User.status == UserStatus.ACTIVE).count()
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get user analytics'}), 500

