from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import Config
from database.db import db
from auth.auth_routes import auth_bp
from routes.case_routes import case_bp
from routes.dashboard_routes import dashboard_bp
from routes.ai_routes import ai_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize extensions
    CORS(app)
    jwt = JWTManager(app)
    
    # Initialize database
    db.create_tables()
    db.seed_complete_data()
    
    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(case_bp, url_prefix='/api')
    app.register_blueprint(dashboard_bp, url_prefix='/api')
    app.register_blueprint(ai_bp, url_prefix='/api/ai')
    
    @app.route('/')
    def health_check():
        return {
            'status': 'FedEx DCA Management Platform API',
            'version': '3.0',
            'features': [
                'JWT Authentication',
                'Role-based Access Control',
                'AI-powered Recovery Prediction',
                'Smart Case Prioritization',
                'Intelligent Recommendations',
                'SLA Management',
                'Real-time Dashboards',
                'Complete Audit Trail'
            ]
        }
    
    @app.route('/api/health')
    def api_health():
        return {'status': 'healthy', 'timestamp': '2024-01-08T12:00:00Z'}
    
    return app

if __name__ == '__main__':
    app = create_app()
    print("🚀 Starting FedEx DCA Management Platform...")
    print("📊 Features: Authentication, AI Predictions, Dashboards, SLA Management")
    print("🔐 Default Login: admin@fedex.com / admin123")
    print("🏢 DCA Login: dca@agency.com / dca123")
    app.run(debug=True, port=5000, host='0.0.0.0')