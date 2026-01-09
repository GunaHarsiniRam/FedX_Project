import numpy as np
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.models import Base, User, DCA, Case, AuditLog
from auth.jwt_utils import JWTManager
import random
from datetime import datetime, timedelta

def seed_sample_data():
    """Seed the database with comprehensive sample data"""
    
    # Create database connection
    engine = create_engine('sqlite:///fedex_dca_complete.db')
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    
    try:
        # Clear existing data
        session.query(AuditLog).delete()
        session.query(Case).delete()
        session.query(DCA).delete()
        session.query(User).delete()
        session.commit()
        
        print("Creating sample users...")
        # Create sample users
        users = [
            User(
                name='FedEx Admin',
                email='admin@fedex.com',
                password_hash=JWTManager.hash_password('admin123'),
                role='admin'
            ),
            User(
                name='Premier Collections Manager',
                email='dca@agency.com',
                password_hash=JWTManager.hash_password('dca123'),
                role='dca'
            ),
            User(
                name='John Smith',
                email='john@collections.com',
                password_hash=JWTManager.hash_password('user123'),
                role='dca'
            ),
            User(
                name='Sarah Wilson',
                email='sarah@recovery.com',
                password_hash=JWTManager.hash_password('user123'),
                role='dca'
            ),
            User(
                name='Mike Johnson',
                email='mike@swift.com',
                password_hash=JWTManager.hash_password('user123'),
                role='dca'
            )
        ]
        session.add_all(users)
        session.commit()
        
        print("Creating sample DCAs...")
        # Create DCAs with realistic data
        dcas = [
            DCA(
                name='Premier Collections Inc',
                contact_email='contact@premier.com',
                capacity=150,
                specialization='high_value',
                performance_rating=4.2,
                current_load=0
            ),
            DCA(
                name='Swift Recovery Solutions',
                contact_email='info@swift.com',
                capacity=200,
                specialization='commercial',
                performance_rating=3.8,
                current_load=0
            ),
            DCA(
                name='Metro Debt Services',
                contact_email='support@metro.com',
                capacity=100,
                specialization='retail',
                performance_rating=4.0,
                current_load=0
            ),
            DCA(
                name='Elite Collection Agency',
                contact_email='admin@elite.com',
                capacity=120,
                specialization='high_value',
                performance_rating=4.5,
                current_load=0
            ),
            DCA(
                name='Regional Recovery Corp',
                contact_email='team@regional.com',
                capacity=180,
                specialization='commercial',
                performance_rating=3.9,
                current_load=0
            )
        ]
        session.add_all(dcas)
        session.commit()
        
        print("Creating sample cases...")
        # Create realistic cases
        np.random.seed(42)
        random.seed(42)
        
        # Realistic company names
        companies = [
            'ABC Manufacturing Corp', 'XYZ Logistics Inc', 'Global Shipping Solutions',
            'Metro Transport LLC', 'Prime Delivery Services', 'Swift Express Co',
            'Reliable Freight Systems', 'Quick Ship International', 'Fast Track Logistics',
            'Express Solutions Group', 'Dynamic Transport Inc', 'Rapid Delivery Corp',
            'Elite Shipping Services', 'Premier Logistics LLC', 'Advanced Transport Co',
            'Superior Freight Inc', 'Quality Express Services', 'Professional Logistics',
            'Efficient Transport Group', 'Strategic Shipping Solutions'
        ]
        
        # Status distribution for realism
        statuses = ['assigned', 'in_progress', 'follow_up', 'resolved']
        status_weights = [0.3, 0.25, 0.25, 0.2]  # More active cases
        
        cases = []
        for i in range(200):  # Create 200 cases
            # Generate realistic case data
            company_name = random.choice(companies)
            customer_name = f"{company_name} #{i+1:03d}"
            
            # Realistic amount distribution (log-normal)
            amount_due = round(np.random.lognormal(8.5, 1.2), 2)  # Mean ~$5000, range $500-$50000
            amount_due = max(500, min(50000, amount_due))  # Cap between $500-$50000
            
            # Days overdue with realistic distribution
            days_overdue = max(1, int(np.random.exponential(45)))  # Most cases 1-90 days
            days_overdue = min(365, days_overdue)  # Cap at 1 year
            
            # Account age (years with company)
            account_age = max(1, int(np.random.gamma(2, 3)))  # 1-20 years, avg ~6 years
            account_age = min(20, account_age)
            
            # Previous recovery rate based on account history
            if account_age > 10:
                prev_recovery = random.uniform(0.6, 0.9)  # Older accounts more reliable
            elif account_age > 5:
                prev_recovery = random.uniform(0.4, 0.7)  # Medium accounts
            else:
                prev_recovery = random.uniform(0.2, 0.5)  # Newer accounts less predictable
            
            # Contact attempts
            contact_attempts = random.randint(0, 12)
            
            # Assign to DCA and user
            dca_id = random.randint(1, 5)
            assigned_to = random.randint(2, 5)  # DCA users only
            
            # Status with realistic distribution
            status = random.choices(statuses, weights=status_weights)[0]
            
            # Create case
            case = Case(
                fedex_account_id=f"FX{random.randint(100000, 999999)}",
                customer_name=customer_name,
                amount_due=amount_due,
                days_overdue=days_overdue,
                account_age=account_age,
                previous_recovery_rate=prev_recovery,
                contact_attempts=contact_attempts,
                dca_id=dca_id,
                assigned_to=assigned_to,
                status=status,
                sla_deadline=datetime.utcnow() + timedelta(days=random.randint(1, 30)),
                assigned_at=datetime.utcnow() - timedelta(days=random.randint(0, 30)),
                last_updated=datetime.utcnow() - timedelta(days=random.randint(0, 7))
            )
            
            cases.append(case)
        
        session.add_all(cases)
        session.commit()
        
        print("Updating DCA loads...")
        # Update DCA current loads
        for dca in dcas:
            active_cases = session.query(Case).filter(
                Case.dca_id == dca.id,
                Case.status.in_(['assigned', 'in_progress', 'follow_up'])
            ).count()
            dca.current_load = active_cases
        
        session.commit()
        
        print("Creating audit logs...")
        # Create sample audit logs
        audit_logs = []
        case_ids = [case.id for case in cases[:50]]  # Audit logs for first 50 cases
        
        actions = [
            'case_created', 'status_updated', 'contact_made', 'payment_received',
            'case_assigned', 'escalated', 'note_added', 'follow_up_scheduled'
        ]
        
        for i in range(100):  # 100 audit entries
            audit = AuditLog(
                case_id=random.choice(case_ids),
                user_id=random.randint(1, 5),
                action=random.choice(actions),
                details=f"Sample audit entry #{i+1}",
                timestamp=datetime.utcnow() - timedelta(days=random.randint(0, 30))
            )
            audit_logs.append(audit)
        
        session.add_all(audit_logs)
        session.commit()
        
        # Print summary
        total_users = session.query(User).count()
        total_dcas = session.query(DCA).count()
        total_cases = session.query(Case).count()
        total_audits = session.query(AuditLog).count()
        
        print(f"\nSample data created successfully!")
        print(f"   Users: {total_users}")
        print(f"   DCAs: {total_dcas}")
        print(f"   Cases: {total_cases}")
        print(f"   Audit Logs: {total_audits}")
        print(f"\nLogin Credentials:")
        print(f"   Admin: admin@fedex.com / admin123")
        print(f"   DCA:   dca@agency.com / dca123")
        
    except Exception as e:
        print(f"Error creating sample data: {e}")
        session.rollback()
        raise
    finally:
        session.close()

if __name__ == "__main__":
    seed_sample_data()