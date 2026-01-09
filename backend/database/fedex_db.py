from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.fedex_models import Base, DCA, Case, AuditLog
import random

class FedExDatabase:
    def __init__(self, database_url='sqlite:///fedex_dca_system.db'):
        self.engine = create_engine(database_url)
        self.SessionLocal = sessionmaker(bind=self.engine)
        
    def create_tables(self):
        Base.metadata.create_all(bind=self.engine)
        
    def get_session(self):
        return self.SessionLocal()
        
    def seed_fedex_data(self):
        session = self.get_session()
        
        # Check if data already exists
        if session.query(DCA).count() > 0:
            session.close()
            return
            
        # Create sample DCAs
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
        
        # Create sample cases with FedEx account IDs
        random.seed(42)
        sample_cases = []
        
        customer_names = ['ABC Corp', 'XYZ Industries', 'Global Logistics', 'Metro Shipping', 
                         'Prime Transport', 'Swift Delivery', 'Express Solutions', 'Fast Track Inc',
                         'Reliable Freight', 'Quick Ship Co']
        
        for i in range(100):
            case = Case(
                fedex_account_id=f"FX{random.randint(100000, 999999)}",
                customer_name=random.choice(customer_names) + f" #{i+1}",
                debt_amount=random.uniform(1000, 50000),
                days_overdue=random.randint(1, 365),
                customer_age=random.randint(1, 20),  # Account age in years
                previous_payments=random.randint(0, 10),
                contact_attempts=random.randint(0, 15),
                dca_id=random.choice([1, 2, 3, 4, 5])
            )
            sample_cases.append(case)
            
        session.add_all(sample_cases)
        session.commit()
        
        # Update DCA loads
        for dca in dcas:
            assigned_cases = session.query(Case).filter(Case.dca_id == dca.id).count()
            dca.current_load = assigned_cases
            
        session.commit()
        session.close()

# Global instance
fedex_db = FedExDatabase()