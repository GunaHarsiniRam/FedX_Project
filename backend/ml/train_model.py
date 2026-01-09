import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os

def generate_training_data():
    """Generate realistic training data for recovery prediction"""
    np.random.seed(42)
    n_samples = 2000
    
    # Generate features
    amount_due = np.random.lognormal(8, 1, n_samples)  # Log-normal distribution for amounts
    days_overdue = np.random.exponential(60, n_samples)  # Exponential for overdue days
    account_age = np.random.gamma(2, 3, n_samples)  # Gamma for account age
    previous_recovery_rate = np.random.beta(2, 2, n_samples)  # Beta for recovery rates
    contact_attempts = np.random.poisson(3, n_samples)  # Poisson for contact attempts
    
    # Create realistic recovery probability based on business logic
    recovery_prob = (
        0.3 * (1 / (1 + days_overdue / 100)) +  # Fresher debts more recoverable
        0.25 * (1 / (1 + amount_due / 10000)) +  # Smaller amounts easier
        0.2 * previous_recovery_rate +  # Historical performance matters
        0.15 * (account_age / 20) +  # Older accounts more stable
        0.1 * (1 / (1 + contact_attempts / 5))  # Too many attempts = fatigue
    )
    
    # Add noise and create binary outcome
    recovery_prob += np.random.normal(0, 0.1, n_samples)
    recovery_prob = np.clip(recovery_prob, 0, 1)
    recovered = (recovery_prob > 0.5).astype(int)
    
    # Create DataFrame
    df = pd.DataFrame({
        'amount_due': amount_due,
        'days_overdue': days_overdue,
        'account_age': account_age,
        'previous_recovery_rate': previous_recovery_rate,
        'contact_attempts': contact_attempts,
        'recovered': recovered
    })
    
    return df

def train_recovery_model():
    """Train Random Forest model for recovery prediction"""
    print("Generating training data...")
    df = generate_training_data()
    
    # Prepare features and target
    features = ['amount_due', 'days_overdue', 'account_age', 'previous_recovery_rate', 'contact_attempts']
    X = df[features]
    y = df['recovered']
    
    print(f"Training on {len(df)} samples...")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train Random Forest model
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42
    )
    
    model.fit(X_train_scaled, y_train)
    
    # Evaluate model
    y_pred = model.predict(X_test_scaled)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"Model Accuracy: {accuracy:.3f}")
    print("\\nClassification Report:")
    print(classification_report(y_test, y_pred))
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': features,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print("\\nFeature Importance:")
    print(feature_importance)
    
    # Save model and scaler
    os.makedirs('ml', exist_ok=True)
    joblib.dump(model, 'ml/recovery_model.pkl')
    joblib.dump(scaler, 'ml/scaler.pkl')
    
    print("\\nModel and scaler saved successfully!")
    return model, scaler

if __name__ == "__main__":
    train_recovery_model()