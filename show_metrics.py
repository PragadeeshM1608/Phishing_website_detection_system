import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
from imblearn.over_sampling import SMOTE
import pickle
import sys

# 1. Load the dataset
try:
    df = pd.read_csv('Dataset.csv')
    print(f"Dataset loaded! Total rows: {len(df)}")
except FileNotFoundError:
    print("Error: 'Dataset.csv' not found.")
    sys.exit()

# 2. Set the Correct Target
target_col = 'Type'

# 3. Pre-processing
X = df.drop(target_col, axis=1) 
y = df[target_col].astype(int) 

# Split the data first
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 4. Apply SMOTE to Balance the Training Data
print(f"\n{'='*70}")
print("DATASET DISTRIBUTION")
print(f"{'='*70}")
print(f"Original class distribution: {y_train.value_counts().to_dict()}")
print("Balancing dataset with SMOTE... please wait")

smote = SMOTE(random_state=42)
X_train_balanced, y_train_balanced = smote.fit_resample(X_train, y_train)

print(f"Balanced class distribution: {y_train_balanced.value_counts().to_dict()}")

# 5. Train the Model with Balanced Data
print(f"\n{'='*70}")
print("MODEL TRAINING")
print(f"{'='*70}")
print(f"Training on {len(X.columns)} features using Random Forest...")
model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight={0: 1, 1: 10})
model.fit(X_train_balanced, y_train_balanced)

# 6. Evaluate and Save
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

print(f"\n{'='*70}")
print("MODEL PERFORMANCE METRICS")
print(f"{'='*70}")
print(f"\n[SUCCESS] Overall Accuracy: {accuracy * 100:.2f}%\n")

print("Confusion Matrix:")
cm = confusion_matrix(y_test, y_pred)
print(f"                  Predicted")
print(f"                  Legit  Phish")
print(f"Actual  Legit     {cm[0][0]:5d}  {cm[0][1]:5d}")
print(f"        Phish     {cm[1][0]:5d}  {cm[1][1]:5d}")

print(f"\n{'='*70}")
print("DETAILED CLASSIFICATION REPORT")
print(f"{'='*70}")
print("\nClass Labels:")
print("  0 = Legitimate (Safe URLs)")
print("  1 = Phishing (Dangerous URLs)")
print()
print(classification_report(y_test, y_pred, target_names=['Legitimate', 'Phishing']))

# Calculate additional metrics
tn, fp, fn, tp = cm.ravel()
false_positive_rate = fp / (fp + tn) * 100
false_negative_rate = fn / (fn + tp) * 100

print(f"\n{'='*70}")
print("KEY METRICS SUMMARY")
print(f"{'='*70}")
print(f"True Positives (Phishing correctly detected):  {tp:5d}")
print(f"True Negatives (Legitimate correctly detected): {tn:5d}")
print(f"False Positives (Safe marked as phishing):     {fp:5d} ({false_positive_rate:.2f}%)")
print(f"False Negatives (Phishing missed):             {fn:5d} ({false_negative_rate:.2f}%)")

print(f"\n{'='*70}")
print("MODEL SAVED")
print(f"{'='*70}")
with open('Phishing_model.pki', 'wb') as f:
    pickle.dump(model, f)
print("[SUCCESS] Phishing_model.pki has been updated successfully!")
print(f"{'='*70}\n")
