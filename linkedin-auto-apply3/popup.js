document.addEventListener('DOMContentLoaded', function() {
    loadSettings();
    setupEventListeners();
});

function loadSettings() {
    try {
        chrome.storage.sync.get(['apiKey', 'resume', 'name', 'email', 'phone'], function(data) {
            if (chrome.runtime.lastError) {
                console.error('Storage error:', chrome.runtime.lastError);
                return;
            }
            
            document.getElementById('apiKey').value = data.apiKey || '';
            document.getElementById('resume').value = data.resume || '';
            document.getElementById('name').value = data.name || '';
            document.getElementById('email').value = data.email || '';
            document.getElementById('phone').value = data.phone || '';
        });
    } catch (error) {
        console.error('Error loading settings:', error);
    }
}

function setupEventListeners() {
    // Save settings
    document.getElementById('save').addEventListener('click', function() {
        try {
            const settings = {
                apiKey: document.getElementById('apiKey').value,
                resume: document.getElementById('resume').value,
                name: document.getElementById('name').value,
                email: document.getElementById('email').value,
                phone: document.getElementById('phone').value
            };
            
            chrome.storage.sync.set(settings, function() {
                if (chrome.runtime.lastError) {
                    console.error('Save error:', chrome.runtime.lastError);
                    updateStatus('Error saving settings');
                    return;
                }
                
                updateStatus('Settings Saved!');
                setTimeout(() => updateStatus('Ready'), 2000);
            });
        } catch (error) {
            console.error('Save error:', error);
            updateStatus('Error saving settings');
        }
    });
    
    // Start auto apply
    document.getElementById('start').addEventListener('click', async function() {
        try {
            const count = parseInt(document.getElementById('count').value);
            
            if (!count || count < 1 || count > 20) {
                updateStatus('Please enter valid count (1-20)');
                return;
            }
            
            // Check if on LinkedIn
            const tabs = await chrome.tabs.query({active: true, currentWindow: true});
            const tab = tabs[0];
            
            if (!tab || !tab.url || !tab.url.includes('linkedin.com')) {
                updateStatus('Please go to LinkedIn Jobs first!');
                return;
            }
            
            updateStatus('Starting...');
            
            // Send message to content script
            chrome.tabs.sendMessage(tab.id, {
                action: 'startApply',
                count: count
            }, function(response) {
                if (chrome.runtime.lastError) {
                    console.error('Message error:', chrome.runtime.lastError);
                    updateStatus('Error: Make sure you\'re on LinkedIn');
                }
            });
            
        } catch (error) {
            console.error('Start error:', error);
            updateStatus('Error starting application process');
        }
    });
}

function updateStatus(message) {
    const statusElement = document.getElementById('status');
    if (statusElement) {
        statusElement.textContent = message;
    }
}

// Listen for updates from content script
if (chrome.runtime && chrome.runtime.onMessage) {
    chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
        if (message && message.status) {
            updateStatus(message.status);
        }
    });
}
