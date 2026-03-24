// PhishGuard AI - Background Service Worker
// Monitors all tab updates and checks URLs for phishing in real-time

// PhishGuard AI - Background Service Worker
// Monitors all tab updates and checks URLs for phishing in real-time

const API_URL = 'http://127.0.0.1:5000/api/predict';
const urlCache = new Map();

// Listen for tab updates
chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
    // Only scan when URL changes and is http/https
    if (changeInfo.url && changeInfo.url.startsWith('http')) {
        scanURL(changeInfo.url, tabId);
    }
    // Also scan when status is complete if it wasn't scanned on URL change
    else if (changeInfo.status === 'complete' && tab.url && tab.url.startsWith('http')) {
        scanURL(tab.url, tabId);
    }
});

// Listen for tab activation (user switches tabs)
chrome.tabs.onActivated.addListener(async (activeInfo) => {
    const tab = await chrome.tabs.get(activeInfo.tabId);
    if (tab.url && tab.url.startsWith('http')) {
        if (urlCache.has(tab.url)) {
            const cachedResult = urlCache.get(tab.url);
            updateBadge(activeInfo.tabId, cachedResult.is_phishing);
            // Notify content script of existing result
            chrome.tabs.sendMessage(activeInfo.tabId, {
                action: 'updateIndicator',
                status: cachedResult.is_phishing ? 'danger' : 'safe'
            }).catch(() => { });
        }
    }
});

// Listen for messages from content scripts
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    if (message.action === 'checkLink') {
        scanURL(message.url).then(result => {
            sendResponse(result);
        });
        return true;
    }
});

// Main scanning function
async function scanURL(url, tabId = null) {
    try {
        // 1. Check Cache
        if (urlCache.has(url)) {
            const cached = urlCache.get(url);
            const age = Date.now() - cached.timestamp;
            if (age < 300000) { // 5 mins
                handleScanResult(url, cached.is_phishing, cached.result, tabId);
                return;
            }
        }

        // 2. Call Flask API
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url: url })
        });

        if (!response.ok && response.status !== 404) {
            throw new Error(`API request failed with status: ${response.status}`);
        }

        const data = await response.json();
        console.log('PhishGuard API Response:', data);


        // 3. Cache & Handle
        urlCache.set(url, {
            is_phishing: data.is_phishing,
            result: data.result,
            timestamp: Date.now()
        });

        handleScanResult(url, data.is_phishing, data.result, tabId);

    } catch (error) {
        console.error('PhishGuard scan error:', error);
        if (tabId) updateBadge(tabId, null);
    }
}

function handleScanResult(url, isPhishing, resultText, tabId) {
    // Update Extension UI
    if (tabId) {
        updateBadge(tabId, isPhishing);

        // Notify Content Script to show the bubble indicator
        chrome.tabs.sendMessage(tabId, {
            action: 'updateIndicator',
            status: isPhishing ? 'danger' : 'safe'
        }).catch(() => { });

        // Store result for popup
        chrome.storage.local.set({
            [`scan_${tabId}`]: {
                url: url,
                is_phishing: isPhishing,
                result: resultText,
                scanned_at: new Date().toLocaleTimeString()
            }
        });
    }

    // Show persistent notification if phishing
    if (isPhishing) {
        console.log('🚨 PHISHING DETECTED! Triggering alerts for:', url);
        showPhishingNotification(url, tabId);
    }

}

// Show phishing alert notification
function showPhishingNotification(url, tabId) {
    const domain = new URL(url).hostname;
    chrome.notifications.create(`phishing_${tabId}_${Date.now()}`, {
        type: 'basic',
        iconUrl: 'icon128.png',
        title: '🚨 PHISHING ALERT!',
        message: `PhishGuard AI detected "${domain}" as MALICIOUS!`,
        priority: 2,
        requireInteraction: true
    });
}

// Update extension badge
function updateBadge(tabId, isPhishing) {
    if (isPhishing === true) {
        chrome.action.setBadgeText({ text: '!', tabId: tabId });
        chrome.action.setBadgeBackgroundColor({ color: '#ef4444', tabId: tabId });
    } else if (isPhishing === false) {
        chrome.action.setBadgeText({ text: '✓', tabId: tabId });
        chrome.action.setBadgeBackgroundColor({ color: '#22c55e', tabId: tabId });
    } else {
        chrome.action.setBadgeText({ text: '', tabId: tabId });
    }
}

// Cleanup cache
setInterval(() => {
    const now = Date.now();
    for (const [url, data] of urlCache.entries()) {
        if (now - data.timestamp > 600000) urlCache.delete(url);
    }
}, 600000);
