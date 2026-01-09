import sys
sys.path.append('.')

from database.db import db
from database.models import Case, AuditLog
import random
from datetime import datetime, timedelta

def add_sample_cases():
    """Add more sample cases for testing"""
    session = db.get_session()
    
    try:
        # Sample case data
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
            },
            {
                'fedex_account_id': 'FX432109',
                'customer_name': 'Premium Transport LLC',
                'amount_due': 18750.00,
                'days_overdue': 180,
                'account_age': 20,
                'previous_recovery_rate': 0.90,
                'contact_attempts': 8
            },
            {
                'fedex_account_id': 'FX321098',
                'customer_name': 'Swift Cargo Solutions',
                'amount_due': 7200.00,
                'days_overdue': 60,
                'account_age': 7,
                'previous_recovery_rate': 0.70,
                'contact_attempts': 3
            },
            {
                'fedex_account_id': 'FX210987',
                'customer_name': 'Reliable Shipping Inc',
                'amount_due': 12300.50,
                'days_overdue': 75,
                'account_age': 10,
                'previous_recovery_rate': 0.78,
                'contact_attempts': 5
            },
            {
                'fedex_account_id': 'FX109876',
                'customer_name': 'Dynamic Logistics Corp',
                'amount_due': 4850.75,
                'days_overdue': 25,
                'account_age': 4,
                'previous_recovery_rate': 0.55,
                'contact_attempts': 1
            },
            {
                'fedex_account_id': 'FX098765',
                'customer_name': 'Elite Transport Group',
                'amount_due': 28900.00,
                'days_overdue': 150,
                'account_age': 18,
                'previous_recovery_rate': 0.88,
                'contact_attempts': 7
            }
        ]
        
        # Add cases to database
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
                last_updated=datetime.utcnow() - timedelta(days=random.randint(0, 3))\n            )\n            \n            session.add(case)\n            cases_added.append(case)\n        \n        session.commit()\n        \n        # Add audit logs for new cases\n        for case in cases_added:\n            audit = AuditLog(\n                case_id=case.id,\n                user_id=1,  # Admin user\n                action='case_created',\n                details=f\"Sample case created for {case.customer_name}\",\n                timestamp=case.assigned_at\n            )\n            session.add(audit)\n        \n        session.commit()\n        \n        print(f\"Added {len(sample_cases)} new sample cases successfully!\")\n        \n        # Show summary\n        total_cases = session.query(Case).count()\n        print(f\"Total cases in database: {total_cases}\")\n        \n    except Exception as e:\n        session.rollback()\n        print(f\"Error adding sample cases: {e}\")\n    finally:\n        session.close()\n\nif __name__ == \"__main__\":\n    add_sample_cases()