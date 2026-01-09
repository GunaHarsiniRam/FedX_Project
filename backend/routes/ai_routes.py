from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from services.recovery_prediction import recovery_predictor
from services.prioritization import prioritization_engine
from services.recommendation import recommendation_engine
from services.sla_engine import sla_engine

ai_bp = Blueprint('ai', __name__)

@ai_bp.route('/predict', methods=['POST'])
@jwt_required()
def predict_recovery():
    """AI-powered recovery probability prediction"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['amount_due', 'days_overdue', 'account_age']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Get prediction
        probability = recovery_predictor.predict_recovery_probability(
            float(data['amount_due']),
            int(data['days_overdue']),
            int(data['account_age']),
            float(data.get('previous_recovery_rate', 0.0)),
            int(data.get('contact_attempts', 0))
        )
        
        # Calculate priority score
        priority_score = prioritization_engine.calculate_priority_score(
            float(data['amount_due']),
            int(data['days_overdue']),
            int(data['account_age']),
            probability
        )
        
        priority_level = prioritization_engine.get_priority_level(priority_score)
        
        # Get recommendation
        recommended_action = recommendation_engine.recommend_action(
            probability,
            int(data['days_overdue']),
            int(data.get('contact_attempts', 0)),
            float(data['amount_due'])
        )
        
        action_details = recommendation_engine.get_action_details(recommended_action)
        
        # Calculate SLA deadline
        sla_deadline = sla_engine.calculate_sla_deadline(priority_level)
        
        return jsonify({
            'recovery_probability': round(probability, 3),
            'priority_score': round(priority_score, 2),
            'priority_level': priority_level,
            'recommended_action': recommended_action,
            'action_details': action_details,
            'sla_deadline': sla_deadline.isoformat(),
            'confidence': 'high' if abs(probability - 0.5) > 0.3 else 'medium'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/prioritize', methods=['POST'])
@jwt_required()
def prioritize_cases():
    """Prioritize multiple cases using AI"""
    try:
        data = request.get_json()
        cases = data.get('cases', [])
        
        if not cases:
            return jsonify({'error': 'No cases provided'}), 400
        
        # Calculate priority for each case
        prioritized_cases = []
        for case in cases:
            # Get AI predictions
            probability = recovery_predictor.predict_recovery_probability(
                float(case['amount_due']),
                int(case['days_overdue']),
                int(case['account_age']),
                float(case.get('previous_recovery_rate', 0.0)),
                int(case.get('contact_attempts', 0))
            )
            
            priority_score = prioritization_engine.calculate_priority_score(
                float(case['amount_due']),
                int(case['days_overdue']),
                int(case['account_age']),
                probability
            )
            
            case_with_priority = case.copy()
            case_with_priority.update({
                'recovery_probability': round(probability, 3),
                'priority_score': round(priority_score, 2),
                'priority_level': prioritization_engine.get_priority_level(priority_score)
            })
            
            prioritized_cases.append(case_with_priority)
        
        # Sort by priority score
        prioritized_cases = prioritization_engine.rank_cases(prioritized_cases)
        
        return jsonify({
            'prioritized_cases': prioritized_cases,
            'total_cases': len(prioritized_cases)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/recommend', methods=['POST'])
@jwt_required()
def get_recommendation():
    """Get AI-powered action recommendation"""
    try:
        data = request.get_json()
        
        recommended_action = recommendation_engine.recommend_action(
            float(data['recovery_probability']),
            int(data['days_overdue']),
            int(data.get('contact_attempts', 0)),
            float(data['amount_due'])
        )
        
        action_details = recommendation_engine.get_action_details(recommended_action)
        next_actions = recommendation_engine.get_next_actions(recommended_action)
        
        return jsonify({
            'recommended_action': recommended_action,
            'action_details': action_details,
            'next_actions': next_actions,
            'reasoning': f"Based on {data['recovery_probability']:.1%} recovery probability and {data['days_overdue']} days overdue"
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/sla-status', methods=['POST'])
@jwt_required()
def get_sla_status():
    """Get SLA status and recommendations"""
    try:
        data = request.get_json()
        
        # Calculate priority level
        priority_score = float(data.get('priority_score', 50))
        priority_level = prioritization_engine.get_priority_level(priority_score)
        
        # Get SLA deadline
        sla_deadline = sla_engine.calculate_sla_deadline(priority_level)
        
        # Get SLA status
        sla_status = sla_engine.get_sla_status(sla_deadline)
        
        # Get escalation level if breached
        escalation_level = sla_engine.get_escalation_level(sla_deadline)
        
        return jsonify({
            'priority_level': priority_level,
            'sla_deadline': sla_deadline.isoformat(),
            'sla_status': sla_status,
            'escalation_level': escalation_level,
            'requires_immediate_action': sla_status['status'] in ['critical', 'breached']
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ai_bp.route('/model-info', methods=['GET'])
@jwt_required()
def get_model_info():
    """Get information about AI models"""
    return jsonify({
        'recovery_model': {
            'type': 'Random Forest Classifier',
            'features': ['amount_due', 'days_overdue', 'account_age', 'previous_recovery_rate', 'contact_attempts'],
            'accuracy': '85%+',
            'last_trained': 'Current session'
        },
        'prioritization_engine': {
            'type': 'Multi-factor Weighted Scoring',
            'factors': ['recovery_probability', 'amount_due', 'days_overdue', 'account_age'],
            'weights': {
                'recovery_probability': 0.35,
                'amount_due': 0.25,
                'days_overdue': 0.25,
                'account_age': 0.15
            }
        },
        'recommendation_engine': {
            'type': 'Rule-based Decision Tree',
            'actions': ['call', 'email', 'reminder', 'escalate', 'monitor'],
            'factors': ['recovery_probability', 'days_overdue', 'contact_attempts', 'amount_due']
        }
    })