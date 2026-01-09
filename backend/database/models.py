from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime, timedelta

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)  # 'admin', 'dca'
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'is_active': self.is_active
        }

class DCA(Base):
    __tablename__ = 'dcas'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    contact_email = Column(String(100), nullable=False)
    performance_rating = Column(Float, default=0.0)
    capacity = Column(Integer, default=100)
    current_load = Column(Integer, default=0)
    specialization = Column(String(50))
    status = Column(String(20), default='active')
    created_at = Column(DateTime, default=datetime.utcnow)
    
    cases = relationship("Case", back_populates="dca")
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'contact_email': self.contact_email,
            'performance_rating': round(self.performance_rating, 2),
            'capacity': self.capacity,
            'current_load': self.current_load,
            'utilization': round((self.current_load / self.capacity * 100), 1) if self.capacity > 0 else 0,
            'specialization': self.specialization,
            'status': self.status
        }

class Case(Base):
    __tablename__ = 'cases'
    
    id = Column(Integer, primary_key=True)
    fedex_account_id = Column(String(50), nullable=False)
    customer_name = Column(String(100), nullable=False)
    amount_due = Column(Float, nullable=False)
    days_overdue = Column(Integer, nullable=False)
    account_age = Column(Integer, nullable=False)
    previous_recovery_rate = Column(Float, default=0.0)
    contact_attempts = Column(Integer, default=0)
    
    # DCA Assignment
    dca_id = Column(Integer, ForeignKey('dcas.id'))
    dca = relationship("DCA", back_populates="cases")
    assigned_to = Column(Integer, ForeignKey('users.id'))
    
    # AI Predictions
    recovery_probability = Column(Float, default=0.0)
    priority_score = Column(Float, default=0.0)
    recommended_action = Column(String(50), default='call')
    
    # SLA & Status
    sla_deadline = Column(DateTime)
    status = Column(String(20), default='assigned')
    escalation_level = Column(Integer, default=0)
    
    # Audit
    assigned_at = Column(DateTime, default=datetime.utcnow)
    last_updated = Column(DateTime, default=datetime.utcnow)
    created_by = Column(String(50), default='system')
    
    def to_dict(self):
        return {
            'id': self.id,
            'fedex_account_id': self.fedex_account_id,
            'customer_name': self.customer_name,
            'amount_due': self.amount_due,
            'days_overdue': self.days_overdue,
            'account_age': self.account_age,
            'previous_recovery_rate': self.previous_recovery_rate,
            'contact_attempts': self.contact_attempts,
            'dca_id': self.dca_id,
            'dca_name': self.dca.name if self.dca else None,
            'recovery_probability': round(self.recovery_probability, 3),
            'priority_score': round(self.priority_score, 2),
            'recommended_action': self.recommended_action,
            'sla_deadline': self.sla_deadline.isoformat() if self.sla_deadline else None,
            'status': self.status,
            'escalation_level': self.escalation_level,
            'assigned_at': self.assigned_at.isoformat() if self.assigned_at else None,
            'last_updated': self.last_updated.isoformat() if self.last_updated else None,
            'sla_breach': self.sla_deadline < datetime.utcnow() if self.sla_deadline else False
        }

class AuditLog(Base):
    __tablename__ = 'audit_logs'
    
    id = Column(Integer, primary_key=True)
    case_id = Column(Integer, ForeignKey('cases.id'))
    user_id = Column(Integer, ForeignKey('users.id'))
    action = Column(String(100), nullable=False)
    details = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'case_id': self.case_id,
            'user_id': self.user_id,
            'action': self.action,
            'details': self.details,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }