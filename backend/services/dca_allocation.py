from datetime import datetime, timedelta
import random

class DCAAllocator:
    def __init__(self):
        self.allocation_weights = {
            'performance': 0.4,
            'capacity': 0.3,
            'specialization': 0.2,
            'workload': 0.1
        }
    
    def allocate_case(self, case_data, available_dcas):
        """Intelligently allocate case to best DCA"""
        if not available_dcas:
            return None
            
        best_dca = None
        best_score = -1
        
        for dca in available_dcas:
            score = self._calculate_allocation_score(case_data, dca)
            if score > best_score:
                best_score = score
                best_dca = dca
                
        return best_dca
    
    def _calculate_allocation_score(self, case_data, dca):
        """Calculate allocation score for DCA"""
        # Performance score (0-1)
        performance_score = min(dca['performance_rating'] / 5.0, 1.0)
        
        # Capacity score (0-1) - prefer DCAs with available capacity
        capacity_score = max(0, (dca['capacity'] - dca['current_load']) / dca['capacity'])
        
        # Specialization match (0-1)
        specialization_score = self._get_specialization_match(case_data, dca)
        
        # Workload balance (0-1) - prefer less loaded DCAs
        workload_score = 1 - (dca['current_load'] / dca['capacity']) if dca['capacity'] > 0 else 0
        
        # Weighted final score
        final_score = (
            self.allocation_weights['performance'] * performance_score +
            self.allocation_weights['capacity'] * capacity_score +
            self.allocation_weights['specialization'] * specialization_score +
            self.allocation_weights['workload'] * workload_score
        )
        
        return final_score
    
    def _get_specialization_match(self, case_data, dca):
        """Check if DCA specialization matches case type"""
        debt_amount = case_data.get('debt_amount', 0)
        
        # Define case categories
        if debt_amount > 10000:
            case_type = 'high_value'
        elif debt_amount > 5000:
            case_type = 'commercial'
        else:
            case_type = 'retail'
            
        # Perfect match
        if dca['specialization'] == case_type:
            return 1.0
        # Partial match for high_value DCAs handling commercial
        elif dca['specialization'] == 'high_value' and case_type == 'commercial':
            return 0.8
        # Default match
        else:
            return 0.6

class SLAManager:
    def __init__(self):
        self.sla_rules = {
            'high_priority': 7,    # days
            'medium_priority': 14, # days
            'low_priority': 30     # days
        }
    
    def calculate_sla_deadline(self, priority_score):
        """Calculate SLA deadline based on priority"""
        if priority_score >= 80:
            days = self.sla_rules['high_priority']
        elif priority_score >= 50:
            days = self.sla_rules['medium_priority']
        else:
            days = self.sla_rules['low_priority']
            
        return datetime.utcnow() + timedelta(days=days)
    
    def check_sla_breach(self, sla_deadline):
        """Check if SLA is breached"""
        if not sla_deadline:
            return False
        return datetime.utcnow() > sla_deadline
    
    def get_escalation_level(self, days_overdue, sla_deadline):
        """Determine escalation level"""
        if not sla_deadline:
            return 0
            
        days_past_sla = (datetime.utcnow() - sla_deadline).days
        
        if days_past_sla <= 0:
            return 0
        elif days_past_sla <= 3:
            return 1  # Warning
        elif days_past_sla <= 7:
            return 2  # Critical
        else:
            return 3  # Severe

# Global instances
dca_allocator = DCAAllocator()
sla_manager = SLAManager()