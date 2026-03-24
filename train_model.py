import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC  # Changed from SVC - much faster for large datasets
from sklearn.metrics import classification_report, accuracy_score, precision_score, recall_score, f1_score
from imblearn.over_sampling import SMOTE
import xgboost as xgb
import pickle
import time
import json
from datetime import datetime

print("="*80)
print("PhishGuard AI - MULTI-MODEL TRAINING (5 ML Algorithms)")
print("="*80)

# 1. Load the dataset
try:
    df = pd.read_csv('Dataset.csv')
    print(f"\n[1/9] Dataset loaded! Total rows: {len(df):,}")
except FileNotFoundError:
    print("Error: 'Dataset.csv' not found.")
    exit()

# 2. Set the Correct Target
target_col = 'Type'

# 3. Pre-processing
X = df.drop(target_col, axis=1) 
y = df[target_col].astype(int) 

print(f"[2/9] Features extracted: {len(X.columns)} features")

# Split the data first
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 4. Apply SMOTE to Balance the Training Data
print(f"\n[3/9] Balancing dataset with SMOTE...")
print(f"  Original class distribution: {dict(y_train.value_counts())}")

smote = SMOTE(random_state=42)
X_train_balanced, y_train_balanced = smote.fit_resample(X_train, y_train)

print(f"  Balanced class distribution: {dict(pd.Series(y_train_balanced).value_counts())}")

# Dictionary to store all models and their metrics
models = {}
model_metrics = {}

# 5. Train Model 1: Random Forest
print(f"\n[4/9] Training Model 1: Random Forest...")
start_time = time.time()

rf_model = RandomForestClassifier(
    n_estimators=100, 
    random_state=42, 
    class_weight={0: 1, 1: 10}
)
rf_model.fit(X_train_balanced, y_train_balanced)
rf_train_time = time.time() - start_time

rf_pred = rf_model.predict(X_test)
rf_accuracy = accuracy_score(y_test, rf_pred)
rf_precision = precision_score(y_test, rf_pred, average='macro')
rf_recall = recall_score(y_test, rf_pred, average='macro')
rf_f1 = f1_score(y_test, rf_pred, average='macro')

# Per-class metrics
rf_rep = classification_report(y_test, rf_pred, output_dict=True)

models['random_forest'] = rf_model
model_metrics['random_forest'] = {
    'name': 'Random Forest',
    'accuracy': rf_accuracy * 100,
    'precision': rf_precision * 100,
    'recall': rf_recall * 100,
    'f1_score': rf_f1 * 100,
    'training_time': rf_train_time,
    'class_metrics': {
        'legitimate': rf_rep['0'],
        'phishing': rf_rep['1']
    }
}

print(f"  ✓ Random Forest trained in {rf_train_time:.2f}s")
print(f"    Accuracy: {rf_accuracy * 100:.2f}%")

# 6. Train Model 2: XGBoost
print(f"\n[5/9] Training Model 2: XGBoost...")
start_time = time.time()

scale_pos_weight = (y_train_balanced == 0).sum() / (y_train_balanced == 1).sum()

xgb_model = xgb.XGBClassifier(
    n_estimators=100,
    max_depth=6,
    learning_rate=0.1,
    scale_pos_weight=scale_pos_weight,
    random_state=42,
    eval_metric='logloss',
    use_label_encoder=False
)
xgb_model.fit(X_train_balanced, y_train_balanced)
xgb_train_time = time.time() - start_time

xgb_pred = xgb_model.predict(X_test)
xgb_accuracy = accuracy_score(y_test, xgb_pred)
xgb_precision = precision_score(y_test, xgb_pred, average='macro')
xgb_recall = recall_score(y_test, xgb_pred, average='macro')
xgb_f1 = f1_score(y_test, xgb_pred, average='macro')

xgb_rep = classification_report(y_test, xgb_pred, output_dict=True)

models['xgboost'] = xgb_model
model_metrics['xgboost'] = {
    'name': 'XGBoost',
    'accuracy': xgb_accuracy * 100,
    'precision': xgb_precision * 100,
    'recall': xgb_recall * 100,
    'f1_score': xgb_f1 * 100,
    'training_time': xgb_train_time,
    'class_metrics': {
        'legitimate': xgb_rep['0'],
        'phishing': xgb_rep['1']
    }
}

print(f"  ✓ XGBoost trained in {xgb_train_time:.2f}s")
print(f"    Accuracy: {xgb_accuracy * 100:.2f}%")

# 7. Train Model 3: Logistic Regression
print(f"\n[6/9] Training Model 3: Logistic Regression...")
start_time = time.time()

lr_model = LogisticRegression(
    max_iter=1000,
    random_state=42,
    class_weight={0: 1, 1: 10}
)
lr_model.fit(X_train_balanced, y_train_balanced)
lr_train_time = time.time() - start_time

lr_pred = lr_model.predict(X_test)
lr_accuracy = accuracy_score(y_test, lr_pred)
lr_precision = precision_score(y_test, lr_pred, average='macro')
lr_recall = recall_score(y_test, lr_pred, average='macro')
lr_f1 = f1_score(y_test, lr_pred, average='macro')

lr_rep = classification_report(y_test, lr_pred, output_dict=True)

models['logistic_regression'] = lr_model
model_metrics['logistic_regression'] = {
    'name': 'Logistic Regression',
    'accuracy': lr_accuracy * 100,
    'precision': lr_precision * 100,
    'recall': lr_recall * 100,
    'f1_score': lr_f1 * 100,
    'training_time': lr_train_time,
    'class_metrics': {
        'legitimate': lr_rep['0'],
        'phishing': lr_rep['1']
    }
}

print(f"  ✓ Logistic Regression trained in {lr_train_time:.2f}s")
print(f"    Accuracy: {lr_accuracy * 100:.2f}%")

# 8. Train Model 4: Support Vector Machine
print(f"\n[7/9] Training Model 4: Support Vector Machine (Linear)...")
start_time = time.time()

svm_model = LinearSVC(
    random_state=42,
    class_weight={0: 1, 1: 10},
    max_iter=2000,
    dual=False  # Recommended when n_samples > n_features
)
svm_model.fit(X_train_balanced, y_train_balanced)
svm_train_time = time.time() - start_time

svm_pred = svm_model.predict(X_test)
svm_accuracy = accuracy_score(y_test, svm_pred)
svm_precision = precision_score(y_test, svm_pred, average='macro')
svm_recall = recall_score(y_test, svm_pred, average='macro')
svm_f1 = f1_score(y_test, svm_pred, average='macro')

svm_rep = classification_report(y_test, svm_pred, output_dict=True)

models['svm'] = svm_model
model_metrics['svm'] = {
    'name': 'Support Vector Machine',
    'accuracy': svm_accuracy * 100,
    'precision': svm_precision * 100,
    'recall': svm_recall * 100,
    'f1_score': svm_f1 * 100,
    'training_time': svm_train_time,
    'class_metrics': {
        'legitimate': svm_rep['0'],
        'phishing': svm_rep['1']
    }
}

print(f"  ✓ SVM trained in {svm_train_time:.2f}s")
print(f"    Accuracy: {svm_accuracy * 100:.2f}%")

# 9. Train Model 5: Decision Tree
print(f"\n[8/9] Training Model 5: Decision Tree...")
start_time = time.time()

dt_model = DecisionTreeClassifier(
    random_state=42,
    class_weight={0: 1, 1: 10}
)
dt_model.fit(X_train_balanced, y_train_balanced)
dt_train_time = time.time() - start_time

dt_pred = dt_model.predict(X_test)
dt_accuracy = accuracy_score(y_test, dt_pred)
dt_precision = precision_score(y_test, dt_pred, average='macro')
dt_recall = recall_score(y_test, dt_pred, average='macro')
dt_f1 = f1_score(y_test, dt_pred, average='macro')

dt_rep = classification_report(y_test, dt_pred, output_dict=True)

models['decision_tree'] = dt_model
model_metrics['decision_tree'] = {
    'name': 'Decision Tree',
    'accuracy': dt_accuracy * 100,
    'precision': dt_precision * 100,
    'recall': dt_recall * 100,
    'f1_score': dt_f1 * 100,
    'training_time': dt_train_time,
    'class_metrics': {
        'legitimate': dt_rep['0'],
        'phishing': dt_rep['1']
    }
}

print(f"  ✓ Decision Tree trained in {dt_train_time:.2f}s")
print(f"    Accuracy: {dt_accuracy * 100:.2f}%")

# 10. Save all models and metrics
print(f"\n[9/9] Saving all 5 models...")

for model_name, model in models.items():
    filename = f'model_{model_name}.pkl'
    with open(filename, 'wb') as f:
        pickle.dump(model, f)
    print(f"  ✓ Saved {filename}")

# Save metrics to JSON
with open('models_metadata.json', 'w') as f:
    json.dump(model_metrics, f, indent=2)
print(f"  ✓ Saved models_metadata.json")

# Also save the best model as before for backward compatibility
best_model_name = max(model_metrics.items(), key=lambda x: x[1]['f1_score'])
with open('Phishing_model.pki', 'wb') as f:
    pickle.dump(models[best_model_name[0]], f)
print(f"  ✓ Saved best model ({best_model_name[1]['name']}) to Phishing_model.pki")

# Display comparison table
print("\n" + "="*100)
print("MODEL COMPARISON - ALL 5 ALGORITHMS")
print("="*100)
print(f"{'Model':<25} {'Accuracy':<12} {'Precision':<12} {'Recall':<12} {'F1-Score':<12} {'Time (s)':<10}")
print("-"*100)

for model_id, metrics in model_metrics.items():
    print(f"{metrics['name']:<25} {metrics['accuracy']:>10.2f}% {metrics['precision']:>10.2f}% "
          f"{metrics['recall']:>10.2f}% {metrics['f1_score']:>10.2f}% {metrics['training_time']:>9.2f}s")

print("="*100)

# Find and display best model
best_f1 = max(model_metrics.items(), key=lambda x: x[1]['f1_score'])
print(f"\n🏆 BEST MODEL: {best_f1[1]['name']}")
print(f"   Accuracy: {best_f1[1]['accuracy']:.2f}%")
print(f"   F1-Score: {best_f1[1]['f1_score']:.2f}%")

print("\n" + "="*100)
print("Training Complete! All 5 models saved and ready for use.")
print("="*100)