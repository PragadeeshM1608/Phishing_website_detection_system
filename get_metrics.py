import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
from imblearn.over_sampling import SMOTE
import pickle

# 1. Load the dataset
df = pd.read_csv('Dataset.csv')

# 2. Set the Correct Target
target_col = 'Type'

# 3. Pre-processing
X = df.drop(target_col, axis=1) 
y = df[target_col].astype(int) 

# Split the data first
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 4. Apply SMOTE to Balance the Training Data
smote = SMOTE(random_state=42)
X_train_balanced, y_train_balanced = smote.fit_resample(X_train, y_train)

# 5. Train the Model with Balanced Data
model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight={0: 1, 1: 10})
model.fit(X_train_balanced, y_train_balanced)

# 6. Evaluate
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
cm = confusion_matrix(y_test, y_pred)
tn, fp, fn, tp = cm.ravel()

# Write results to file
with open('TRAINING_METRICS.txt', 'w') as f:
    f.write("="*70 + "\n")
    f.write("PhishGuard AI - DETAILED TRAINING METRICS\n")
    f.write("="*70 + "\n\n")
    
    f.write("DATASET INFORMATION\n")
    f.write("-"*70 + "\n")
    f.write(f"Total URLs: {len(df)}\n")
    f.write(f"Training set: {len(X_train_balanced):,} samples (after SMOTE balancing)\n")
    f.write(f"Test set: {len(X_test):,} samples\n")
    f.write(f"Features analyzed: {len(X.columns)}\n\n")
    
    f.write("CLASS DISTRIBUTION\n")
    f.write("-"*70 + "\n")
    f.write(f"Original Training - Legitimate: {y_train.value_counts()[0]:,}\n")
    f.write(f"Original Training - Phishing: {y_train.value_counts()[1]:,}\n")
    f.write(f"After SMOTE Balance - Both classes: {len(X_train_balanced)//2:,} each\n\n")
    
    f.write("="*70 + "\n")
    f.write("MODEL PERFORMANCE\n")
    f.write("="*70 + "\n\n")
    
    f.write(f"OVERALL ACCURACY: {accuracy * 100:.2f}%\n\n")
    
    f.write("CONFUSION MATRIX:\n")
    f.write("-"*70 + "\n")
    f.write(f"                    Predicted\n")
    f.write(f"                    Legitimate    Phishing\n")
    f.write(f"Actual  Legitimate     {tn:6,}      {fp:6,}\n")
    f.write(f"        Phishing       {fn:6,}      {tp:6,}\n\n")
    
    f.write("KEY METRICS:\n")
    f.write("-"*70 + "\n")
    f.write(f"True Positives (Phishing correctly detected):    {tp:6,}\n")
    f.write(f"True Negatives (Legitimate correctly detected):  {tn:6,}\n")
    f.write(f"False Positives (Safe marked as phishing):       {fp:6,}  ({fp/(fp+tn)*100:.2f}%)\n")
    f.write(f"False Negatives (Phishing missed):               {fn:6,}  ({fn/(fn+tp)*100:.2f}%)\n\n")
    
    f.write("="*70 + "\n")
    f.write("DETAILED CLASSIFICATION REPORT\n")
    f.write("="*70 + "\n")
    f.write("Class Labels: 0 = Legitimate, 1 = Phishing\n\n")
    f.write(classification_report(y_test, y_pred, target_names=['Legitimate', 'Phishing']))
    f.write("\n" + "="*70 + "\n")
    f.write("Model saved as: Phishing_model.pki\n")
    f.write("="*70 + "\n")

# Save model
with open('Phishing_model.pki', 'wb') as f:
    pickle.dump(model, f)

print("Metrics saved to TRAINING_METRICS.txt")
print(f"Overall Accuracy: {accuracy * 100:.2f}%")
