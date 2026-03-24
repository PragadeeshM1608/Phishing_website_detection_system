import pandas as pd
import pickle
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
import numpy as np
import sys

# Redirect output to file
output_file = open('VALIDATION_REPORT.txt', 'w', encoding='utf-8')

def print_both(text):
    """Print to both console and file"""
    print(text)
    output_file.write(text + '\n')

print_both("="*80)
print_both("PhishGuard AI - MODEL VALIDATION TEST")
print_both("="*80)

# 1. Load the dataset
print_both("\n[1/5] Loading Dataset...")
df = pd.read_csv('Dataset.csv')
print_both(f"[OK] Dataset loaded: {len(df):,} URLs")

# 2. Prepare data (same as training)
target_col = 'Type'
X = df.drop(target_col, axis=1)
y = df[target_col].astype(int)

# Use same random_state as training to get same test set
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print_both(f"[OK] Test set prepared: {len(X_test):,} URLs")
print_both(f"  - Legitimate: {(y_test == 0).sum():,}")
print_both(f"  - Phishing: {(y_test == 1).sum():,}")

# 3. Load the trained model
print_both("\n[2/5] Loading Trained Model...")
with open('Phishing_model.pki', 'rb') as f:
    model = pickle.load(f)
print_both("[OK] Model loaded successfully")

# 4. Make predictions on test set
print_both("\n[3/5] Making Predictions on Test Set...")
y_pred = model.predict(X_test)
print_both(f"[OK] Predictions completed for {len(y_pred):,} URLs")

# 5. Calculate metrics
print_both("\n[4/5] Calculating Performance Metrics...")
accuracy = accuracy_score(y_test, y_pred)
cm = confusion_matrix(y_test, y_pred)
tn, fp, fn, tp = cm.ravel()

print_both(f"[OK] Metrics calculated")

# 6. Display detailed results
print_both("\n" + "="*80)
print_both("VALIDATION RESULTS")
print_both("="*80)

print_both(f"\n>>> OVERALL ACCURACY: {accuracy * 100:.2f}%")

print_both("\n>>> CONFUSION MATRIX:")
print_both(f"                    Predicted")
print_both(f"                    Legitimate    Phishing")
print_both(f"Actual  Legitimate     {tn:6,}      {fp:6,}")
print_both(f"        Phishing       {fn:6,}      {tp:6,}")

print_both("\n>>> DETAILED METRICS:")
print_both(f"  True Positives (Phishing caught):        {tp:6,}  ({tp/(tp+fn)*100:.2f}%)")
print_both(f"  True Negatives (Legitimate identified):  {tn:6,}  ({tn/(tn+fp)*100:.2f}%)")
print_both(f"  False Positives (Wrong phishing alerts): {fp:6,}  ({fp/(fp+tn)*100:.2f}%)")
print_both(f"  False Negatives (Missed phishing):       {fn:6,}  ({fn/(fn+tp)*100:.2f}%)")

print_both("\n>>> CLASSIFICATION REPORT:")
report = classification_report(y_test, y_pred, 
                          target_names=['Legitimate', 'Phishing'],
                          digits=4)
print_both(report)

# 7. Test random samples
print_both("\n[5/5] Testing Random Sample Predictions...")
print_both("="*80)

# Select random samples from test set
np.random.seed(42)
sample_indices = np.random.choice(len(X_test), 10, replace=False)

correct_predictions = 0
for i, idx in enumerate(sample_indices, 1):
    actual = y_test.iloc[idx]
    predicted = y_pred[idx]
    probability = model.predict_proba(X_test.iloc[[idx]])[0]
    
    status = "[OK] CORRECT" if actual == predicted else "[X] WRONG"
    correct_predictions += (actual == predicted)
    
    print_both(f"\nSample {i}:")
    print_both(f"  Actual: {'Phishing' if actual == 1 else 'Legitimate'}")
    print_both(f"  Predicted: {'Phishing' if predicted == 1 else 'Legitimate'}")
    print_both(f"  Confidence: {probability[predicted]*100:.1f}%")
    print_both(f"  Status: {status}")

print_both(f"\n>>> Sample Accuracy: {correct_predictions}/10 correct ({correct_predictions*10}%)")

# Final verdict
print_both("\n" + "="*80)
print_both("VALIDATION VERDICT")
print_both("="*80)

if accuracy >= 0.95:
    verdict = "EXCELLENT - Model is predicting correctly!"
    status = "[PASS]"
elif accuracy >= 0.90:
    verdict = "GOOD - Model is performing well"
    status = "[PASS]"
elif accuracy >= 0.85:
    verdict = "ACCEPTABLE - Model needs improvement"
    status = "[WARN]"
else:
    verdict = "POOR - Model needs retraining"
    status = "[FAIL]"

print_both(f"\n{status} {verdict}")
print_both(f"   Accuracy: {accuracy*100:.2f}%")
print_both(f"   Correctly Predicted: {tn + tp:,} out of {len(y_test):,}")
print_both(f"   Incorrectly Predicted: {fp + fn:,} out of {len(y_test):,}")

print_both("\n" + "="*80)
print_both("Model validation complete!")
print_both("="*80 + "\n")

output_file.close()
print("\n>>> Full report saved to: VALIDATION_REPORT.txt")
