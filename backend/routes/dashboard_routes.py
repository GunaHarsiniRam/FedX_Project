from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from database.db import db
from database.models import Case, DCA, User, AuditLog
from services.sla_engine import sla_engine
from datetime import datetime, timedelta
from sqlalchemy import func

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/dashboard/admin', methods=['GET'])
@jwt_required()
def get_admin_dashboard():
    """Admin dashboard with comprehensive metrics"""
    session = db.get_session()
    try:
        claims = get_jwt()
        if claims.get('role') != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        
        # Basic case metrics
        total_cases = session.query(Case).count()
        active_cases = session.query(Case).filter(
            Case.status.in_(['assigned', 'in_progress', 'follow_up'])
        ).count()
        resolved_cases = session.query(Case).filter(Case.status == 'resolved').count()
        
        # SLA metrics
        current_time = datetime.utcnow()
        sla_breached = session.query(Case).filter(
            Case.sla_deadline < current_time,
            Case.status != 'resolved'
        ).count()
        
        # Recovery metrics
        recovery_rates = session.query(Case.recovery_probability).all()
        avg_recovery_rate = sum([r[0] for r in recovery_rates]) / len(recovery_rates) if recovery_rates else 0
        
        # Amount metrics
        total_amount = session.query(func.sum(Case.amount_due)).scalar() or 0
        resolved_amount = session.query(func.sum(Case.amount_due)).filter(
            Case.status == 'resolved'
        ).scalar() or 0
        
        # DCA metrics
        total_dcas = session.query(DCA).filter(DCA.status == 'active').count()
        dca_utilization = session.query(DCA.current_load, DCA.capacity).all()
        
        avg_utilization = 0
        if dca_utilization:
            total_load = sum([d[0] for d in dca_utilization])
            total_capacity = sum([d[1] for d in dca_utilization])
            avg_utilization = (total_load / total_capacity * 100) if total_capacity > 0 else 0
        
        # Priority distribution
        critical_cases = session.query(Case).filter(Case.priority_score >= 80).count()
        high_cases = session.query(Case).filter(
            Case.priority_score >= 60, Case.priority_score < 80
        ).count()
        medium_cases = session.query(Case).filter(
            Case.priority_score >= 40, Case.priority_score < 60
        ).count()
        low_cases = session.query(Case).filter(Case.priority_score < 40).count()
        
        # Recent activity
        recent_audits = session.query(AuditLog).order_by(
            AuditLog.timestamp.desc()
        ).limit(10).all()
        
        return jsonify({
            'total_cases': total_cases,
            'active_cases': active_cases,
            'resolved_cases': resolved_cases,
            'resolution_rate': round((resolved_cases / total_cases * 100), 1) if total_cases > 0 else 0,
            'sla_breached': sla_breached,
            'sla_compliance': round(((total_cases - sla_breached) / total_cases * 100), 1) if total_cases > 0 else 100,
            'avg_recovery_rate': round(avg_recovery_rate * 100, 1),
            'total_amount': round(total_amount, 2),
            'resolved_amount': round(resolved_amount, 2),
            'recovery_amount_rate': round((resolved_amount / total_amount * 100), 1) if total_amount > 0 else 0,
            'total_dcas': total_dcas,
            'avg_dca_utilization': round(avg_utilization, 1),
            'priority_distribution': {
                'critical': critical_cases,
                'high': high_cases,
                'medium': medium_cases,
                'low': low_cases
            },
            'recent_activity': [audit.to_dict() for audit in recent_audits]
        })
        
    finally:
        session.close()

@dashboard_bp.route('/dashboard/dca', methods=['GET'])
@jwt_required()
def get_dca_dashboard():
    """DCA user dashboard with assigned cases metrics"""
    session = db.get_session()
    try:
        user_id = get_jwt_identity()
        
        # User's assigned cases
        assigned_cases = session.query(Case).filter(Case.assigned_to == user_id).count()
        active_cases = session.query(Case).filter(
            Case.assigned_to == user_id,
            Case.status.in_(['assigned', 'in_progress', 'follow_up'])
        ).count()
        resolved_cases = session.query(Case).filter(
            Case.assigned_to == user_id,
            Case.status == 'resolved'
        ).count()
        
        # Priority breakdown
        high_priority = session.query(Case).filter(
            Case.assigned_to == user_id,
            Case.priority_score >= 60,
            Case.status != 'resolved'
        ).count()
        
        # SLA status
        current_time = datetime.utcnow()
        sla_at_risk = session.query(Case).filter(
            Case.assigned_to == user_id,
            Case.sla_deadline < current_time + timedelta(hours=24),
            Case.sla_deadline > current_time,
            Case.status != 'resolved'
        ).count()
        
        sla_breached = session.query(Case).filter(
            Case.assigned_to == user_id,
            Case.sla_deadline < current_time,
            Case.status != 'resolved'
        ).count()
        
        # Recovery metrics for user's cases
        user_cases = session.query(Case.recovery_probability).filter(
            Case.assigned_to == user_id
        ).all()
        avg_recovery = sum([r[0] for r in user_cases]) / len(user_cases) if user_cases else 0
        
        # Amount metrics
        total_amount = session.query(func.sum(Case.amount_due)).filter(
            Case.assigned_to == user_id
        ).scalar() or 0
        
        resolved_amount = session.query(func.sum(Case.amount_due)).filter(
            Case.assigned_to == user_id,
            Case.status == 'resolved'
        ).scalar() or 0
        
        # Top priority cases
        top_cases = session.query(Case).filter(
            Case.assigned_to == user_id,
            Case.status.in_(['assigned', 'in_progress', 'follow_up'])
        ).order_by(Case.priority_score.desc()).limit(5).all()
        
        return jsonify({
            'assigned_cases': assigned_cases,
            'active_cases': active_cases,
            'resolved_cases': resolved_cases,
            'resolution_rate': round((resolved_cases / assigned_cases * 100), 1) if assigned_cases > 0 else 0,
            'high_priority_cases': high_priority,
            'sla_at_risk': sla_at_risk,
            'sla_breached': sla_breached,
            'avg_recovery_rate': round(avg_recovery * 100, 1),
            'total_amount': round(total_amount, 2),
            'resolved_amount': round(resolved_amount, 2),
            'top_priority_cases': [case.to_dict() for case in top_cases]
        })
        
    finally:
        session.close()

@dashboard_bp.route('/dashboard/dcas', methods=['GET'])
@jwt_required()
def get_dcas_performance():
    """Get DCA performance metrics"""
    session = db.get_session()
    try:
        dcas = session.query(DCA).filter(DCA.status == 'active').all()
        
        dca_metrics = []
        for dca in dcas:
            # Calculate performance metrics
            total_cases = session.query(Case).filter(Case.dca_id == dca.id).count()
            resolved_cases = session.query(Case).filter(
                Case.dca_id == dca.id,
                Case.status == 'resolved'
            ).count()
            
            avg_recovery = session.query(func.avg(Case.recovery_probability)).filter(
                Case.dca_id == dca.id
            ).scalar() or 0
            
            sla_breached = session.query(Case).filter(
                Case.dca_id == dca.id,
                Case.sla_deadline < datetime.utcnow(),
                Case.status != 'resolved'
            ).count()
            
            dca_data = dca.to_dict()
            dca_data.update({
                'total_cases': total_cases,
                'resolved_cases': resolved_cases,
                'resolution_rate': round((resolved_cases / total_cases * 100), 1) if total_cases > 0 else 0,
                'avg_recovery_rate': round(avg_recovery * 100, 1),
                'sla_breached': sla_breached,
                'sla_compliance': round(((total_cases - sla_breached) / total_cases * 100), 1) if total_cases > 0 else 100
            })
            
            dca_metrics.append(dca_data)
        
        return jsonify(dca_metrics)
        
    finally:
        session.close()

@dashboard_bp.route('/dashboard/analytics', methods=['GET'])
@jwt_required()
def get_analytics():
    """Get advanced analytics data"""
    session = db.get_session()
    try:
        # Recovery probability distribution
        recovery_ranges = [
            (0.0, 0.25, 'Low'),
            (0.25, 0.5, 'Medium-Low'),
            (0.5, 0.75, 'Medium-High'),
            (0.75, 1.0, 'High')
        ]
        
        recovery_distribution = []
        for min_val, max_val, label in recovery_ranges:
            count = session.query(Case).filter(
                Case.recovery_probability >= min_val,
                Case.recovery_probability < max_val
            ).count()
            recovery_distribution.append({'label': label, 'count': count})
        
        # Amount distribution
        amount_ranges = [
            (0, 1000, '$0-1K'),
            (1000, 5000, '$1K-5K'),
            (5000, 10000, '$5K-10K'),
            (10000, 25000, '$10K-25K'),
            (25000, float('inf'), '$25K+')
        ]
        
        amount_distribution = []
        for min_val, max_val, label in amount_ranges:
            if max_val == float('inf'):
                count = session.query(Case).filter(Case.amount_due >= min_val).count()
            else:
                count = session.query(Case).filter(
                    Case.amount_due >= min_val,
                    Case.amount_due < max_val
                ).count()
            amount_distribution.append({'label': label, 'count': count})
        
        # Status distribution
        status_distribution = []
        statuses = ['assigned', 'in_progress', 'follow_up', 'resolved']
        for status in statuses:
            count = session.query(Case).filter(Case.status == status).count()
            status_distribution.append({'label': status.replace('_', ' ').title(), 'count': count})
        
        return jsonify({
            'recovery_distribution': recovery_distribution,
            'amount_distribution': amount_distribution,
            'status_distribution': status_distribution
        })
        
    finally:
        session.close()