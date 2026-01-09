import requests
import json

def test_case_creation():
    # Login first to get token
    login_data = {
        'email': 'admin@fedex.com',
        'password': 'admin123'
    }
    
    try:
        # Login
        login_response = requests.post('http://localhost:5000/api/auth/login', json=login_data)
        if login_response.status_code != 200:
            print(f"Login failed: {login_response.text}")
            return
        
        token = login_response.json()['token']
        headers = {'Authorization': f'Bearer {token}'}
        
        # Test case data
        case_data = {
            'fedex_account_id': 'FX999999',
            'customer_name': 'Test Company Inc',
            'amount_due': 5000.00,
            'days_overdue': 30,
            'account_age': 5,
            'previous_recovery_rate': 0.7,
            'contact_attempts': 1
        }
        
        # Create case
        response = requests.post('http://localhost:5000/api/cases', json=case_data, headers=headers)
        
        if response.status_code == 201:
            print("✅ Case creation successful!")
            case = response.json()
            print(f"   Case ID: {case['id']}")
            print(f"   Customer: {case['customer_name']}")
            print(f"   Recovery Probability: {case['recovery_probability']:.1%}")
            print(f"   Priority Score: {case['priority_score']:.1f}")
            print(f"   Recommended Action: {case['recommended_action']}")
        else:
            print(f"❌ Case creation failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to backend. Make sure it's running on http://localhost:5000")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_case_creation()