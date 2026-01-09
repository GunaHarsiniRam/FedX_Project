from flask import Blueprint, request, jsonify
from database.db import db
from database.fedex_models import DCA, Case, AuditLog
from services.recovery_prediction import recovery_predictor
from services.prioritization import case_prioritizer
from services.recommendation import action_recommender
from services.dca_allocation import dca_allocator, sla_manager
from datetime import datetime

fedex_bp = Blueprint('fedex', __name__)

@fedex_bp.route('/dcas', methods=['GET'])
def get_dcas():
    """Get all DCAs with performance metrics"""
    session = db.get_session()
    try:
        dcas = session.query(DCA).all()
        return jsonify([dca.to_dict() for dca in dcas])
    finally:
        session.close()

@fedex_bp.route('/dcas', methods=['POST'])
def create_dca():
    """Register new DCA"""
    session = db.get_session()
    try:
        data = request.get_json()
        dca = DCA(
            name=data['name'],
            contact_email=data['contact_email'],
            capacity=int(data.get('capacity', 100)),
            specialization=data.get('specialization', 'retail')
        )
        session.add(dca)
        session.commit()
        return jsonify(dca.to_dict()), 201
    finally:
        session.close()

@fedex_bp.route('/cases/allocate', methods=['POST'])
def allocate_case():
    """Smart case allocation to DCAs"""
    session = db.get_session()
    try:
        data = request.get_json()
        
        # Create case
        case = Case(
            fedex_account_id=data['fedex_account_id'],
            customer_name=data['customer_name'],
            debt_amount=float(data['debt_amount']),
            days_overdue=int(data['days_overdue']),
            customer_age=int(data['customer_age']),
            previous_payments=int(data.get('previous_payments', 0)),
            contact_attempts=int(data.get('contact_attempts', 0))
        )
        
        # AI Predictions
        case.recovery_probability = recovery_predictor.predict_recovery_probability(
            case.debt_amount, case.days_overdue, case.customer_age,
            case.previous_payments, case.contact_attempts
        )
        
        case.priority_score = case_prioritizer.calculate_priority_score(
            case.debt_amount, case.days_overdue, case.recovery_probability, case.contact_attempts
        )
        
        case.recommended_action = action_recommender.recommend_action(
            case.recovery_probability, case.days_overdue, case.contact_attempts, case.debt_amount
        )
        
        # SLA Management
        case.sla_deadline = sla_manager.calculate_sla_deadline(case.priority_score)
        
        # Smart DCA Allocation
        available_dcas = session.query(DCA).filter(DCA.status == 'active').all()
        dca_dicts = [dca.to_dict() for dca in available_dcas]
        
        best_dca = dca_allocator.allocate_case(data, dca_dicts)
        if best_dca:
            case.dca_id = best_dca['id']
            # Update DCA load
            dca_obj = session.query(DCA).filter(DCA.id == best_dca['id']).first()
            if dca_obj:
                dca_obj.current_load += 1
        
        session.add(case)
        session.commit()
        
        # Audit log
        audit = AuditLog(
            case_id=case.id,
            action='case_allocated',
            performed_by='system',
            details=f"Allocated to DCA: {best_dca['name'] if best_dca else 'None'}"
        )
        session.add(audit)
        session.commit()
        
        return jsonify(case.to_dict()), 201
    finally:
        session.close()

@fedex_bp.route('/dashboard/fedex', methods=['GET'])
def get_fedex_dashboard():
    """FedEx enterprise dashboard metrics"""
    session = db.get_session()
    try:
        # Case metrics
        total_cases = session.query(Case).count()
        active_cases = session.query(Case).filter(Case.status.in_(['assigned', 'in_progress'])).count()
        resolved_cases = session.query(Case).filter(Case.status == 'resolved').count()
        
        # SLA metrics
        sla_breached = session.query(Case).filter(Case.sla_deadline < datetime.utcnow()).count()
        escalated_cases = session.query(Case).filter(Case.escalation_level > 0).count()
        
        # DCA metrics
        total_dcas = session.query(DCA).filter(DCA.status == 'active').count()
        avg_dca_utilization = session.query(DCA).with_entities(DCA.current_load, DCA.capacity).all()
        
        utilization = 0
        if avg_dca_utilization:
            total_load = sum([d[0] for d in avg_dca_utilization])
            total_capacity = sum([d[1] for d in avg_dca_utilization])
            utilization = (total_load / total_capacity * 100) if total_capacity > 0 else 0
        
        # Recovery metrics
        recovery_rates = session.query(Case).with_entities(Case.recovery_probability).all()
        avg_recovery = sum([r[0] for r in recovery_rates]) / len(recovery_rates) if recovery_rates else 0
        
        return jsonify({
            'total_cases': total_cases,
            'active_cases': active_cases,
            'resolved_cases': resolved_cases,
            'resolution_rate': round((resolved_cases / total_cases * 100), 1) if total_cases > 0 else 0,
            'sla_breached': sla_breached,
            'escalated_cases': escalated_cases,
            'sla_compliance': round(((total_cases - sla_breached) / total_cases * 100), 1) if total_cases > 0 else 100,
            'total_dcas': total_dcas,
            'avg_dca_utilization': round(utilization, 1),
            'avg_recovery_rate': round(avg_recovery * 100, 1)
        })
    finally:
        session.close()

@fedex_bp.route('/cases/<int:case_id>/update', methods=['PUT'])
def update_case_status():
    """Update case status with audit trail"""
    session = db.get_session()
    try:
        case_id = request.view_args['case_id']
        data = request.get_json()
        
        case = session.query(Case).filter(Case.id == case_id).first()
        if not case:
            return jsonify({'error': 'Case not found'}), 404
        
        old_status = case.status
        case.status = data.get('status', case.status)
        case.last_updated = datetime.utcnow()
        
        # Update DCA load if case resolved
        if case.status == 'resolved' and case.dca_id:
            dca = session.query(DCA).filter(DCA.id == case.dca_id).first()
            if dca and dca.current_load > 0:
                dca.current_load -= 1
        
        session.commit()
        
        # Audit log
        audit = AuditLog(
            case_id=case.id,
            action='status_updated',
            performed_by=data.get('updated_by', 'system'),
            details=f"Status changed from {old_status} to {case.status}"
        )
        session.add(audit)
        session.commit()
        
        return jsonify(case.to_dict())
    finally:
        session.close()

@fedex_bp.route('/audit/<int:case_id>', methods=['GET'])
def get_audit_trail():
    """Get audit trail for a case"""
    session = db.get_session()
    try:
        case_id = request.view_args['case_id']
        audits = session.query(AuditLog).filter(AuditLog.case_id == case_id).order_by(AuditLog.timestamp.desc()).all()
        return jsonify([audit.to_dict() for audit in audits])
    finally:
        session.close()