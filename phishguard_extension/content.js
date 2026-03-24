// PhishGuard AI - Content Script
// Injected into every page for visual alerts and safety indicators

// Listen for messages from background script
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    console.log('PhishGuard Content Script received action:', message.action, 'Status:', message.status);
    if (message.action === 'playAlert') {

        const audio = new Audio();
        audio.src = 'data:audio/wav;base64,UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1fdJivrJBhNjVgodDbq2EcBj+a2/LDciUFLIHO8tiJNwgZaLvt559NEAxQp+PwtmMcBjiR1/LMeSwFJHfH8N2QQAoUXrTp66hVFApGn+DwsGghBTGH0fPTgjMGHm7A7+OZTA0PVqvn77BdGAg+ltryxnMpBSp+zPLaizsIGGS57OihUBELTKXh8bllHAU2';
        audio.play().catch(() => { });
    }

    if (message.action === 'showPhishingOverlay') {
        showWarningOverlay();
    }

    if (message.action === 'updateIndicator') {
        updateSafetyIndicator(message.status);
    }
});

// Proactive Protection: Scan links on the page after load
window.addEventListener('load', () => {
    createSafetyIndicator(); // Initialize the bubble
    setTimeout(scanLinksOnPage, 2000); // Wait for dynamic content
});

function createSafetyIndicator() {
    if (document.getElementById('phishguard-indicator')) return;

    const indicator = document.createElement('div');
    indicator.id = 'phishguard-indicator';
    indicator.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        width: 50px;
        height: 50px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;
        color: white;
        z-index: 2147483647;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        cursor: pointer;
        transition: all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        background: #64748b; /* Neutral gray while loading */
        opacity: 0.8;
    `;

    indicator.innerHTML = '⏳';
    indicator.title = 'PhishGuard AI: Analyzing Site...';

    // Click to re-scan or open popup
    indicator.onclick = () => {
        window.location.reload();
    };

    document.body.appendChild(indicator);
}

function updateSafetyIndicator(status) {
    const indicator = document.getElementById('phishguard-indicator');
    if (!indicator) return;

    if (status === 'safe') {
        indicator.style.background = 'linear-gradient(135deg, #22c55e 0%, #16a34a 100%)';
        indicator.innerHTML = '✓';
        indicator.title = 'PhishGuard AI: Verified Safe Site';
        indicator.style.opacity = '0.9';
    } else if (status === 'danger') {
        indicator.style.background = 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)';
        indicator.innerHTML = '✗';
        indicator.title = 'PhishGuard AI: MALICIOUS SITE DETECTED!';
        indicator.style.opacity = '1';
        indicator.style.transform = 'scale(1.2)';

        // Add "Threat Detected" label
        if (!document.getElementById('pg-threat-label')) {
            const label = document.createElement('div');
            label.id = 'pg-threat-label';
            label.style.cssText = `
                position: fixed;
                bottom: 75px;
                right: 20px;
                background: #ef4444;
                color: white;
                padding: 4px 12px;
                border-radius: 4px;
                font-size: 12px;
                font-weight: bold;
                z-index: 2147483647;
                box-shadow: 0 2px 8px rgba(0,0,0,0.2);
            `;
            label.textContent = 'THREAT DETECTED';
            document.body.appendChild(label);
        }

        showWarningOverlay(); // Auto-show warning for extreme threats
    }
}

async function scanLinksOnPage() {
    const links = Array.from(document.querySelectorAll('a[href^="http"]'));
    const topLinks = links.slice(0, 15);

    for (const link of topLinks) {
        chrome.runtime.sendMessage({ action: 'checkLink', url: link.href }, (response) => {
            if (response && response.is_phishing !== undefined) {
                injectBadge(link, response.is_phishing ? 'danger' : 'safe');
            }
        });
    }
}

function injectBadge(element, status) {
    if (element.querySelector('.pg-badge')) return;

    const badge = document.createElement('span');
    badge.className = 'pg-badge';
    badge.style.cssText = `
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 14px;
        height: 14px;
        border-radius: 50%;
        margin-left: 4px;
        font-size: 10px;
        color: white;
        vertical-align: middle;
        box-shadow: 0 1px 3px rgba(0,0,0,0.2);
    `;

    if (status === 'danger') {
        badge.innerHTML = '✗';
        badge.style.backgroundColor = '#ef4444';
        badge.title = 'PhishGuard: Highly Suspicious';
    } else {
        badge.innerHTML = '✓';
        badge.style.backgroundColor = '#22c55e';
        badge.title = 'PhishGuard: Safe';
    }

    element.appendChild(badge);
}

function showWarningOverlay() {
    console.log('🚨 PHISHING OVERLAY TRIGGERED!');
    if (document.getElementById('phishguard-overlay')) return;


    const overlay = document.createElement('div');
    overlay.id = 'phishguard-overlay';
    overlay.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(15, 23, 42, 0.98);
        z-index: 2147483647;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        color: white;
        font-family: 'Segoe UI', system-ui, sans-serif;
    `;

    overlay.innerHTML = `
        <div style="background: rgba(239, 68, 68, 0.1); border: 2px solid #ef4444; padding: 40px; border-radius: 24px; max-width: 550px; text-align: center; backdrop-filter: blur(10px);">
            <div style="font-size: 80px; margin-bottom: 20px;">🚨</div>
            <h1 style="color: #ef4444; margin: 0 0 16px 0; font-size: 32px; font-weight: 800; letter-spacing: -1px;">DANGER! PHISHING DETECTED</h1>
            <p style="color: #cbd5e1; font-size: 18px; line-height: 1.6; margin-bottom: 32px;">
                PhishGuard AI has flagged this page as <strong>MALICIOUS</strong>. <br>
                Entering your credentials here will likely result in identity theft.
            </p>
            <div style="display: flex; gap: 16px; justify-content: center;">
                <button onclick="window.history.back()" style="background: #ef4444; color: white; border: none; padding: 14px 32px; border-radius: 12px; font-size: 16px; font-weight: 700; cursor: pointer; transition: 0.2s;">
                    ← Get Me Out of Here
                </button>
                <button onclick="document.getElementById('phishguard-overlay').remove()" style="background: transparent; color: #94a3b8; border: 1px solid #334155; padding: 14px 24px; border-radius: 12px; font-size: 14px; font-weight: 500; cursor: pointer;">
                    Ignore Warning
                </button>
            </div>
        </div>
    `;

    document.body.appendChild(overlay);
}
