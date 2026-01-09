from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.models import Base, User, DCA, Case, AuditLog
from auth.jwt_utils import JWTManager
import numpy as np
import random
from datetime import datetime, timedelta

class Database:
    def __init__(self, database_url='sqlite:///fedex_dca_complete.db'):
        self.engine = create_engine(database_url)
        self.SessionLocal = sessionmaker(bind=self.engine)
        
    def create_tables(self):
        Base.metadata.create_all(bind=self.engine)
        
    def get_session(self):
        return self.SessionLocal()
        
    def seed_complete_data(self):
        session = self.get_session()
        
        try:
            # Check if data exists
            if session.query(User).count() > 0:
                return
            
            print("Seeding database with sample data...")
            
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
            
            # Create DCAs
            dcas = [
                DCA(name='Premier Collections Inc', contact_email='contact@premier.com', 
                    capacity=150, specialization='high_value', performance_rating=4.2),
                DCA(name='Swift Recovery Solutions', contact_email='info@swift.com', 
                    capacity=200, specialization='commercial', performance_rating=3.8),
                DCA(name='Metro Debt Services', contact_email='support@metro.com', 
                    capacity=100, specialization='retail', performance_rating=4.0),
                DCA(name='Elite Collection Agency', contact_email='admin@elite.com', 
                    capacity=120, specialization='high_value', performance_rating=4.5),
                DCA(name='Regional Recovery Corp', contact_email='team@regional.com', 
                    capacity=180, specialization='commercial', performance_rating=3.9)
            ]
            session.add_all(dcas)
            session.commit()
            
            # Create realistic cases
            np.random.seed(42)
            random.seed(42)
            
            companies = [
                'ABC Manufacturing Corp', 'XYZ Logistics Inc', 'Global Shipping Solutions',
                'Metro Transport LLC', 'Prime Delivery Services', 'Swift Express Co',
                'Reliable Freight Systems', 'Quick Ship International', 'Fast Track Logistics',
                'Express Solutions Group', 'Dynamic Transport Inc', 'Rapid Delivery Corp'
            ]
            
            statuses = ['assigned', 'in_progress', 'follow_up', 'resolved']
            status_weights = [0.3, 0.25, 0.25, 0.2]
            
            cases = []
            for i in range(150):
                company_name = random.choice(companies)
                customer_name = f"{company_name} #{i+1:03d}"
                
                # Realistic distributions
                amount_due = round(np.random.lognormal(8.5, 1.2), 2)
                amount_due = max(500, min(50000, amount_due))
                
                days_overdue = max(1, int(np.random.exponential(45)))
                days_overdue = min(365, days_overdue)
                
                account_age = max(1, int(np.random.gamma(2, 3)))
                account_age = min(20, account_age)
                
                if account_age > 10:
                    prev_recovery = random.uniform(0.6, 0.9)
                elif account_age > 5:
                    prev_recovery = random.uniform(0.4, 0.7)
                else:
                    prev_recovery = random.uniform(0.2, 0.5)
                
                contact_attempts = random.randint(0, 12)
                dca_id = random.randint(1, 5)
                assigned_to = random.randint(2, 5)
                status = random.choices(statuses, weights=status_weights)[0]
                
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
            
            # Update DCA loads
            for dca in dcas:
                active_cases = session.query(Case).filter(
                    Case.dca_id == dca.id,
                    Case.status.in_(['assigned', 'in_progress', 'follow_up'])
                ).count()
                dca.current_load = active_cases
            
            session.commit()
            
            # Create audit logs
            actions = ['case_created', 'status_updated', 'contact_made', 'payment_received']
            audit_logs = []
            
            for i in range(50):
                audit = AuditLog(
                    case_id=random.randint(1, 50),
                    user_id=random.randint(1, 5),
                    action=random.choice(actions),
                    details=f"Sample audit entry #{i+1}",
                    timestamp=datetime.utcnow() - timedelta(days=random.randint(0, 30))
                )
                audit_logs.append(audit)
            
            session.add_all(audit_logs)
            session.commit()
            
            print(f"Database seeded with {len(cases)} cases, {len(dcas)} DCAs, and {len(users)} users")
            
        finally:
            session.close()

# Global instance
db = Database()