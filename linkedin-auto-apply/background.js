// Background service worker for the extension
chrome.runtime.onInstalled.addListener(() => {
    console.log('LinkedIn Auto Apply extension installed');
});

// Handle messages between popup and content scripts
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    // Forward messages between popup and content script
    sendResponse({success: true});
});
