from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta

from src.models.auth import db, AuditLog, User
from src.routes.auth import token_required, permission_required

audit_bp = Blueprint('audit', __name__)

@audit_bp.route('/audit-logs', methods=['GET'])
@token_required
@permission_required('audit.read')
def get_audit_logs():
    """Get audit logs with pagination and filtering"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('per_page', 50, type=int), 200)
        
        # Filters
        user_id = request.args.get('user_id', type=int)
        action = request.args.get('action', '').strip()
        resource_type = request.args.get('resource_type', '').strip()
        start_date = request.args.get('start_date', '')
        end_date = request.args.get('end_date', '')
        
        query = AuditLog.query
        
        # Apply filters
        if user_id:
            query = query.filter(AuditLog.user_id == user_id)
        
        if action:
            query = query.filter(AuditLog.action.contains(action))
        
        if resource_type:
            query = query.filter(AuditLog.resource_type == resource_type)
        
        if start_date:
            try:
                start_dt = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
                query = query.filter(AuditLog.created_at >= start_dt)
            except ValueError:
                pass
        
        if end_date:
            try:
                end_dt = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
                query = query.filter(AuditLog.created_at <= end_dt)
            except ValueError:
                pass
        
        # Execute query with pagination
        pagination = query.order_by(AuditLog.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        audit_logs = pagination.items
        
        return jsonify({
            'audit_logs': [log.to_dict() for log in audit_logs],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': pagination.total,
                'pages': pagination.pages,
                'has_next': pagination.has_next,
                'has_prev': pagination.has_prev
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get audit logs'}), 500

@audit_bp.route('/audit-logs/<int:log_id>', methods=['GET'])
@token_required
@permission_required('audit.read')
def get_audit_log(log_id):
    """Get specific audit log by ID"""
    try:
        audit_log = AuditLog.query.get_or_404(log_id)
        
        return jsonify({
            'audit_log': audit_log.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get audit log'}), 500

@audit_bp.route('/audit-logs/analytics', methods=['GET'])
@token_required
@permission_required('audit.read')
def get_audit_analytics():
    """Get audit log analytics and statistics"""
    try:
        # Time range for analytics (default: last 30 days)
        days = request.args.get('days', 30, type=int)
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Action distribution
        action_stats = db.session.query(
            AuditLog.action, db.func.count(AuditLog.id).label('count')
        ).filter(
            AuditLog.created_at >= start_date
        ).group_by(AuditLog.action).order_by(db.func.count(AuditLog.id).desc()).all()
        
        # Resource type distribution
        resource_stats = db.session.query(
            AuditLog.resource_type, db.func.count(AuditLog.id).label('count')
        ).filter(
            AuditLog.created_at >= start_date,
            AuditLog.resource_type.isnot(None)
        ).group_by(AuditLog.resource_type).order_by(db.func.count(AuditLog.id).desc()).all()
        
        # User activity (top 10 most active users)
        user_activity = db.session.query(
            User.username, User.first_name, User.last_name, 
            db.func.count(AuditLog.id).label('activity_count')
        ).join(AuditLog, User.id == AuditLog.user_id).filter(
            AuditLog.created_at >= start_date
        ).group_by(User.id, User.username, User.first_name, User.last_name).order_by(
            db.func.count(AuditLog.id).desc()
        ).limit(10).all()
        
        # Daily activity trend
        daily_activity = db.session.query(
            db.func.date(AuditLog.created_at).label('date'),
            db.func.count(AuditLog.id).label('count')
        ).filter(
            AuditLog.created_at >= start_date
        ).group_by(db.func.date(AuditLog.created_at)).order_by(
            db.func.date(AuditLog.created_at)
        ).all()
        
        # Security events (failed logins, account locks, etc.)
        security_events = db.session.query(
            AuditLog.action, db.func.count(AuditLog.id).label('count')
        ).filter(
            AuditLog.created_at >= start_date,
            AuditLog.action.in_([
                'LOGIN_FAILED', 'ACCOUNT_LOCKED', 'PASSWORD_RESET',
                'PERMISSION_DENIED', 'SESSION_REVOKED'
            ])
        ).group_by(AuditLog.action).all()
        
        # IP address analysis (top IPs)
        ip_stats = db.session.query(
            AuditLog.ip_address, db.func.count(AuditLog.id).label('count')
        ).filter(
            AuditLog.created_at >= start_date,
            AuditLog.ip_address.isnot(None)
        ).group_by(AuditLog.ip_address).order_by(
            db.func.count(AuditLog.id).desc()
        ).limit(10).all()
        
        return jsonify({
            'period': {
                'days': days,
                'start_date': start_date.isoformat(),
                'end_date': datetime.utcnow().isoformat()
            },
            'action_distribution': [
                {'action': action, 'count': count}
                for action, count in action_stats
            ],
            'resource_distribution': [
                {'resource_type': resource_type, 'count': count}
                for resource_type, count in resource_stats
            ],
            'user_activity': [
                {
                    'username': username,
                    'full_name': f"{first_name} {last_name}",
                    'activity_count': count
                }
                for username, first_name, last_name, count in user_activity
            ],
            'daily_activity': [
                {'date': str(date), 'count': count}
                for date, count in daily_activity
            ],
            'security_events': [
                {'event': action, 'count': count}
                for action, count in security_events
            ],
            'top_ip_addresses': [
                {'ip_address': ip, 'count': count}
                for ip, count in ip_stats
            ],
            'total_events': AuditLog.query.filter(AuditLog.created_at >= start_date).count()
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get audit analytics'}), 500

@audit_bp.route('/audit-logs/export', methods=['GET'])
@token_required
@permission_required('audit.export')
def export_audit_logs():
    """Export audit logs to CSV"""
    try:
        import csv
        import io
        from flask import make_response
        
        # Get filters
        user_id = request.args.get('user_id', type=int)
        action = request.args.get('action', '').strip()
        resource_type = request.args.get('resource_type', '').strip()
        start_date = request.args.get('start_date', '')
        end_date = request.args.get('end_date', '')
        limit = min(request.args.get('limit', 10000, type=int), 50000)
        
        query = AuditLog.query
        
        # Apply same filters as get_audit_logs
        if user_id:
            query = query.filter(AuditLog.user_id == user_id)
        
        if action:
            query = query.filter(AuditLog.action.contains(action))
        
        if resource_type:
            query = query.filter(AuditLog.resource_type == resource_type)
        
        if start_date:
            try:
                start_dt = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
                query = query.filter(AuditLog.created_at >= start_dt)
            except ValueError:
                pass
        
        if end_date:
            try:
                end_dt = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
                query = query.filter(AuditLog.created_at <= end_dt)
            except ValueError:
                pass
        
        # Get audit logs
        audit_logs = query.order_by(AuditLog.created_at.desc()).limit(limit).all()
        
        # Create CSV
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            'ID', 'Timestamp', 'Username', 'Action', 'Resource Type', 
            'Resource ID', 'IP Address', 'User Agent', 'Details'
        ])
        
        # Write data
        for log in audit_logs:
            writer.writerow([
                log.id,
                log.created_at.isoformat(),
                log.user.username if log.user else 'System',
                log.action,
                log.resource_type or '',
                log.resource_id or '',
                log.ip_address or '',
                log.user_agent or '',
                str(log.details) if log.details else ''
            ])
        
        # Create response
        response = make_response(output.getvalue())
        response.headers['Content-Type'] = 'text/csv'
        response.headers['Content-Disposition'] = f'attachment; filename=audit_logs_{datetime.utcnow().strftime("%Y%m%d_%H%M%S")}.csv'
        
        # Log the export
        from src.routes.auth import log_audit
        log_audit(
            request.current_user.id,
            'AUDIT_EXPORT',
            details={
                'exported_count': len(audit_logs),
                'filters': {
                    'user_id': user_id,
                    'action': action,
                    'resource_type': resource_type,
                    'start_date': start_date,
                    'end_date': end_date
                }
            }
        )
        
        return response
        
    except Exception as e:
        return jsonify({'error': 'Failed to export audit logs'}), 500

@audit_bp.route('/audit-logs/cleanup', methods=['POST'])
@token_required
@permission_required('system.admin')
def cleanup_audit_logs():
    """Clean up old audit logs (system admin only)"""
    try:
        data = request.get_json()
        days_to_keep = data.get('days_to_keep', 365)  # Default: keep 1 year
        
        if days_to_keep < 30:
            return jsonify({'error': 'Must keep at least 30 days of audit logs'}), 400
        
        cutoff_date = datetime.utcnow() - timedelta(days=days_to_keep)
        
        # Count logs to be deleted
        logs_to_delete = AuditLog.query.filter(AuditLog.created_at < cutoff_date).count()
        
        if logs_to_delete == 0:
            return jsonify({
                'message': 'No audit logs to clean up',
                'deleted_count': 0
            }), 200
        
        # Delete old logs
        AuditLog.query.filter(AuditLog.created_at < cutoff_date).delete()
        db.session.commit()
        
        # Log the cleanup
        from src.routes.auth import log_audit
        log_audit(
            request.current_user.id,
            'AUDIT_CLEANUP',
            details={
                'deleted_count': logs_to_delete,
                'cutoff_date': cutoff_date.isoformat(),
                'days_kept': days_to_keep
            }
        )
        
        return jsonify({
            'message': f'Successfully cleaned up {logs_to_delete} old audit logs',
            'deleted_count': logs_to_delete,
            'cutoff_date': cutoff_date.isoformat()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to cleanup audit logs'}), 500

