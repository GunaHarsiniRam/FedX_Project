import joblib
import numpy as np
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import random

class RecoveryPredictor:
    def __init__(self):
        self.model = None
        self.scaler = None
        self.load_model()
    
    def load_model(self):
        """Load trained model and scaler"""
        try:
            if os.path.exists('ml/recovery_model.pkl') and os.path.exists('ml/scaler.pkl'):
                self.model = joblib.load('ml/recovery_model.pkl')
                self.scaler = joblib.load('ml/scaler.pkl')
            else:
                self.train_model()
        except Exception as e:
            print(f"Error loading model: {e}")
            self.use_heuristic_model()
    
    def train_model(self):
        """Train ML model for recovery prediction"""
        try:
            from ml.train_model import train_recovery_model
            self.model, self.scaler = train_recovery_model()
        except Exception as e:
            print(f"Error training model: {e}")
            self.use_heuristic_model()
    
    def use_heuristic_model(self):
        """Fallback to heuristic model"""
        self.model = None
        self.scaler = None
    
    def predict_recovery_probability(self, amount_due, days_overdue, account_age, previous_recovery_rate, contact_attempts):
        """Predict recovery probability using ML or heuristic model"""
        
        if self.model and self.scaler:
            # Use ML model
            features = np.array([[amount_due, days_overdue, account_age, previous_recovery_rate, contact_attempts]])
            features_scaled = self.scaler.transform(features)
            probability = self.model.predict_proba(features_scaled)[0][1]
            return float(probability)
        else:
            # Use heuristic model
            return self._heuristic_prediction(amount_due, days_overdue, account_age, previous_recovery_rate, contact_attempts)
    
    def _heuristic_prediction(self, amount_due, days_overdue, account_age, previous_recovery_rate, contact_attempts):
        """Heuristic-based prediction"""
        # Amount factor (smaller amounts easier to recover)
        amount_factor = max(0.1, 1 - (amount_due / 50000))
        
        # Days overdue factor (fresher debts easier to recover)
        overdue_factor = max(0.1, 1 - (days_overdue / 365))
        
        # Account age factor (older accounts more reliable)
        age_factor = min(1.0, account_age / 10)
        
        # Previous recovery rate (strong predictor)
        recovery_factor = previous_recovery_rate
        
        # Contact attempts (too many attempts = lower chance)
        contact_factor = max(0.1, 1 - (contact_attempts / 20))
        
        # Weighted probability
        probability = (
            0.2 * amount_factor +
            0.3 * overdue_factor +
            0.1 * age_factor +
            0.3 * recovery_factor +
            0.1 * contact_factor
        )
        
        # Add some randomness and ensure 0-1 range
        probability += random.uniform(-0.05, 0.05)
        return max(0.05, min(0.95, probability))

# Global instance
recovery_predictor = RecoveryPredictor()