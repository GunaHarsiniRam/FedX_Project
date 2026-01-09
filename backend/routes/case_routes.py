from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from database.db import db
from database.models import Case, DCA, AuditLog
from services.recovery_prediction import recovery_predictor
from services.prioritization import prioritization_engine
from services.recommendation import recommendation_engine
from services.sla_engine import sla_engine
from datetime import datetime, timedelta

case_bp = Blueprint('cases', __name__)

@case_bp.route('/cases', methods=['GET'])
@jwt_required()
def get_cases():
    """Get cases with filtering and pagination"""
    session = db.get_session()
    try:
        user_id = get_jwt_identity()
        claims = get_jwt()
        user_role = claims.get('role')
        
        # Build query based on role
        query = session.query(Case)
        
        if user_role == 'dca':
            # DCA users only see their assigned cases
            query = query.filter(Case.assigned_to == user_id)
        
        # Apply filters
        status = request.args.get('status')
        if status:
            query = query.filter(Case.status == status)
        
        priority = request.args.get('priority')
        if priority:
            if priority == 'high':
                query = query.filter(Case.priority_score >= 60)
            elif priority == 'critical':
                query = query.filter(Case.priority_score >= 80)
        
        # Pagination
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        total = query.count()
        cases = query.offset((page - 1) * per_page).limit(per_page).all()
        
        return jsonify({
            'cases': [case.to_dict() for case in cases],
            'total': total,
            'page': page,
            'per_page': per_page,
            'pages': (total + per_page - 1) // per_page
        })
        
    finally:
        session.close()

@case_bp.route('/cases', methods=['POST'])
@jwt_required()
def create_case():
    """Create new case with AI predictions"""
    session = db.get_session()
    try:
        data = request.get_json()
        user_id = get_jwt_identity()
        
        # Validate required fields
        required_fields = ['fedex_account_id', 'customer_name', 'amount_due', 'days_overdue', 'account_age']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Create case
        case = Case(
            fedex_account_id=data['fedex_account_id'],
            customer_name=data['customer_name'],
            amount_due=float(data['amount_due']),
            days_overdue=int(data['days_overdue']),
            account_age=int(data['account_age']),
            previous_recovery_rate=float(data.get('previous_recovery_rate', 0.5)),
            contact_attempts=int(data.get('contact_attempts', 0)),
            assigned_to=user_id,
            dca_id=1  # Default to first DCA
        )
        
        # AI Predictions with error handling
        try:
            case.recovery_probability = recovery_predictor.predict_recovery_probability(
                case.amount_due, case.days_overdue, case.account_age,
                case.previous_recovery_rate, case.contact_attempts
            )
        except Exception as e:
            print(f"Recovery prediction error: {e}")
            case.recovery_probability = 0.5  # Default value
        
        try:
            case.priority_score = prioritization_engine.calculate_priority_score(
                case.amount_due, case.days_overdue, case.account_age, case.recovery_probability
            )
        except Exception as e:
            print(f"Priority calculation error: {e}")
            case.priority_score = 50.0  # Default value
        
        try:
            case.recommended_action = recommendation_engine.recommend_action(
                case.recovery_probability, case.days_overdue, case.contact_attempts, case.amount_due
            )
        except Exception as e:
            print(f"Recommendation error: {e}")
            case.recommended_action = 'call'  # Default action
        
        # SLA Management
        try:
            priority_level = prioritization_engine.get_priority_level(case.priority_score)
            case.sla_deadline = sla_engine.calculate_sla_deadline(priority_level)
        except Exception as e:
            print(f"SLA calculation error: {e}")
            case.sla_deadline = datetime.utcnow() + timedelta(days=7)  # Default 7 days
        
        session.add(case)
        session.commit()
        
        # Audit log
        try:
            audit = AuditLog(
                case_id=case.id,
                user_id=user_id,
                action='case_created',
                details=f"Case created for {case.customer_name}"
            )
            session.add(audit)
            session.commit()
        except Exception as e:
            print(f"Audit log error: {e}")
        
        return jsonify(case.to_dict()), 201
        
    except Exception as e:
        session.rollback()
        print(f"Case creation error: {e}")
        return jsonify({'error': 'Failed to create case'}), 500
    finally:
        session.close()

@case_bp.route('/cases/<int:case_id>', methods=['GET'])
@jwt_required()
def get_case(case_id):
    """Get specific case details"""
    session = db.get_session()
    try:
        case = session.query(Case).filter(Case.id == case_id).first()
        if not case:
            return jsonify({'error': 'Case not found'}), 404
        
        return jsonify(case.to_dict())
        
    finally:
        session.close()

@case_bp.route('/cases/<int:case_id>/update', methods=['PUT'])
@jwt_required()
def update_case(case_id):
    """Update case status and details"""
    session = db.get_session()
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        case = session.query(Case).filter(Case.id == case_id).first()
        if not case:
            return jsonify({'error': 'Case not found'}), 404
        
        old_status = case.status
        
        # Update fields
        if 'status' in data:
            case.status = data['status']
        if 'contact_attempts' in data:
            case.contact_attempts = int(data['contact_attempts'])
        if 'recommended_action' in data:
            case.recommended_action = data['recommended_action']
        
        case.last_updated = datetime.utcnow()
        
        # Recalculate AI predictions if relevant data changed
        if 'contact_attempts' in data:
            case.recovery_probability = recovery_predictor.predict_recovery_probability(
                case.amount_due, case.days_overdue, case.account_age,
                case.previous_recovery_rate, case.contact_attempts
            )
            
            case.recommended_action = recommendation_engine.recommend_action(
                case.recovery_probability, case.days_overdue, case.contact_attempts, case.amount_due
            )
        
        session.commit()
        
        # Audit log
        audit = AuditLog(
            case_id=case.id,
            user_id=user_id,
            action='case_updated',
            details=f"Status changed from {old_status} to {case.status}"
        )
        session.add(audit)
        session.commit()
        
        return jsonify(case.to_dict())
        
    finally:
        session.close()

@case_bp.route('/cases/prioritized', methods=['GET'])
@jwt_required()
def get_prioritized_cases():
    """Get cases ranked by AI priority score"""
    session = db.get_session()
    try:
        user_id = get_jwt_identity()
        claims = get_jwt()
        user_role = claims.get('role')
        
        query = session.query(Case)
        
        if user_role == 'dca':
            query = query.filter(Case.assigned_to == user_id)
        
        # Get active cases only
        query = query.filter(Case.status.in_(['assigned', 'in_progress', 'follow_up']))
        
        # Order by priority score
        cases = query.order_by(Case.priority_score.desc()).limit(50).all()
        
        return jsonify([case.to_dict() for case in cases])
        
    finally:
        session.close()

@case_bp.route('/cases/<int:case_id>/audit', methods=['GET'])
@jwt_required()
def get_case_audit(case_id):
    """Get audit trail for a case"""
    session = db.get_session()
    try:
        audits = session.query(AuditLog).filter(
            AuditLog.case_id == case_id
        ).order_by(AuditLog.timestamp.desc()).all()
        
        return jsonify([audit.to_dict() for audit in audits])
        
    finally:
        session.close()