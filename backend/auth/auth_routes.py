from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from database.db import db
from database.models import User
from auth.jwt_utils import JWTManager

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    """User login endpoint"""
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        if not email or not password:
            return jsonify({'error': 'Email and password required'}), 400
        
        session = db.get_session()
        user = session.query(User).filter(User.email == email).first()
        
        if not user or not JWTManager.check_password(user.password_hash, password):
            session.close()
            return jsonify({'error': 'Invalid credentials'}), 401
        
        token = JWTManager.generate_token(user.id, user.role)
        
        session.close()
        return jsonify({
            'token': token,
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': user.role
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/register', methods=['POST'])
def register():
    """User registration endpoint"""
    try:
        data = request.get_json()
        
        session = db.get_session()
        
        # Check if user exists
        existing_user = session.query(User).filter(User.email == data['email']).first()
        if existing_user:
            session.close()
            return jsonify({'error': 'User already exists'}), 400
        
        # Create new user
        user = User(
            name=data['name'],
            email=data['email'],
            password_hash=JWTManager.hash_password(data['password']),
            role=data.get('role', 'dca')
        )
        
        session.add(user)
        session.commit()
        
        token = JWTManager.generate_token(user.id, user.role)
        
        session.close()
        return jsonify({
            'token': token,
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'role': user.role
            }
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Get current user profile"""
    try:
        user_id = get_jwt_identity()
        session = db.get_session()
        
        user = session.query(User).filter(User.id == user_id).first()
        if not user:
            session.close()
            return jsonify({'error': 'User not found'}), 404
        
        session.close()
        return jsonify({
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'role': user.role
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500