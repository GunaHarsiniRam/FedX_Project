class PrioritizationEngine:
    def __init__(self):
        self.weights = {
            'recovery_probability': 0.35,
            'amount_due': 0.25,
            'days_overdue': 0.25,
            'account_age': 0.15
        }
    
    def calculate_priority_score(self, amount_due, days_overdue, account_age, recovery_probability):
        """Calculate intelligent priority score"""
        
        # Normalize amount (higher amount = higher priority)
        amount_score = min(amount_due / 50000, 1.0)
        
        # Normalize days overdue (more overdue = higher priority)
        overdue_score = min(days_overdue / 365, 1.0)
        
        # Account age score (older accounts = slightly higher priority)
        age_score = min(account_age / 20, 1.0)
        
        # Recovery probability (higher chance = higher priority)
        recovery_score = recovery_probability
        
        # Calculate weighted priority score
        priority_score = (
            self.weights['recovery_probability'] * recovery_score +
            self.weights['amount_due'] * amount_score +
            self.weights['days_overdue'] * overdue_score +
            self.weights['account_age'] * age_score
        )
        
        return float(priority_score * 100)  # Scale to 0-100
    
    def get_priority_level(self, priority_score):
        """Get priority level based on score"""
        if priority_score >= 80:
            return 'Critical'
        elif priority_score >= 60:
            return 'High'
        elif priority_score >= 40:
            return 'Medium'
        else:
            return 'Low'
    
    def rank_cases(self, cases):
        """Rank cases by priority score"""
        return sorted(cases, key=lambda x: x.get('priority_score', 0), reverse=True)

# Global instance
prioritization_engine = PrioritizationEngine()