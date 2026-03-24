// PhishGuard AI - Popup Script

document.addEventListener('DOMContentLoaded', async () => {
    loadStats();
    await loadCurrentTabInfo();
});

// Load and display current tab information
async function loadCurrentTabInfo() {
    try {
        const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
        const urlDisplay = document.getElementById('url-display');

        if (tab && tab.url) {
            urlDisplay.textContent = tab.url;

            // Check if we have a cached scan result for this tab
            chrome.storage.local.get([`scan_${tab.id}`], (result) => {
                const scanData = result[`scan_${tab.id}`];
                if (scanData) {
                    displayResult(scanData.is_phishing, scanData.result, scanData.scanned_at);
                }
            });
        } else {
            urlDisplay.textContent = 'Unable to access URL';
        }
    } catch (error) {
        console.error('Error loading tab info:', error);
        document.getElementById('url-display').textContent = 'Error loading URL';
    }
}

// Scan button click handler
document.getElementById('scanBtn').addEventListener('click', async () => {
    const resultDiv = document.getElementById('result');
    const scanBtn = document.getElementById('scanBtn');

    try {
        const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });

        if (!tab || !tab.url) {
            showError('Unable to get current URL');
            return;
        }

        // Show analyzing state
        resultDiv.style.display = 'block';
        resultDiv.className = 'result-box analyzing';
        resultDiv.innerHTML = `
            <div class="loading-spinner"></div>
            <div class="result-text">Analyzing URL...</div>
            <div class="result-detail">Checking against AI model</div>
        `;
        scanBtn.disabled = true;
        scanBtn.textContent = '🔄 Scanning...';

        // Call API
        const response = await fetch('http://127.0.0.1:5000/api/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url: tab.url })
        });

        if (!response.ok) {
            throw new Error('API request failed');
        }

        const data = await response.json();

        // Store result
        chrome.storage.local.set({
            [`scan_${tab.id}`]: {
                url: tab.url,
                is_phishing: data.is_phishing,
                result: data.result,
                scanned_at: new Date().toLocaleTimeString()
            }
        });

        // Display result
        displayResult(data.is_phishing, data.result);

        // Update stats
        incrementStat('scannedCount');
        if (data.is_phishing) {
            incrementStat('blockedCount');
        }
        loadStats();

    } catch (error) {
        console.error('Scan error:', error);
        showError('Cannot connect to PhishGuard API. Is Flask running on localhost:5000?');
    } finally {
        scanBtn.disabled = false;
        scanBtn.textContent = '🔍 Scan This URL';
    }
});

// Display scan result
function displayResult(isPhishing, resultText, timestamp) {
    const resultDiv = document.getElementById('result');
    resultDiv.style.display = 'block';

    if (resultText === 'Non-Existent') {
        resultDiv.className = 'result-box analyzing';
        resultDiv.innerHTML = `
            <div class="result-icon">❓</div>
            <div class="result-text">URL Not Found</div>
            <div class="result-detail">This web address does not appear to exist.</div>
            ${timestamp ? `<div class="result-detail" style="margin-top: 8px;">Checked: ${timestamp}</div>` : ''}
        `;
    } else if (isPhishing) {
        resultDiv.className = 'result-box danger';
        resultDiv.innerHTML = `
            <div class="result-icon">✗</div>
            <div class="result-text">THREAT DETECTED!</div>
            <div class="result-detail">PhishGuard flag: MALICIOUS SITE</div>
            ${timestamp ? `<div class="result-detail" style="margin-top: 8px;">Scanned: ${timestamp}</div>` : ''}
        `;
    } else {
        resultDiv.className = 'result-box safe';
        resultDiv.innerHTML = `
            <div class="result-icon">✓</div>
            <div class="result-text">WEBSITE SAFE</div>
            <div class="result-detail">No phishing indicators found</div>
            ${timestamp ? `<div class="result-detail" style="margin-top: 8px;">Scanned: ${timestamp}</div>` : ''}
        `;
    }
}

// Show error message
function showError(message) {
    const resultDiv = document.getElementById('result');
    resultDiv.style.display = 'block';
    resultDiv.className = 'result-box analyzing';
    resultDiv.innerHTML = `
        <div class="result-icon">❌</div>
        <div class="result-text">Error</div>
        <div class="result-detail">${message}</div>
    `;
}

// Load statistics
function loadStats() {
    chrome.storage.local.get(['scannedCount', 'blockedCount'], (result) => {
        document.getElementById('scannedCount').textContent = result.scannedCount || 0;
        document.getElementById('blockedCount').textContent = result.blockedCount || 0;
    });
}

// Increment a statistic
function incrementStat(key) {
    chrome.storage.local.get([key], (result) => {
        const currentValue = result[key] || 0;
        chrome.storage.local.set({ [key]: currentValue + 1 });
    });
}