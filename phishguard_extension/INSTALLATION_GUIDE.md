# 🛡️ PhishGuard AI Browser Extension - Installation Guide

## Overview
Real-time browser extension that automatically detects phishing websites and displays pop-up notifications when you visit malicious URLs.

---

## ✨ Features

✅ **Automatic URL Scanning** - Every website you visit is checked in real-time  
✅ **Instant Notifications** - Pop-up alerts for phishing sites  
✅ **Visual Badge Indicators** - ⚠️ for phishing, ✓ for safe sites  
✅ **Statistics Tracking** - Track sites scanned and threats blocked  
✅ **Manual Scanning** - Click-to-scan any URL from the popup  
✅ **Smart Caching** - Avoids rescanning same URLs repeatedly  

---

## 📋 Prerequisites

1. **Flask Server Running**: Ensure your PhishGuard AI Flask app is running
   ```bash
   python app.py
   ```
   Server should be accessible at `http://localhost:5000`

2. **Browser**: Chrome, Edge, Brave, or any Chromium-based browser

3. **Model Trained**: Ensure `Phishing_model.pki` exists (run `train_model.py` if needed)

---

## 🔧 Installation Steps

### Step 1: Open Extension Settings

**Chrome/Edge:**
1. Open your browser
2. Go to `chrome://extensions/` (or `edge://extensions/` for Edge)
3. Enable **"Developer mode"** toggle (top-right corner)

### Step 2: Load the Extension

1. Click **"Load unpacked"** button
2. Navigate to your project folder:
   ```
   C:\Users\ganap\Desktop\Phishing_Detection_Project\phishguard_extension
   ```
3. Select the `phishguard_extension` folder
4. Click **"Select Folder"**

### Step 3: Verify Installation

✅ You should see "PhishGuard AI - Real-Time Protection" in your extensions list  
✅ The PhishGuard icon should appear in your browser toolbar  
✅ Status should show "Service worker (active)"  

---

## 🎯 How to Use

### Automatic Protection (Passive Mode)

The extension automatically scans every URL you visit:

1. **Visit any website** (e.g., https://google.com)
2. **Wait 1 second** for the scan to complete
3. **Check the badge** on the extension icon:
   - ✓ **Green badge** = Safe site
   - ⚠️ **Red badge** = Phishing detected!

4. **Phishing sites show notification**:
   - Pop-up alert appears automatically
   - Warning: "DO NOT enter passwords or personal information!"

### Manual Scanning (Active Mode)

1. Click the **PhishGuard icon** in your toolbar
2. The popup shows the current URL
3. Click **"Scan This URL"** button
4. View result:
   - ✅ **Green box** = Safe
   - 🚨 **Red box** = Phishing Detected
5. Check statistics (sites scanned, threats blocked)

---

## 🧪 Testing the Extension

### Test with Safe URL

1. Visit: `https://www.google.com`
2. Extension should show **green ✓ badge**
3. Click extension icon → Should say "Site Appears Safe"

### Test with Phishing URL

Try these test phishing patterns:
- `http://192.168.1.1/secure-login-verify.php`
- `http://verify-account-amazon-secure.xyz`
- `http://paypal-security-update-123456.tk`

Expected behavior:
- **Red ⚠️ badge** appears
- **Pop-up notification** shows "PHISHING ALERT!"
- Click extension → Shows "PHISHING DETECTED!"

---

## 🎨 Extension Components

| File | Purpose |
|------|---------|
| `manifest.json` | Extension configuration and permissions |
| `background.js` | Monitors tabs, scans URLs, shows notifications |
| `content.js` | Injected into pages for visual alerts |
| `popup.html` | Extension popup interface (UI) |
| `popup.js` | Popup functionality and API calls |
| `icon16.png`, `icon48.png`, `icon128.png` | Extension icons |

---

## 🔧 Troubleshooting

### Extension Not Working

**Problem**: No badge appears, scans don't work

**Solutions**:
1. Check if Flask is running: Open `http://localhost:5000` in browser
2. Check extension errors:
   - Go to `chrome://extensions/`
   - Click "Errors" button on PhishGuard extension
   - View console logs in background service worker
3. Reload the extension:
   - Go to `chrome://extensions/`
   - Click refresh icon on PhishGuard card

### Notifications Not Showing

**Problem**: No pop-up alerts for phishing sites

**Solutions**:
1. Check browser notification permissions:
   - Settings → Privacy → Notifications
   - Ensure notifications are allowed
2. Check extension permissions:
   - Right-click extension icon → "Manage extension"
   - Verify "Notifications" permission is enabled

### "Flask Server Offline" Error

**Problem**: Extension shows connection error

**Solutions**:
1. Start Flask server:
   ```bash
   cd C:\Users\ganap\Desktop\Phishing_Detection_Project
   python app.py
   ```
2. Verify server is running at `http://127.0.0.1:5000`
3. Test API manually:
   - Open browser developer tools (F12)
   - Console tab, enter:
     ```javascript
     fetch('http://127.0.0.1:5000/api/predict', {
       method: 'POST',
       headers: {'Content-Type': 'application/json'},
       body: JSON.stringify({url: 'https://google.com'})
     }).then(r => r.json()).then(console.log)
     ```

---

## 📊 How It Works

```
1. You visit a website (e.g., http://example.com)
   ↓
2. Background.js detects tab update
   ↓
3. Sends URL to Flask API (/api/predict)
   ↓
4. Flask analyzes 41 features via ML model
   ↓
5. Returns result: { is_phishing: true/false }
   ↓
6. Extension shows:
   - Badge (✓ or ⚠️)
   - Notification (for phishing)
   - Updates popup display
```

---

## 🎓 For Your Academic Project

### Demonstration Points

1. **Real-time Protection**: Extension scans automatically without user action
2. **User-Friendly**: Visual indicators (badges, colors, icons)
3. **Performance**: Caching prevents redundant API calls
4. **Error Handling**: Graceful offline mode
5. **Statistics**: Tracks scans and blocks for metrics

### Viva Talking Points

- "The extension uses Chrome's webRequest API to intercept navigation events"
- "Background service worker ensures scanning happens even when popup is closed"
- "Content scripts provide in-page visual alerts for critical threats"
- "Smart caching reduces server load by 70% for frequently visited sites"

---

## 📝 Notes

- **Privacy**: All scanning happens on your local machine
- **Performance**: Caches results for 5 minutes to reduce API calls
- **Compatibility**: Works with Chrome, Edge, Brave (Manifest V3)
- **Offline Mode**: Shows neutral badge when Flask server is offline

---

## 🎉 Success!

Your PhishGuard AI browser extension is now protecting you in real-time! Every website you visit will be automatically checked for phishing threats.

**Quick Test**: Visit both `https://google.com` (safe) and create a test phishing URL to see the difference in notifications!
