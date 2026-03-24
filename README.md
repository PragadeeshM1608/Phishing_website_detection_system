# PhishGuard AI - Complete Project Guide

## 🎓 Project Overview

**PhishGuard AI** is an advanced phishing URL detection system powered by **5 Machine Learning algorithms** that analyzes URLs in real-time to identify potential phishing threats. Perfect for college presentations and demonstrations.

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Installation

1. **Install Dependencies**
```bash
pip install -r requirements.txt
```

2. **Train Models** (Required - First Time Only)
```bash
python train_model.py
```
*Takes 2-3 minutes. Trains all 5 ML models on 247K URLs*

3. **Run Application**
```bash
python app.py
```
*Open browser: http://localhost:5000*

---

## 🧠 Multi-Model System

### 5 ML Algorithms Used

| Algorithm | Accuracy | Best For |
|-----------|----------|----------|
| **Random Forest** | 96.6% | Overall best performance |
| **Decision Tree** | 95.2% | Fast predictions |
| **XGBoost** | 88.9% | Gradient boosting |
| **Logistic Regression** | 52.5% | Baseline comparison |
| **Linear SVM** | 48.7% | Pattern recognition |

### How It Works

1. **User enters URL** → System extracts 41 features
2. **Whitelist check** → Educational domains (.edu, .ac.in) bypass ML
3. **All 5 models analyze** → Each model makes prediction
4. **Consensus voting** → Majority decision (e.g., 4 Safe, 1 Phishing = SAFE)
5. **Display results** → Shows all model predictions + metrics

---

## 📋 Features

✅ **Multi-Model Analysis** - 5 different ML algorithms  
✅ **Real-Time Scanning** - Instant URL analysis  
✅ **Educational Domain Whitelist** - Auto-trust .edu domains  
✅ **Detailed Metrics** - Accuracy, Precision, Recall, F1-Score for each model  
✅ **Professional UI** - Eye-friendly colors, smooth animations  
✅ **Browser Extension** - Chrome extension for real-time protection  
✅ **41 URL Features** - Comprehensive feature extraction  

---

## 📁 Project Structure

```
Phishing_Detection_Project/
├── app.py                    # Flask web application
├── train_model.py            # Train all 5 ML models
├── feature_extraction.py     # Extract 41 features from URLs
├── Dataset.csv               # 247K phishing + legitimate URLs
├── requirements.txt          # Python dependencies
│
├── templates/
│   ├── index.html           # Home page (URL scanner)
│   └── output.html          # Results page (multi-model analysis)
│
├── model_*.pkl              # 5 trained ML models
├── models_metadata.json     # Model performance metrics
│
└── phishguard_extension/    # Chrome browser extension
    ├── manifest.json
    ├── background.js
    └── popup.html
```

---

## 🎯 Key Files Explained

### `app.py` - Flask Application
- Loads all 5 ML models
- Handles `/predict` endpoint
- Returns predictions from all models
- Implements consensus voting

### `train_model.py` - Model Training
- Trains 5 ML algorithms
- Uses SMOTE for class balancing
- Saves models separately
- Generates comparison report

### `feature_extraction.py` - Feature Engineering
- Extracts 41 URL features
- Whitelist for educational domains
- URL parsing and analysis
- Domain age, SSL checks

### `templates/` - Web Interface
- Modern, eye-friendly design
- Font Awesome icons
- Smooth animations
- Responsive layout

---

## 🧪 Testing the System

### Test with Safe URLs
```
https://www.google.com
https://github.com
https://gcedpi.edu.in (Your college)
```
**Expected:** All 5 models vote SAFE

### Test with Phishing Patterns
```
http://192.168.1.1/login.php
http://paypal-secure-login.tk
```
**Expected:** Most models vote PHISHING

---

## 📊 Model Performance

### Training Results
- **Dataset:** 247,950 URLs (50/50 phishing/legitimate)
- **Features:** 41 extracted features per URL
- **Training Time:** ~2-3 minutes total
- **Best Model:** Random Forest (96.6% accuracy)

### Metrics Displayed
Each model shows:
- ✅ **Accuracy**: Overall correctness
- 🎯 **Precision**: Phishing detection accuracy
- 📊 **Recall**: Phishing catch rate
- 📈 **F1-Score**: Balanced measure

---

## 🎨 UI Design

### Color Palette (Eye-Friendly)
- **Background:** Deep slate gradients (#0f172a → #1e293b)
- **Text:** Soft slate-200 (not harsh white)
- **Accents:** Gentle sky-400 (comfortable blue)
- **Safe:** Soft green-400 (not bright)
- **Danger:** Soft red-400 (not harsh)

### Features
- Professional Inter font
- Font Awesome icons
- Smooth animations (slide-up, hover, pulse)
- Gradient buttons
- Responsive design

---

## 🌐 Browser Extension

Located in `phishguard_extension/`

### Installation
1. Open Chrome → Extensions → Developer Mode ON
2. Click "Load unpacked"
3. Select `phishguard_extension` folder
4. Extension active!

### Usage
- Automatically scans visited URLs
- Shows popup warning for phishing sites
- Connects to Flask API for analysis

---

## 🎓 For Presentation

### Demo Script

1. **Start App**
   ```bash
   python app.py
   ```

2. **Show Home Page**
   - Professional UI
   - Explain 5 ML models
   - Show statistics (247K samples, 96.6% accuracy)

3. **Test College Website**
   - Enter: `https://gcedpi.edu.in/`
   - Show whitelisted (all models = SAFE)
   - Highlight educational domain protection

4. **Test Phishing URL**
   - Enter suspicious URL
   - Show model predictions
   - Point out metrics table

5. **Explain Features**
   - 41 URL features analyzed
   - Multi-model consensus
   - Real-time analysis

---

## 🔧 Troubleshooting

### Models not found?
```bash
python train_model.py
```

### Port 5000 already in use?
Edit `app.py`:
```python
app.run(debug=True, port=5001)
```

### Import errors?
```bash
pip install -r requirements.txt
```

---

## 📱 API Endpoints

### Health Check
```
GET /health
```
Returns: Model status, count, features

### Predict (Web Form)
```
POST /predict
Form data: url=<URL>
```
Returns: HTML results page

### Predict (API)
```
POST /api/predict
JSON: {"url": "<URL>"}
```
Returns: JSON with all model predictions

---

## 🎉 Project Highlights

### What Makes This Project Special

1. **Multi-Model Approach** - Not just one model, but 5 working together
2. **Educational Focus** - Whitelists college/university domains
3. **Production-Ready** - Professional UI, error handling, logging
4. **Comprehensive** - Web app + browser extension + API
5. **Well-Documented** - Clear code, comments, documentation
6. **Modern Tech** - Flask, ML, TailwindCSS, Font Awesome

### Technologies Used
- **Backend:** Python, Flask, Scikit-learn, XGBoost
- **Frontend:** HTML, TailwindCSS, JavaScript, Font Awesome
- **ML:** Random Forest, XGBoost, Logistic Regression, SVM, Decision Tree
- **Data:** 247K URLs, SMOTE balancing, 41 features

---

## 📝 Requirements.txt Included

All dependencies are in `requirements.txt`:
- Flask
- Flask-CORS
- scikit-learn
- pandas
- numpy
- xgboost
- imbalanced-learn

---

## 🏆 Project Completion Status

✅ 5 ML Models Trained & Tested  
✅ Web Application (Flask)  
✅ Professional UI (Eye-Friendly)  
✅ Multi-Model Results Display  
✅ Browser Extension  
✅ Comprehensive Documentation  
✅ Whitelist Protection  
✅ Real-Time Analysis  

**Status: READY FOR PRESENTATION** 🎓

---

## 📧 Support

For questions or issues:
1. Check this README
2. Review code comments
3. Check `walkthrough.md` for implementation details

---

**Built with ❤️ for CSE Project 2026**
