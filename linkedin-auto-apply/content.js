class LinkedInAutoApply {
    constructor() {
        this.isRunning = false;
        this.settings = null;
        this.appliedCount = 0;
        this.failedCount = 0;
        this.currentJobIndex = 0;
        this.jobs = [];
        this.geminiApiUrl = 'https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent';
    }

    async startAutoApply(settings) {
        this.settings = settings;
        this.isRunning = true;
        this.appliedCount = 0;
        this.failedCount = 0;
        this.currentJobIndex = 0;

        try {
            // Navigate to Easy Apply jobs if not already there
            if (!window.location.href.includes('f_LF=f_AL')) {
                window.location.href = 'https://www.linkedin.com/jobs/search/?f_LF=f_AL';
                return;
            }

            await this.delay(3000);
            await this.findJobs();
            await this.processJobs();

        } catch (error) {
            this.sendMessage('updateStatus', {message: `Error: ${error.message}`, type: 'error'});
        }
    }

    async findJobs() {
        this.sendMessage('updateStatus', {message: 'Finding Easy Apply jobs...', type: 'running'});
        
        // Scroll to load more jobs
        for (let i = 0; i < 3; i++) {
            window.scrollTo(0, document.body.scrollHeight);
            await this.delay(2000);
        }

        this.jobs = Array.from(document.querySelectorAll('[data-job-id]')).slice(0, this.settings.maxApplications);
        
        if (this.jobs.length === 0) {
            throw new Error('No Easy Apply jobs found. Please navigate to LinkedIn jobs with Easy Apply filter.');
        }

        this.sendMessage('updateStatus', {message: `Found ${this.jobs.length} jobs to apply to`, type: 'running'});
    }

    async processJobs() {
        for (let i = 0; i < this.jobs.length && this.isRunning; i++) {
            this.currentJobIndex = i;
            
            this.sendMessage('updateProgress', {current: i, total: this.jobs.length});
            this.sendMessage('updateStatus', {message: `Processing job ${i + 1}/${this.jobs.length}...`, type: 'running'});

            try {
                await this.applyToJob(this.jobs[i]);
                this.appliedCount++;
                this.sendMessage('updateStats', {applied: this.appliedCount, failed: this.failedCount});
                
                // Add random delay between applications
                await this.delay(this.randomDelay(10000, 20000));
                
            } catch (error) {
                console.error(`Error applying to job ${i + 1}:`, error);
                this.failedCount++;
                this.sendMessage('updateStats', {applied: this.appliedCount, failed: this.failedCount});
                await this.delay(5000);
            }
        }

        this.sendMessage('autoApplyComplete', {applied: this.appliedCount, failed: this.failedCount});
    }

    async applyToJob(jobElement) {
        // Click on job to view details
        await this.clickElement(jobElement);
        await this.delay(3000);

        // Get job details
        const jobDetails = await this.getJobDetails();
        
        // Find and click Easy Apply button
        const easyApplyBtn = await this.findEasyApplyButton();
        if (!easyApplyBtn) {
            throw new Error('Easy Apply button not found');
        }

        await this.clickElement(easyApplyBtn);
        await this.delay(3000);

        // Handle application form
        await this.fillApplicationForm(jobDetails);
    }

    async getJobDetails() {
        const titleSelectors = ['h1', '.job-details-jobs-unified-top-card__job-title'];
        const companySelectors = ['.job-details-jobs-unified-top-card__company-name'];
        const descriptionSelectors = ['.jobs-description-content__text', '.jobs-box__html-content'];

        const title = await this.getTextFromSelectors(titleSelectors) || 'Unknown Title';
        const company = await this.getTextFromSelectors(companySelectors) || 'Unknown Company';
        const description = await this.getTextFromSelectors(descriptionSelectors) || 'No description';

        return { title, company, description };
    }

    async getTextFromSelectors(selectors) {
        for (const selector of selectors) {
            try {
                const element = document.querySelector(selector);
                if (element && element.textContent.trim()) {
                    return element.textContent.trim();
                }
            } catch (error) {
                continue;
            }
        }
        return null;
    }

    async findEasyApplyButton() {
        const selectors = [
            'button[aria-label*="Easy Apply"]',
            'button:contains("Easy Apply")',
            '.jobs-apply-button'
        ];

        for (const selector of selectors) {
            try {
                const buttons = document.querySelectorAll(selector);
                for (const button of buttons) {
                    if (button.textContent.includes('Easy Apply') || button.getAttribute('aria-label')?.includes('Easy Apply')) {
                        return button;
                    }
                }
            } catch (error) {
                continue;
            }
        }
        return null;
    }

    async fillApplicationForm(jobDetails) {
        let step = 0;
        const maxSteps = 10;

        while (step < maxSteps && this.isRunning) {
            step++;
            await this.delay(2000);

            // Handle different form elements
            await this.handleFileUploads();
            await this.handleTextAreas(jobDetails);
            await this.handleTextInputs(jobDetails);
            await this.handleDropdowns();
            await this.handleRadioButtons();

            // Look for navigation buttons
            const navigationResult = await this.handleNavigationButtons();
            
            if (navigationResult === 'submitted') {
                return true;
            } else if (navigationResult === 'next') {
                continue;
            } else if (navigationResult === 'done') {
                return true;
            } else {
                break;
            }
        }

        throw new Error('Could not complete application form');
    }

    async handleTextAreas(jobDetails) {
        const textAreas = document.querySelectorAll('textarea');
        
        for (const textarea of textAreas) {
            if (textarea.offsetParent !== null && !textarea.value.trim()) {
                const label = this.getFieldLabel(textarea);
                const response = await this.generateAIResponse(label, jobDetails);
                
                if (response) {
                    textarea.value = response;
                    textarea.dispatchEvent(new Event('input', { bubbles: true }));
                    textarea.dispatchEvent(new Event('change', { bubbles: true }));
                    await this.delay(1000);
                }
            }
        }
    }

    async handleTextInputs(jobDetails) {
        const textInputs = document.querySelectorAll('input[type="text"], input[type="number"]');
        
        for (const input of textInputs) {
            if (input.offsetParent !== null && !input.value.trim()) {
                const label = this.getFieldLabel(input).toLowerCase();
                
                if (label.includes('salary') || label.includes('expected') || label.includes('compensation')) {
                    input.value = 'Negotiable';
                } else if (label.includes('years') || label.includes('experience')) {
                    const experience = await this.generateAIResponse(`How many years of experience do I have relevant to ${jobDetails.title}? Give only a number.`, jobDetails);
                    const years = experience?.match(/\d+/)?.[0] || '3';
                    input.value = years;
                } else if (label.includes('phone')) {
                    const phone = await this.generateAIResponse('What is my phone number from my resume? Give only the number.', jobDetails);
                    input.value = phone || '';
                }
                
                input.dispatchEvent(new Event('input', { bubbles: true }));
                input.dispatchEvent(new Event('change', { bubbles: true }));
                await this.delay(500);
            }
        }
    }

    async handleDropdowns() {
        const selects = document.querySelectorAll('select');
        
        for (const select of selects) {
            if (select.offsetParent !== null && !select.value) {
                const options = select.querySelectorAll('option');
                if (options.length > 1) {
                    const label = this.getFieldLabel(select).toLowerCase();
                    
                    if (label.includes('authorized') || label.includes('eligible')) {
                        // Look for Yes option
                        const yesOption = Array.from(options).find(opt => opt.textContent.toLowerCase().includes('yes'));
                        if (yesOption) {
                            select.value = yesOption.value;
                        } else {
                            select.selectedIndex = 1;
                        }
                    } else {
                        select.selectedIndex = 1; // Select first real option
                    }
                    
                    select.dispatchEvent(new Event('change', { bubbles: true }));
                    await this.delay(500);
                }
            }
        }
    }

    async handleRadioButtons() {
        const radioGroups = {};
        const radios = document.querySelectorAll('input[type="radio"]');
        
        for (const radio of radios) {
            if (radio.offsetParent !== null) {
                const name = radio.getAttribute('name');
                if (name && !radioGroups[name]) {
                    const label = this.getFieldLabel(radio).toLowerCase();
                    
                    if (label.includes('authorized') || label.includes('eligible')) {
                        // Look for Yes option
                        if (radio.value.toLowerCase().includes('yes') || label.includes('yes')) {
                            radio.checked = true;
                            radioGroups[name] = true;
                        }
                    } else {
                        radio.checked = true;
                        radioGroups[name] = true;
                    }
                    
                    if (radio.checked) {
                        radio.dispatchEvent(new Event('change', { bubbles: true }));
                        await this.delay(500);
                    }
                }
            }
        }
    }

    async handleFileUploads() {
        // File uploads are typically handled automatically by LinkedIn
        // when you have a resume already uploaded to your profile
        return true;
    }

    async handleNavigationButtons() {
        // Look for Submit button first
        const submitSelectors = [
            'button[aria-label*="Submit"]',
            'button:contains("Submit application")',
            'button:contains("Submit")'
        ];
        
        for (const selector of submitSelectors) {
            const buttons = this.querySelectorAllWithText(selector);
            for (const button of buttons) {
                if (button.offsetParent !== null && 
                    (button.textContent.toLowerCase().includes('submit') || 
                     button.getAttribute('aria-label')?.toLowerCase().includes('submit'))) {
                    await this.clickElement(button);
                    await this.delay(3000);
                    return 'submitted';
                }
            }
        }
        
        // Look for Next button
        const nextSelectors = [
            'button[aria-label*="Continue"]',
            'button:contains("Next")',
            'button:contains("Review")'
        ];
        
        for (const selector of nextSelectors) {
            const buttons = this.querySelectorAllWithText(selector);
            for (const button of buttons) {
                if (button.offsetParent !== null) {
                    await this.clickElement(button);
                    await this.delay(2000);
                    return 'next';
                }
            }
        }
        
        // Look for Done/Close buttons
        const doneSelectors = [
            'button[aria-label*="Dismiss"]',
            'button:contains("Done")',
            'button:contains("Close")'
        ];
        
        for (const selector of doneSelectors) {
            const buttons = this.querySelectorAllWithText(selector);
            for (const button of buttons) {
                if (button.offsetParent !== null) {
                    await this.clickElement(button);
                    await this.delay(1000);
                    return 'done';
                }
            }
        }
        
        return 'none';
    }

    querySelectorAllWithText(selector) {
        if (selector.includes(':contains(')) {
            const text = selector.match(/:contains\("([^"]+)"\)/)?.[1];
            const baseSelector = selector.replace(/:contains\("[^"]+"\)/, '');
            const elements = document.querySelectorAll(baseSelector);
            return Array.from(elements).filter(el => el.textContent.includes(text));
        }
        return document.querySelectorAll(selector);
    }

    getFieldLabel(element) {
        // Try aria-label first
        const ariaLabel = element.getAttribute('aria-label');
        if (ariaLabel) return ariaLabel;
        
        // Try associated label
        const id = element.getAttribute('id');
        if (id) {
            const label = document.querySelector(`label[for="${id}"]`);
            if (label) return label.textContent;
        }
        
        // Try parent label
        const parentLabel = element.closest('label');
        if (parentLabel) return parentLabel.textContent;
        
        // Try nearby text
        const parent = element.parentElement;
        const labelElements = parent?.querySelectorAll('label, .field-label, .form-label');
        if (labelElements?.length > 0) {
            return labelElements[0].textContent;
        }
        
        // Try placeholder
        const placeholder = element.getAttribute('placeholder');
        if (placeholder) return placeholder;
        
        return 'Please provide relevant information for this field';
    }

    async generateAIResponse(question, jobDetails) {
        try {
            const prompt = `
Job Information:
- Title: ${jobDetails.title}
- Company: ${jobDetails.company}
- Description: ${jobDetails.description.substring(0, 1000)}

My Resume:
${this.settings.resumeText.substring(0, 2000)}

Question: ${question}

Please provide a professional, concise answer (max 200 words). If it's a yes/no question, start with Yes or No clearly.
            `;

            const response = await fetch(`${this.geminiApiUrl}?key=${this.settings.geminiKey}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    contents: [{
                        parts: [{
                            text: prompt
                        }]
                    }]
                })
            });

            if (!response.ok) {
                throw new Error(`Gemini API error: ${response.status}`);
            }

            const data = await response.json();
            return data.candidates?.[0]?.content?.parts?.[0]?.text?.trim() || 
                   'I am interested in this position and believe my skills align well with the requirements.';

        } catch (error) {
            console.error('Error generating AI response:', error);
            return 'I am interested in this position and believe my skills align well with the requirements.';
        }
    }

    async clickElement(element) {
        return new Promise((resolve) => {
            try {
                element.scrollIntoView({ behavior: 'smooth', block: 'center' });
                setTimeout(() => {
                    element.click();
                    resolve();
                }, 500);
            } catch (error) {
                // Fallback to JavaScript click
                element.dispatchEvent(new MouseEvent('click', { bubbles: true }));
                resolve();
            }
        });
    }

    delay(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }

    randomDelay(min, max) {
        return Math.floor(Math.random() * (max - min + 1)) + min;
    }

    sendMessage(action, data) {
        chrome.runtime.sendMessage({ action, ...data });
    }

    stop() {
        this.isRunning = false;
        this.sendMessage('updateStatus', {message: 'Stopped by user', type: 'ready'});
    }
}

// Initialize the auto-apply system
const linkedInAutoApply = new LinkedInAutoApply();

// Listen for messages from popup
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'startAutoApply') {
        linkedInAutoApply.startAutoApply(request.settings);
    } else if (request.action === 'stopAutoApply') {
        linkedInAutoApply.stop();
    }
    sendResponse({success: true});
});
