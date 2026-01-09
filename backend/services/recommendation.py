class RecommendationEngine:
    def __init__(self):
        self.action_rules = {
            'call': {'min_recovery': 0.6, 'max_contacts': 3, 'max_days': 30},
            'email': {'min_recovery': 0.4, 'max_contacts': 5, 'max_days': 60},
            'reminder': {'min_recovery': 0.3, 'max_contacts': 8, 'max_days': 90},
            'escalate': {'min_recovery': 0.2, 'max_contacts': 10, 'max_days': 120},
            'monitor': {'min_recovery': 0.0, 'max_contacts': 999, 'max_days': 999}
        }
    
    def recommend_action(self, recovery_probability, days_overdue, contact_attempts, amount_due):
        """AI-powered action recommendation"""
        
        # High recovery probability cases
        if recovery_probability >= 0.7:
            if contact_attempts < 2:
                return 'call'
            elif contact_attempts < 4:
                return 'email'
            else:
                return 'reminder'
        
        # Medium recovery probability cases
        elif recovery_probability >= 0.4:
            if days_overdue > 90 and amount_due > 10000:
                return 'escalate'
            elif contact_attempts < 5:
                return 'call'
            else:
                return 'email'
        
        # Low recovery probability cases
        elif recovery_probability >= 0.2:
            if days_overdue > 120:
                return 'escalate'
            elif contact_attempts < 8:
                return 'reminder'
            else:
                return 'monitor'
        
        # Very low recovery cases
        else:
            if amount_due > 20000:
                return 'escalate'
            else:
                return 'monitor'
    
    def get_action_details(self, action):
        """Get detailed action information"""
        action_details = {
            'call': {
                'description': 'Make direct phone call to customer',
                'priority': 'High',
                'expected_outcome': 'Immediate payment or payment plan',
                'timeline': '1-2 days'
            },
            'email': {
                'description': 'Send personalized email reminder',
                'priority': 'Medium',
                'expected_outcome': 'Customer response or partial payment',
                'timeline': '3-5 days'
            },
            'reminder': {
                'description': 'Send automated reminder notice',
                'priority': 'Medium',
                'expected_outcome': 'Customer acknowledgment',
                'timeline': '5-7 days'
            },
            'escalate': {
                'description': 'Escalate to senior collection team',
                'priority': 'Critical',
                'expected_outcome': 'Intensive collection effort',
                'timeline': 'Immediate'
            },
            'monitor': {
                'description': 'Monitor account for changes',
                'priority': 'Low',
                'expected_outcome': 'Passive monitoring',
                'timeline': 'Ongoing'
            }
        }
        return action_details.get(action, {})
    
    def get_next_actions(self, current_action, success=False):
        """Get recommended next actions based on current result"""
        if success:
            return ['monitor', 'follow_up']
        
        escalation_path = {
            'call': ['email', 'reminder'],
            'email': ['call', 'reminder'],
            'reminder': ['call', 'escalate'],
            'escalate': ['monitor'],
            'monitor': ['call', 'email']
        }
        
        return escalation_path.get(current_action, ['call'])

# Global instance
recommendation_engine = RecommendationEngine()