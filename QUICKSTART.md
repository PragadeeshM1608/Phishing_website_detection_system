# 🚀 Quick Start Guide

## Step 1: Install Dependencies

**Option A - Using setup script (Recommended):**
```powershell
./setup.bat
```

**Option B - Manual installation:**
```powershell
pip install Flask flask-cors scikit-learn pandas numpy imbalanced-learn
```

## Step 2: Check if Model Exists

Look for `Phishing_model.pki` in your project folder.

**If it doesn't exist**, train the model:
```powershell
python train_model.py
```
(This takes 2-3 minutes and creates the model file)

## Step 3: Run the Application

```powershell
python app.py
```

You should see:
```
✅ PRO SYSTEM ONLINE: Multi-Vector Protection Active.
 * Running on http://127.0.0.1:5000
```

## Step 4: Open in Browser

Open your browser and go to:
```
http://localhost:5000
```

## Step 5: Test the System

Try these URLs:

**Safe URL:**
```
https://www.google.com
```

**Phishing URL:**
```
http://192.168.1.1/secure-login.php
```

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'flask'"
**Solution:** Run `setup.bat` or install manually

### "Phishing_model.pki not found"
**Solution:** Run `python train_model.py`

### Port 5000 already in use
**Solution:** Change port in app.py (last line):
```python
app.run(debug=True, port=5001)
```

---

**Ready to present!** 🎓
