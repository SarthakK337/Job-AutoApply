document.addEventListener('DOMContentLoaded', function() {
    // DOM elements
    const geminiKeyInput = document.getElementById('geminiKey');
    const resumeTextArea = document.getElementById('resumeText');
    const maxApplicationsInput = document.getElementById('maxApplications');
    const saveSettingsBtn = document.getElementById('saveSettings');
    const startApplyingBtn = document.getElementById('startApplying');
    const stopApplyingBtn = document.getElementById('stopApplying');
    const statusDiv = document.getElementById('status');
    const progressBar = document.getElementById('progressBar');
    const appliedCountSpan = document.getElementById('appliedCount');
    const failedCountSpan = document.getElementById('failedCount');

    let isRunning = false;

    // Load saved settings
    loadSettings();

    // Event listeners
    saveSettingsBtn.addEventListener('click', saveSettings);
    startApplyingBtn.addEventListener('click', startApplying);
    stopApplyingBtn.addEventListener('click', stopApplying);

    function loadSettings() {
        chrome.storage.sync.get(['geminiKey', 'resumeText', 'maxApplications'], function(result) {
            if (result.geminiKey) {
                geminiKeyInput.value = result.geminiKey;
            }
            if (result.resumeText) {
                resumeTextArea.value = result.resumeText;
            }
            if (result.maxApplications) {
                maxApplicationsInput.value = result.maxApplications;
            }
        });
    }

    function saveSettings() {
        const settings = {
            geminiKey: geminiKeyInput.value,
            resumeText: resumeTextArea.value,
            maxApplications: parseInt(maxApplicationsInput.value)
        };

        chrome.storage.sync.set(settings, function() {
            showStatus('Settings saved successfully!', 'success');
            setTimeout(() => showStatus('Ready to start', 'ready'), 2000);
        });
    }

    function startApplying() {
        if (!geminiKeyInput.value || !resumeTextArea.value) {
            showStatus('Please enter Gemini API key and resume content', 'error');
            return;
        }

        isRunning = true;
        updateButtons();
        showStatus('Starting auto apply...', 'running');

        // Send message to content script
        chrome.tabs.query({active: true, currentWindow: true}, function(tabs) {
            chrome.tabs.sendMessage(tabs[0].id, {
                action: 'startAutoApply',
                settings: {
                    geminiKey: geminiKeyInput.value,
                    resumeText: resumeTextArea.value,
                    maxApplications: parseInt(maxApplicationsInput.value)
                }
            });
        });
    }

    function stopApplying() {
        isRunning = false;
        updateButtons();
        showStatus('Stopping...', 'ready');

        chrome.tabs.query({active: true, currentWindow: true}, function(tabs) {
            chrome.tabs.sendMessage(tabs[0].id, {action: 'stopAutoApply'});
        });
    }

    function updateButtons() {
        startApplyingBtn.disabled = isRunning;
        stopApplyingBtn.disabled = !isRunning;
    }

    function showStatus(message, type) {
        statusDiv.textContent = message;
        statusDiv.className = `status ${type}`;
    }

    function updateProgress(current, total) {
        const percentage = (current / total) * 100;
        progressBar.style.width = percentage + '%';
    }

    function updateStats(applied, failed) {
        appliedCountSpan.textContent = applied;
        failedCountSpan.textContent = failed;
    }

    // Listen for messages from content script
    chrome.runtime.onMessage.addListener(function(request, sender, sendResponse) {
        if (request.action === 'updateStatus') {
            showStatus(request.message, request.type);
        } else if (request.action === 'updateProgress') {
            updateProgress(request.current, request.total);
        } else if (request.action === 'updateStats') {
            updateStats(request.applied, request.failed);
        } else if (request.action === 'autoApplyComplete') {
            isRunning = false;
            updateButtons();
            showStatus(`Completed! Applied: ${request.applied}, Failed: ${request.failed}`, 'success');
        }
    });
});
