from datetime import datetime, timedelta

class SLAEngine:
    def __init__(self):
        self.sla_rules = {
            'Critical': {'days': 3, 'escalation_hours': 24},
            'High': {'days': 7, 'escalation_hours': 48},
            'Medium': {'days': 14, 'escalation_hours': 72},
            'Low': {'days': 30, 'escalation_hours': 168}
        }
        
        self.workflow_stages = {
            'assigned': {'next': 'in_progress', 'max_hours': 24},
            'in_progress': {'next': 'follow_up', 'max_hours': 72},
            'follow_up': {'next': 'resolved', 'max_hours': 168},
            'resolved': {'next': None, 'max_hours': 0}
        }
    
    def calculate_sla_deadline(self, priority_level, assigned_date=None):
        """Calculate SLA deadline based on priority"""
        if not assigned_date:
            assigned_date = datetime.utcnow()
        
        sla_config = self.sla_rules.get(priority_level, self.sla_rules['Low'])
        deadline = assigned_date + timedelta(days=sla_config['days'])
        
        return deadline
    
    def check_sla_breach(self, sla_deadline, current_time=None):
        """Check if SLA is breached"""
        if not sla_deadline:
            return False
        
        if not current_time:
            current_time = datetime.utcnow()
        
        return current_time > sla_deadline
    
    def get_sla_status(self, sla_deadline, current_time=None):
        """Get SLA status with time remaining"""
        if not sla_deadline:
            return {'status': 'no_sla', 'hours_remaining': 0}
        
        if not current_time:
            current_time = datetime.utcnow()
        
        time_diff = sla_deadline - current_time
        hours_remaining = time_diff.total_seconds() / 3600
        
        if hours_remaining <= 0:
            return {'status': 'breached', 'hours_remaining': hours_remaining}
        elif hours_remaining <= 24:
            return {'status': 'critical', 'hours_remaining': hours_remaining}
        elif hours_remaining <= 48:
            return {'status': 'warning', 'hours_remaining': hours_remaining}
        else:
            return {'status': 'on_track', 'hours_remaining': hours_remaining}
    
    def get_escalation_level(self, sla_deadline, current_time=None):
        """Determine escalation level based on SLA breach"""
        if not sla_deadline:
            return 0
        
        if not current_time:
            current_time = datetime.utcnow()
        
        if current_time <= sla_deadline:
            return 0  # No escalation
        
        days_breached = (current_time - sla_deadline).days
        
        if days_breached <= 1:
            return 1  # Level 1 escalation
        elif days_breached <= 3:
            return 2  # Level 2 escalation
        elif days_breached <= 7:
            return 3  # Level 3 escalation
        else:
            return 4  # Critical escalation
    
    def get_next_workflow_stage(self, current_stage):
        """Get next stage in workflow"""
        stage_config = self.workflow_stages.get(current_stage)
        return stage_config['next'] if stage_config else None
    
    def should_auto_escalate(self, stage, stage_start_time, current_time=None):
        """Check if case should auto-escalate to next stage"""
        if not current_time:
            current_time = datetime.utcnow()
        
        stage_config = self.workflow_stages.get(stage)
        if not stage_config:
            return False
        
        hours_in_stage = (current_time - stage_start_time).total_seconds() / 3600
        return hours_in_stage > stage_config['max_hours']

# Global instance
sla_engine = SLAEngine()