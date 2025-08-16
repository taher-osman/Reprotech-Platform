from flask import Blueprint, request, jsonify, current_app
from werkzeug.security import check_password_hash
from functools import wraps
from datetime import datetime, timedelta
import jwt
import secrets

from src.models.auth import db, User, Role, Permission, UserSession, AuditLog, TokenManager, UserStatus

auth_bp = Blueprint('auth', __name__)

def get_client_info(request):
    """Extract client information from request"""
    return {
        'ip_address': request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr),
        'user_agent': request.headers.get('User-Agent', '')
    }

def log_audit(user_id, action, resource_type=None, resource_id=None, details=None):
    """Log audit trail"""
    client_info = get_client_info(request)
    audit_log = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        details=details,
        ip_address=client_info['ip_address'],
        user_agent=client_info['user_agent']
    )
    db.session.add(audit_log)
    db.session.commit()

def token_required(f):
    """Decorator to require valid JWT token"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        auth_header = request.headers.get('Authorization')
        
        if auth_header:
            try:
                token = auth_header.split(' ')[1]  # Bearer <token>
            except IndexError:
                return jsonify({'error': 'Invalid token format'}), 401
        
        if not token:
            return jsonify({'error': 'Token is missing'}), 401
        
        try:
            payload = TokenManager.verify_token(token, current_app.config['SECRET_KEY'])
            if not payload:
                return jsonify({'error': 'Token is invalid or expired'}), 401
            
            current_user = User.query.get(payload['user_id'])
            if not current_user or current_user.status != UserStatus.ACTIVE:
                return jsonify({'error': 'User not found or inactive'}), 401
            
            # Check if session is still active
            session = UserSession.query.filter_by(
                user_id=current_user.id,
                is_active=True
            ).first()
            
            if not session or session.is_expired():
                return jsonify({'error': 'Session expired'}), 401
            
            # Update last activity
            session.last_activity = datetime.utcnow()
            db.session.commit()
            
            request.current_user = current_user
            
        except Exception as e:
            return jsonify({'error': 'Token verification failed'}), 401
        
        return f(*args, **kwargs)
    
    return decorated

def permission_required(permission_name):
    """Decorator to require specific permission"""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not hasattr(request, 'current_user'):
                return jsonify({'error': 'Authentication required'}), 401
            
            if not request.current_user.has_permission(permission_name):
                log_audit(
                    request.current_user.id,
                    'PERMISSION_DENIED',
                    details={'required_permission': permission_name}
                )
                return jsonify({'error': 'Insufficient permissions'}), 403
            
            return f(*args, **kwargs)
        return decorated
    return decorator

@auth_bp.route('/login', methods=['POST'])
def login():
    """User login endpoint"""
    try:
        data = request.get_json()
        
        if not data or not data.get('username') or not data.get('password'):
            return jsonify({'error': 'Username and password are required'}), 400
        
        username = data['username'].strip().lower()
        password = data['password']
        
        # Find user by username or email
        user = User.query.filter(
            (User.username == username) | (User.email == username)
        ).first()
        
        if not user:
            log_audit(None, 'LOGIN_FAILED', details={'username': username, 'reason': 'user_not_found'})
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Check if account is locked
        if user.is_locked():
            log_audit(user.id, 'LOGIN_FAILED', details={'reason': 'account_locked'})
            return jsonify({'error': 'Account is locked. Please try again later.'}), 423
        
        # Check if user is active
        if user.status != UserStatus.ACTIVE:
            log_audit(user.id, 'LOGIN_FAILED', details={'reason': 'account_inactive'})
            return jsonify({'error': 'Account is not active'}), 401
        
        # Verify password
        if not user.check_password(password):
            user.increment_login_attempts()
            db.session.commit()
            
            log_audit(user.id, 'LOGIN_FAILED', details={'reason': 'invalid_password'})
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Successful login
        user.reset_login_attempts()
        
        # Generate tokens
        access_token, refresh_token = TokenManager.generate_tokens(
            user.id, current_app.config['SECRET_KEY']
        )
        
        # Create session
        client_info = get_client_info(request)
        session = UserSession(
            user_id=user.id,
            session_token=access_token,
            refresh_token=refresh_token,
            ip_address=client_info['ip_address'],
            user_agent=client_info['user_agent'],
            expires_at=datetime.utcnow() + timedelta(hours=24)
        )
        
        db.session.add(session)
        db.session.commit()
        
        log_audit(user.id, 'LOGIN_SUCCESS')
        
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user.to_dict(),
            'expires_in': 3600  # 1 hour
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Login failed'}), 500

@auth_bp.route('/logout', methods=['POST'])
@token_required
def logout():
    """User logout endpoint"""
    try:
        user = request.current_user
        
        # Deactivate current session
        auth_header = request.headers.get('Authorization')
        if auth_header:
            token = auth_header.split(' ')[1]
            session = UserSession.query.filter_by(
                user_id=user.id,
                session_token=token,
                is_active=True
            ).first()
            
            if session:
                session.is_active = False
                db.session.commit()
        
        log_audit(user.id, 'LOGOUT_SUCCESS')
        
        return jsonify({'message': 'Logout successful'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Logout failed'}), 500

@auth_bp.route('/refresh', methods=['POST'])
def refresh_token():
    """Refresh access token using refresh token"""
    try:
        data = request.get_json()
        refresh_token = data.get('refresh_token')
        
        if not refresh_token:
            return jsonify({'error': 'Refresh token is required'}), 400
        
        # Verify refresh token
        payload = TokenManager.verify_token(
            refresh_token, current_app.config['SECRET_KEY'], 'refresh'
        )
        
        if not payload:
            return jsonify({'error': 'Invalid or expired refresh token'}), 401
        
        user = User.query.get(payload['user_id'])
        if not user or user.status != UserStatus.ACTIVE:
            return jsonify({'error': 'User not found or inactive'}), 401
        
        # Check if refresh token exists in session
        session = UserSession.query.filter_by(
            user_id=user.id,
            refresh_token=refresh_token,
            is_active=True
        ).first()
        
        if not session:
            return jsonify({'error': 'Invalid session'}), 401
        
        # Generate new tokens
        new_access_token, new_refresh_token = TokenManager.generate_tokens(
            user.id, current_app.config['SECRET_KEY']
        )
        
        # Update session
        session.session_token = new_access_token
        session.refresh_token = new_refresh_token
        session.extend_session()
        
        db.session.commit()
        
        log_audit(user.id, 'TOKEN_REFRESH')
        
        return jsonify({
            'access_token': new_access_token,
            'refresh_token': new_refresh_token,
            'expires_in': 3600
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Token refresh failed'}), 500

@auth_bp.route('/me', methods=['GET'])
@token_required
def get_current_user():
    """Get current user information"""
    try:
        user = request.current_user
        return jsonify({
            'user': user.to_dict(),
            'permissions': user.get_permissions()
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get user information'}), 500

@auth_bp.route('/change-password', methods=['POST'])
@token_required
def change_password():
    """Change user password"""
    try:
        user = request.current_user
        data = request.get_json()
        
        current_password = data.get('current_password')
        new_password = data.get('new_password')
        
        if not current_password or not new_password:
            return jsonify({'error': 'Current and new passwords are required'}), 400
        
        if len(new_password) < 8:
            return jsonify({'error': 'Password must be at least 8 characters long'}), 400
        
        # Verify current password
        if not user.check_password(current_password):
            log_audit(user.id, 'PASSWORD_CHANGE_FAILED', details={'reason': 'invalid_current_password'})
            return jsonify({'error': 'Current password is incorrect'}), 401
        
        # Set new password
        user.set_password(new_password)
        user.updated_at = datetime.utcnow()
        
        # Invalidate all other sessions
        UserSession.query.filter(
            UserSession.user_id == user.id,
            UserSession.is_active == True
        ).update({'is_active': False})
        
        db.session.commit()
        
        log_audit(user.id, 'PASSWORD_CHANGED')
        
        return jsonify({'message': 'Password changed successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Password change failed'}), 500

@auth_bp.route('/sessions', methods=['GET'])
@token_required
def get_user_sessions():
    """Get user's active sessions"""
    try:
        user = request.current_user
        
        sessions = UserSession.query.filter_by(
            user_id=user.id,
            is_active=True
        ).order_by(UserSession.last_activity.desc()).all()
        
        return jsonify({
            'sessions': [session.to_dict() for session in sessions]
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get sessions'}), 500

@auth_bp.route('/sessions/<int:session_id>', methods=['DELETE'])
@token_required
def revoke_session(session_id):
    """Revoke a specific session"""
    try:
        user = request.current_user
        
        session = UserSession.query.filter_by(
            id=session_id,
            user_id=user.id,
            is_active=True
        ).first()
        
        if not session:
            return jsonify({'error': 'Session not found'}), 404
        
        session.is_active = False
        db.session.commit()
        
        log_audit(user.id, 'SESSION_REVOKED', details={'session_id': session_id})
        
        return jsonify({'message': 'Session revoked successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to revoke session'}), 500

@auth_bp.route('/permissions/check', methods=['POST'])
@token_required
def check_permissions():
    """Check if user has specific permissions"""
    try:
        user = request.current_user
        data = request.get_json()
        
        permissions_to_check = data.get('permissions', [])
        if not isinstance(permissions_to_check, list):
            return jsonify({'error': 'Permissions must be a list'}), 400
        
        results = {}
        for permission in permissions_to_check:
            results[permission] = user.has_permission(permission)
        
        return jsonify({
            'permissions': results,
            'user_permissions': user.get_permissions()
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Permission check failed'}), 500

