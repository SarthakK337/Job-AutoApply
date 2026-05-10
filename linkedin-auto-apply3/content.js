let applying = false;
let currentCount = 0;
let targetCount = 0;

chrome.runtime.onMessage.addListener(async (message) => {
    if (message.action === 'startApply') {
        targetCount = message.count;
        currentCount = 0;
        applying = true;
        startAutoApply();
    }
});

async function startAutoApply() {
    chrome.runtime.sendMessage({status: `Applying to jobs... (0/${targetCount})`});
    
    while (applying && currentCount < targetCount) {
        const jobCard = findEasyApplyJob();
        
        if (!jobCard) {
            chrome.runtime.sendMessage({status: 'No more Easy Apply jobs found'});
            break;
        }
        
        await applyToJob(jobCard);
        currentCount++;
        
        chrome.runtime.sendMessage({status: `Applied: ${currentCount}/${targetCount}`});
        
        if (currentCount < targetCount) {
            await sleep(8000); // 8 second delay
        }
    }
    
    chrome.runtime.sendMessage({status: `Completed! Applied to ${currentCount} jobs`});
    applying = false;
}

function findEasyApplyJob() {
    // Find job cards with Easy Apply button that haven't been applied to
    const jobCards = document.querySelectorAll('[data-job-id]');
    
    for (const card of jobCards) {
        const easyApplyBtn = card.querySelector('button[data-test-job-apply-button]') ||
                            card.querySelector('button[aria-label*="Easy Apply"]');
        const applied = card.querySelector('[data-test-job-card-applied="true"]') ||
                       card.textContent.includes('Applied');
        
        if (easyApplyBtn && !applied && easyApplyBtn.textContent.includes('Easy Apply')) {
            return card;
        }
    }
    
    // Try to load more jobs
    const loadMoreBtn = document.querySelector('button[aria-label*="See more jobs"]');
    if (loadMoreBtn) {
        loadMoreBtn.click();
        return null;
    }
    
    return null;
}

async function applyToJob(jobCard) {
    try {
        // Click job card
        jobCard.click();
        await sleep(2000);
        
        // Click Easy Apply button
        const applyBtn = jobCard.querySelector('button[data-test-job-apply-button]') ||
                        document.querySelector('button[aria-label*="Easy Apply"]');
        
        if (applyBtn) {
            applyBtn.click();
            await sleep(3000);
            
            // Handle the application modal
            await handleApplicationModal();
        }
    } catch (error) {
        console.log('Error applying:', error);
    }
}

async function handleApplicationModal() {
    let attempts = 0;
    
    while (attempts < 3) {
        const modal = document.querySelector('[data-test-modal]') ||
                     document.querySelector('.jobs-easy-apply-modal');
        
        if (!modal) break;
        
        // Fill form fields
        await fillBasicFields(modal);
        
        // Find next/submit button
        const nextBtn = modal.querySelector('button[aria-label*="Continue"]') ||
                       modal.querySelector('button[aria-label*="Submit"]') ||
                       modal.querySelector('button[data-test-modal-submit]');
        
        if (nextBtn && !nextBtn.disabled) {
            nextBtn.click();
            await sleep(2000);
            attempts++;
        } else {
            // Check if submitted successfully
            if (document.querySelector('.jobs-easy-apply-success-modal')) {
                console.log('Application submitted!');
                break;
            }
            
            // Close modal if stuck
            const closeBtn = modal.querySelector('button[aria-label*="Dismiss"]');
            if (closeBtn) closeBtn.click();
            break;
        }
    }
}

async function fillBasicFields(modal) {
    // Get saved data
    const data = await chrome.storage.sync.get(['name', 'email', 'phone', 'resume', 'apiKey']);
    
    // Fill text inputs
    const inputs = modal.querySelectorAll('input[type="text"], input[type="email"], input[type="tel"]');
    
    for (const input of inputs) {
        let value = '';
        const label = getInputLabel(input).toLowerCase();
        
        if (label.includes('name')) {
            value = data.name;
        } else if (label.includes('email')) {
            value = data.email;
        } else if (label.includes('phone')) {
            value = data.phone;
        }
        
        if (value && !input.value) {
            input.focus();
            input.value = value;
            input.dispatchEvent(new Event('input', {bubbles: true}));
            await sleep(300);
        }
    }
    
    // Fill textareas with AI help
    const textareas = modal.querySelectorAll('textarea');
    for (const textarea of textareas) {
        if (!textarea.value && data.apiKey && data.resume) {
            const label = getInputLabel(textarea);
            const response = await generateAIResponse(label, data.resume, data.apiKey);
            if (response) {
                textarea.focus();
                textarea.value = response;
                textarea.dispatchEvent(new Event('input', {bubbles: true}));
                await sleep(500);
            }
        }
    }
}

function getInputLabel(input) {
    const label = document.querySelector(`label[for="${input.id}"]`) ||
                 input.closest('div')?.querySelector('label') ||
                 input.previousElementSibling;
    
    return label?.textContent || input.placeholder || input.getAttribute('aria-label') || '';
}

async function generateAIResponse(fieldLabel, resume, apiKey) {
    try {
        const response = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key=${apiKey}`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                contents: [{
                    parts: [{
                        text: `Based on this resume: "${resume}", write a brief professional response for: "${fieldLabel}". Keep it under 150 words.`
                    }]
                }]
            })
        });
        
        const data = await response.json();
        return data.candidates?.[0]?.content?.parts?.[0]?.text || '';
    } catch (error) {
        console.log('AI response error:', error);
        return '';
    }
}

function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}
