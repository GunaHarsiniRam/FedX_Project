import sys
sys.path.append('.')

from database.db import db
from database.models import Case, AuditLog
import random
from datetime import datetime, timedelta

def add_sample_cases():
    session = db.get_session()
    
    try:
        sample_cases = [
            {
                'fedex_account_id': 'FX987654',
                'customer_name': 'TechCorp Solutions Inc',
                'amount_due': 15750.00,
                'days_overdue': 45,
                'account_age': 8,
                'previous_recovery_rate': 0.75,
                'contact_attempts': 2
            },
            {
                'fedex_account_id': 'FX876543',
                'customer_name': 'Global Manufacturing Ltd',
                'amount_due': 8900.50,
                'days_overdue': 120,
                'account_age': 15,
                'previous_recovery_rate': 0.85,
                'contact_attempts': 6
            },
            {
                'fedex_account_id': 'FX765432',
                'customer_name': 'Rapid Delivery Services',
                'amount_due': 3250.75,
                'days_overdue': 30,
                'account_age': 5,
                'previous_recovery_rate': 0.60,
                'contact_attempts': 1
            },
            {
                'fedex_account_id': 'FX654321',
                'customer_name': 'Metro Logistics Group',
                'amount_due': 22500.00,
                'days_overdue': 90,
                'account_age': 12,
                'previous_recovery_rate': 0.80,
                'contact_attempts': 4
            },
            {
                'fedex_account_id': 'FX543210',
                'customer_name': 'Express Freight Co',
                'amount_due': 5600.25,
                'days_overdue': 15,
                'account_age': 3,
                'previous_recovery_rate': 0.45,
                'contact_attempts': 0
            }
        ]
        
        cases_added = []
        for case_data in sample_cases:
            case = Case(
                fedex_account_id=case_data['fedex_account_id'],
                customer_name=case_data['customer_name'],
                amount_due=case_data['amount_due'],
                days_overdue=case_data['days_overdue'],
                account_age=case_data['account_age'],
                previous_recovery_rate=case_data['previous_recovery_rate'],
                contact_attempts=case_data['contact_attempts'],
                dca_id=random.randint(1, 5),
                assigned_to=random.randint(2, 5),
                status=random.choice(['assigned', 'in_progress', 'follow_up']),
                recovery_probability=case_data['previous_recovery_rate'] * random.uniform(0.8, 1.2),
                priority_score=random.uniform(40, 90),
                recommended_action=random.choice(['call', 'email', 'reminder', 'escalate']),
                sla_deadline=datetime.utcnow() + timedelta(days=random.randint(1, 30)),
                assigned_at=datetime.utcnow() - timedelta(days=random.randint(0, 10)),
                last_updated=datetime.utcnow() - timedelta(days=random.randint(0, 3))
            )
            
            session.add(case)
            cases_added.append(case)
        
        session.commit()
        
        for case in cases_added:
            audit = AuditLog(
                case_id=case.id,
                user_id=1,
                action='case_created',
                details=f"Sample case created for {case.customer_name}",
                timestamp=case.assigned_at
            )
            session.add(audit)
        
        session.commit()
        
        print(f"Added {len(sample_cases)} new sample cases successfully!")
        
        total_cases = session.query(Case).count()
        print(f"Total cases in database: {total_cases}")
        
    except Exception as e:
        session.rollback()
        print(f"Error adding sample cases: {e}")
    finally:
        session.close()

if __name__ == "__main__":
    add_sample_cases()