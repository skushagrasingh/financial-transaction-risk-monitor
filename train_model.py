"""Train a demonstration classifier on SYNTHETIC, rule-labelled data."""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import joblib

rng = np.random.default_rng(42)
n = 2500
df = pd.DataFrame({
    'amount': np.round(rng.lognormal(8.4, 1.1, n), 2),
    'hour_of_day': rng.integers(0, 24, n),
    'location_changed': rng.integers(0, 2, n),
    'transactions_last_24h': rng.poisson(4, n),
})
# Labels simulate a review policy, NOT verified fraud outcomes.
policy_score = ((df.amount > 25000).astype(int) +
                (df.hour_of_day < 5).astype(int) +
                df.location_changed +
                (df.transactions_last_24h > 8).astype(int))
y = (policy_score >= 2).astype(int)
X_train, X_test, y_train, y_test = train_test_split(
    df, y, test_size=0.2, random_state=42, stratify=y)
model = RandomForestClassifier(n_estimators=100, random_state=42,
                               class_weight='balanced', min_samples_leaf=3)
model.fit(X_train, y_train)
pred = model.predict(X_test)
print('Synthetic holdout results (NOT real-world fraud performance):')
print(classification_report(y_test, pred, zero_division=0))
print('Confusion matrix:\n', confusion_matrix(y_test, pred))
joblib.dump({'model': model, 'features': list(df.columns),
             'version': 'demo-v1'}, 'risk_model.joblib')
print('Saved risk_model.joblib')
