from flask import Flask, request, render_template, jsonify
from flask_cors import CORS
from urllib.parse import urlparse
import os
import pickle
import json
import pandas as pd
from datetime import datetime

# Import from our new feature extraction module
from feature_extraction import extract_features, WHITELIST, check_url_existence, analyze_page_content, get_domain_reputation, get_domain_age


app = Flask(__name__)
CORS(app)  # Crucial: Allows Chrome Extension to talk to Python


# Load all 5 trained models
def load_all_models():
    """Load all 5 ML models with proper error handling."""
    models = {}
    model_names = ['random_forest', 'xgboost', 'logistic_regression', 'svm', 'decision_tree']
    
    try:
        for model_name in model_names:
            with open(f'model_{model_name}.pkl', 'rb') as file:
                models[model_name] = pickle.load(file)
        
        # Load model metadata (performance metrics)
        with open('models_metadata.json', 'r') as f:
            metadata = json.load(f)
        
        print("✅ PRO SYSTEM ONLINE: Multi-Model Protection Active (5 Models Loaded)")
        return models, metadata
    except FileNotFoundError as e:
        print(f"❌ Error: Model file not found: {e}")
        print("   Please run 'python train_model.py' to train the models first.")
        return None, None


models, models_metadata = load_all_models()



def get_security_signals(features_df):
    """
    Identify specific security signals from extracted features.
    
    Returns a list of dictionaries: [{"type": "warning|success", "message": "..."}]
    """
    signals = []
    f = features_df.iloc[0]
    
    # Connection Security
    if f['has_https'] == 1:
        signals.append({"type": "success", "icon": "fa-lock", "label": "Connection", "message": "Uses secure HTTPS protocol"})
    else:
        signals.append({"type": "warning", "icon": "fa-unlock", "label": "Connection", "message": "uses unsecured HTTP protocol"})
        
    # Domain Trust
    if f['is_trusted_domain'] == 1:
        signals.append({"type": "success", "icon": "fa-check-double", "label": "Trust", "message": "Known trusted or educational domain"})
    
    # Suspicious Length
    if f['url_length'] > 100:
        signals.append({"type": "warning", "icon": "fa-ruler", "label": "Length", "message": "Extremely long URL (typical of phishing)"})
        
    # Randomness/DGA
    if f['entropy_of_url'] > 4.5:
        signals.append({"type": "warning", "icon": "fa-shuffle", "label": "Randomness", "message": "High URL randomness detected (DGA risk)"})
        
    # Special Characters/Keywords
    if f['number_of_special_characters_in_subdomain'] == 1:
        signals.append({"type": "warning", "icon": "fa-key", "label": "Keywords", "message": "Contains sensitive keywords (login, secure, etc.)"})
        
    # Subdomains
    if f['number_of_subdomains'] > 3:
        signals.append({"type": "warning", "icon": "fa-sitemap", "label": "Structure", "message": "Unusual number of subdomains detected"})

    # Dots in Domain
    if f['number_of_dots_in_domain'] > 2:
        signals.append({"type": "warning", "icon": "fa-ellipsis", "label": "Domain", "message": "Suspicious dot usage in domain name"})

    return signals


def get_content_signals(content_results):
    """Convert content analysis results into security signals."""
    signals = []
    if content_results.get("has_login_form"):
        signals.append({"type": "warning", "icon": "fa-right-to-bracket", "label": "Form", "message": "Login form detected on site"})
    if content_results.get("has_password_input"):
        signals.append({"type": "warning", "icon": "fa-key", "label": "Sensitive", "message": "Password input field detected"})
    if content_results.get("has_external_action"):
        signals.append({"type": "warning", "icon": "fa-share-from-square", "label": "Action", "message": "Form submits data to external domain"})
    if content_results.get("has_iframe"):
        signals.append({"type": "warning", "icon": "fa-clone", "label": "Capture", "message": "Embedded iframe (possible UI redress)"})
    return signals


import threading

# Global lock for file access
log_lock = threading.Lock()

def log_scan(url, result, is_whitelisted):
    """Log a scan result to a local JSON file for the dashboard in a thread-safe manner."""
    history_file = 'scans_history.json'
    
    with log_lock:
        try:
            history = []
            if os.path.exists(history_file) and os.path.getsize(history_file) > 0:
                try:
                    with open(history_file, 'r', encoding='utf-8') as f:
                        history = json.load(f)
                    if not isinstance(history, list):
                        history = []
                except (json.JSONDecodeError, ValueError):
                    print(f"⚠️ Warning: {history_file} was corrupted. Attempting to repair and append.")
                    # If corrupted, we'll just start fresh or try to recover
                    history = []
            
            history.append({
                "url": url,
                "result": result,
                "is_whitelisted": is_whitelisted,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
            
            # Keep only last 1000 scans
            if len(history) > 1000:
                history = history[-1000:]
                
            # Use a temporary file to prevent corruption during write
            temp_file = history_file + '.tmp'
            with open(temp_file, 'w', encoding='utf-8') as f:
                json.dump(history, f, indent=4)
            
            # Replace original with temp
            if os.path.exists(history_file):
                os.replace(temp_file, history_file)
            else:
                os.rename(temp_file, history_file)
                
        except Exception as e:
            print(f"❌ Error logging scan: {e}")



@app.route("/")
def home():
    """Render the main scanner interface."""
    return render_template("index.html")


@app.route("/report", methods=["POST"])
def report_url():
    """Handle user feedback for false positives."""
    data = request.get_json()
    if not data or "url" not in data:
        return jsonify({"error": "No URL provided"}), 400
        
    url = data.get("url")
    report_type = data.get("type", "false_positive")
    
    # Log report to a file
    report_file = 'user_reports.json'
    try:
        if os.path.exists(report_file):
            with open(report_file, 'r') as f:
                reports = json.load(f)
        else:
            reports = []
            
        reports.append({
            "url": url,
            "type": report_type,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        
        with open(report_file, 'w') as f:
            json.dump(reports, f, indent=4)
        return jsonify({"success": True, "message": "Report received. Thank you for helping improve PhishGuard!"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/dashboard")
def dashboard():
    """Render the analytics dashboard with statistics."""
    history_file = 'scans_history.json'
    stats = {
        "total_scans": 0,
        "phishing_detected": 0,
        "safe_sites": 0,
        "whitelisted": 0,
        "recent_scans": []
    }
    
    benchmarks = {}
    if os.path.exists('benchmarks.json'):
        try:
            with open('benchmarks.json', 'r') as f:
                benchmarks = json.load(f)
        except Exception as e:
            print(f"Error loading benchmarks: {e}")

    with log_lock:
        if os.path.exists(history_file):
            try:
                with open(history_file, 'r', encoding='utf-8') as f:
                    history = json.load(f)
                    stats["total_scans"] = len(history)
                    stats["phishing_detected"] = sum(1 for s in history if "Phishing" in s["result"] or "Unsafe" in s["result"])
                    stats["safe_sites"] = stats["total_scans"] - stats["phishing_detected"]
                    stats["whitelisted"] = sum(1 for s in history if s.get("is_whitelisted"))
                    stats["recent_scans"] = history[-10:] # Last 10
                    stats["recent_scans"].reverse()
            except Exception as e:
                print(f"Error reading dashboard stats: {e}")

            
    return render_template("dashboard.html", stats=stats, metadata=models_metadata, benchmarks=benchmarks)


@app.route("/health")
def health():
    """Health check endpoint for system status monitoring."""
    status = {
        "status": "healthy" if models is not None else "error",
        "models_loaded": len(models) if models else 0,
        "model_count": 5,
        "whitelist_count": len(WHITELIST),
        "features_count": 43,
        "models": list(models.keys()) if models else []
    }
    return jsonify(status)



@app.route("/predict", methods=["POST"])
def predict():
    """Handle web form prediction requests with all 5 models."""
    if models is None:
        return render_template('output.html', 
                             predict="Error: Models not loaded", 
                             url_input="System Error")
    
    url = request.form.get("url", "")
    
    if not url:
        return render_template('output.html', 
                             predict="Error: No URL provided", 
                             url_input="Invalid Input")
    
    # Check if URL exists
    exists, error_msg = check_url_existence(url)
    if not exists:
        # Still log the attempt for analytics
        log_scan(url, "Suspect / Unreachable", False)
        return render_template('output.html', 
                             predict="Access Error", 
                             url_input=url,
                             error_message=error_msg,
                             not_exists=True)
    
    # Extract features and check whitelist
    predict_data, whitelisted = extract_features(url)
    
    # Get predictions from all 5 models
    model_results = []
    
    for model_name, model in models.items():
        if whitelisted:
            prediction = 0  # Safe
            result = "Safe"
            confidence = 100.0
        else:
            try:
                prediction = model.predict(predict_data)[0]
                result = "Phishing" if prediction == 1 else "Safe"
                
                # Dynamic Confidence Calculation (Real-time Analysis)
                if hasattr(model, 'predict_proba'):
                    probs = model.predict_proba(predict_data)[0]
                    confidence = probs[prediction] * 100
                elif hasattr(model, 'decision_function'):
                    score = model.decision_function(predict_data)[0]
                    # Map decision function to estimated confidence using sigmoid
                    import math
                    confidence = (1 / (1 + math.exp(-abs(score)))) * 100
                else:
                    confidence = 100.0
            except Exception as e:
                print(f"Error with {model_name}: {e}")
                prediction = -1
                result = "Error"
                confidence = 0.0
        
        model_results.append({
            'name': models_metadata[model_name]['name'],
            'prediction': result,
            'confidence': confidence,
            'accuracy': models_metadata[model_name]['accuracy'],
            'precision': models_metadata[model_name]['precision'],
            'recall': models_metadata[model_name]['recall'],
            'f1_score': models_metadata[model_name]['f1_score']
        })
    
    # Determine consensus (majority vote)
    safe_votes = sum(1 for r in model_results if r['prediction'] == 'Safe')
    phishing_votes = sum(1 for r in model_results if r['prediction'] == 'Phishing')
    consensus = "Safe / Legitimate" if safe_votes > phishing_votes else "Unsafe / Phishing"
    
    # NEW: Aggregate Phishing Probability
    # (The chance this website is actually phishing, based on model agreement and confidence)
    total_prob = 0
    for r in model_results:
        # If model predicts phishing, use its confidence. 
        # If it predicts safe, use (100 - confidence) as phishing probability.
        if r['prediction'] == 'Phishing':
            total_prob += r['confidence']
        else:
            total_prob += (100 - r['confidence'])
    
    phishing_probability = total_prob / len(model_results)
    
    # Get security signals for explainability
    security_signals = get_security_signals(predict_data)
    
    # NEW: Content Analysis (Deep Scan)
    content_results = analyze_page_content(url)
    content_signals = get_content_signals(content_results)
    security_signals.extend(content_signals)
    
    # NEW: External Intelligence Hooks
    reputation = get_domain_reputation(urlparse(url).netloc)
    if reputation['status'] != 'unknown':
        security_signals.append({"type": "warning", "icon": "fa-globe", "label": "Reputation", "message": f"Global blacklist hit: {reputation['source']}"})
        
    domain_age = get_domain_age(urlparse(url).netloc)
    if domain_age['age_days'] != -1 and domain_age['age_days'] < 30:
        security_signals.append({"type": "warning", "icon": "fa-calendar-day", "label": "Age", "message": "Domain is less than 30 days old (High Risk)"})
    
    # Log the scan
    log_scan(url, consensus, whitelisted)
    
    return render_template('output.html', 
                         predict=consensus,
                         url_input=url,
                         whitelisted=whitelisted,
                         model_results=model_results,
                         safe_votes=safe_votes,
                         phishing_votes=phishing_votes,
                         phishing_probability=phishing_probability,
                         security_signals=security_signals)



@app.route("/api/predict", methods=["POST"])
def api_predict():
    """
    JSON API endpoint for browser extension and external integrations.
    
    Request body:
        {
            "url": "https://example.com"
        }
    
    Response:
        {
            "url": "https://example.com",
            "is_phishing": false,
            "result": "Safe",
            "whitelisted": true
        }
    """
    if models is None:
        return jsonify({
            "error": "Model not loaded",
            "message": "The ML model is not available. Please train the model first."
        }), 503
    
    data = request.get_json()
    
    if not data or "url" not in data:
        return jsonify({"error": "No URL provided"}), 400
    
    url = data.get("url")
    
    # Check if URL exists
    exists, error_msg = check_url_existence(url)
    if not exists:
        # Still log the attempt for analytics
        log_scan(url, "Suspect (API)", False)
        return jsonify({
            "url": url,
            "is_phishing": True,  # Treat unreachable as suspicious in API
            "result": "Unreachable",
            "error_message": error_msg,
            "exists": False
        }), 404
    
    try:
        predict_data, whitelisted = extract_features(url)
        
        # Get consensus from all 5 models
        safe_votes = 0
        phishing_votes = 0
        
        model_confidences = {}
        
        for model_name, model in models.items():
            if whitelisted:
                safe_votes += 1
                model_confidences[model_name] = 100.0
            else:
                prediction = model.predict(predict_data)[0]
                if prediction == 0:
                    safe_votes += 1
                else:
                    phishing_votes += 1
                
                # Calculate confidence for API
                if hasattr(model, 'predict_proba'):
                    probs = model.predict_proba(predict_data)[0]
                    model_confidences[model_name] = float(probs[prediction] * 100)
                elif hasattr(model, 'decision_function'):
                    score = model.decision_function(predict_data)[0]
                    import math
                    model_confidences[model_name] = float((1 / (1 + math.exp(-abs(score)))) * 100)
                else:
                    model_confidences[model_name] = 100.0
        
        is_phish = phishing_votes > safe_votes
        
        # Calculate aggregate phishing probability for API
        total_api_prob = 0
        for m_name, conf in model_confidences.items():
            # In API loop we need to check the actual prediction for that specific model
            # but model_results isn't available here, so we re-predict or use the same logic
            # For brevity and consistency:
            m_pred = models[m_name].predict(predict_data)[0] if not whitelisted else 0
            if m_pred == 1:
                total_api_prob += conf
            else:
                total_api_prob += (100 - conf)
        
        phishing_probability = total_api_prob / len(models)

        # Get security signals
        security_signals = get_security_signals(predict_data)
        
        # NEW: Content Analysis (Deep Scan)
        content_results = analyze_page_content(url)
        content_signals = get_content_signals(content_results)
        security_signals.extend(content_signals)
        
        # NEW: External Intelligence Hooks
        reputation = get_domain_reputation(urlparse(url).netloc)
        if reputation['status'] != 'unknown':
            security_signals.append({"type": "warning", "icon": "fa-globe", "label": "Reputation", "message": f"Global blacklist hit: {reputation['source']}"})
            
        domain_age = get_domain_age(urlparse(url).netloc)
        if domain_age['age_days'] != -1 and domain_age['age_days'] < 30:
            security_signals.append({"type": "warning", "icon": "fa-calendar-day", "label": "Age", "message": "Domain is less than 30 days old (High Risk)"})
        
        # Log the scan
        log_scan(url, "Phishing" if is_phish else "Safe", whitelisted)
        
        return jsonify({
            "url": url,
            "is_phishing": is_phish,
            "result": "Phishing" if is_phish else "Safe",
            "whitelisted": whitelisted,
            "phishing_probability": phishing_probability,
            "consensus": {
                "safe_votes": safe_votes,
                "phishing_votes": phishing_votes,
                "total_models": len(models)
            },
            "model_confidences": model_confidences,
            "security_signals": security_signals
        })
    
    except Exception as e:
        return jsonify({
            "error": "Processing failed",
            "message": str(e)
        }), 500



if __name__ == "__main__":

    app.run(debug=True, port=5000)