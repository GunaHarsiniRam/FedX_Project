from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import timedelta

class JWTManager:
    @staticmethod
    def generate_token(user_id, role):
        """Generate JWT token with user info"""
        additional_claims = {"role": role}
        return create_access_token(
            identity=user_id,
            additional_claims=additional_claims,
            expires_delta=timedelta(hours=24)
        )
    
    @staticmethod
    def hash_password(password):
        """Hash password for storage"""
        return generate_password_hash(password)
    
    @staticmethod
    def check_password(password_hash, password):
        """Verify password against hash"""
        return check_password_hash(password_hash, password)