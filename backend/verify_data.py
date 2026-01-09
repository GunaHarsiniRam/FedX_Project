import sys
sys.path.append('.')

from database.db import db
from database.models import User, DCA, Case, AuditLog

def check_data():
    session = db.get_session()
    
    try:
        users = session.query(User).count()
        dcas = session.query(DCA).count()
        cases = session.query(Case).count()
        audits = session.query(AuditLog).count()
        
        print("DATABASE CONTENTS:")
        print(f"Users: {users}")
        print(f"DCAs: {dcas}")
        print(f"Cases: {cases}")
        print(f"Audit Logs: {audits}")
        
        if cases > 0:
            print("\\nSAMPLE CASES:")
            sample_cases = session.query(Case).limit(5).all()
            for case in sample_cases:
                print(f"  {case.customer_name}: ${case.amount_due:,.2f} ({case.days_overdue} days)")
        
        if dcas > 0:
            print("\\nDCA PERFORMANCE:")
            dca_list = session.query(DCA).all()
            for dca in dca_list:
                print(f"  {dca.name}: {dca.current_load}/{dca.capacity} ({dca.performance_rating}/5.0)")
                
        print("\\nLOGIN CREDENTIALS:")
        print("  Admin: admin@fedex.com / admin123")
        print("  DCA:   dca@agency.com / dca123")
        
    finally:
        session.close()

if __name__ == "__main__":
    check_data()