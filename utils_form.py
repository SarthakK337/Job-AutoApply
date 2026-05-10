import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

def get_label_text(driver, el):
    # 1) <label for="…">
    id_ = el.get_attribute("id")
    if id_:
        labels = driver.find_elements(By.CSS_SELECTOR, f"label[for='{id_}']")
        if labels:
            return labels[0].text.strip()

    # 2) wrapped by <label> (use find_elements so it won’t throw)
    wrapped = el.find_elements(By.XPATH, "ancestor::label")
    if wrapped:
        txt = wrapped[0].text.strip()
        if txt:
            return txt

    # 3) aria-label, placeholder, title, alt, name
    for attr in ("aria-label", "placeholder", "title", "alt", "name"):
        val = el.get_attribute(attr)
        if val and val.strip():
            return val.strip()

    # 4) button text
    if el.tag_name.lower() == "button":
        return el.text.strip()

    return ""

# Helper function to get XPath
def get_xpath(driver, el):
    return driver.execute_script("""
    function getStableXPath(el) {
        if (el.id) return '//*[@id="' + el.id + '"]';
        let path = [];
        for (; el && el.nodeType === 1; el = el.parentNode) {
            let index = 0;
            for (let sib = el.previousSibling; sib; sib = sib.previousSibling) {
                if (sib.nodeType === 1 && sib.tagName === el.tagName) index++;
            }
            let tag = el.tagName.toLowerCase();
            if (el.className) {
                tag += '[contains(@class, "' + el.className.split(' ')[0] + '")]';
            }
            path.unshift(tag + (index > 0 ? '[' + (index + 1) + ']' : ''));
        }
        return path.length ? '/' + path.join('/') : null;
    }
    return getStableXPath(arguments[0]);
    """, el)
    
def extract_form_elements(url):
    opts = Options()
    opts.add_argument("--headless")
    opts.add_argument("--disable-gpu")
    driver = webdriver.Chrome(options=opts)
    driver.get(url)
    time.sleep(2)

    # Expanded selector to include custom dropdown components
    raw = driver.find_elements(By.CSS_SELECTOR, """
        input, select, textarea, button,
        div[role='combobox'], 
        div[class*='dropdown'],
        div[class*='toggle'],
        div[class*='yesno']
    """)
    
    elems = []
    for el in raw:
        tag = el.tag_name.lower()
        el_class = el.get_attribute("class") or ""
        role = el.get_attribute("role") or ""
        typ = el.get_attribute("type") or ""
        
        # Detect custom dropdowns
        is_custom_dropdown = ("dropdown" in el_class) or (role == "combobox")
        
        # Detect yes/no toggle groups
        is_yesno_group = "yesno" in el_class
        
        # Detect file inputs (they're often hidden with visible buttons)
        is_file_input = tag == "input" and typ == "file"
        
        # Get label using improved method
        label = get_label_text(driver, el)

        # Handle custom dropdowns
        options = []
        if is_custom_dropdown:
            try:
                el.click()
                time.sleep(0.2)
                options = [opt.text.strip() for opt in 
                          driver.find_elements(By.CSS_SELECTOR, "div[role='option']")]
                el.click()  # Close dropdown
            except:
                pass

         # Handle yes/no groups
        if is_yesno_group:
            typ = "radio"
            options = ["Yes", "No"]
            # Find actual hidden input
            hidden_input = el.find_elements(By.XPATH, ".//input[@type='checkbox']")
            if hidden_input:
                xpath = get_xpath(driver, hidden_input[0])
            else:
                xpath = get_xpath(driver, el)

        # Generate reliable XPath
        xpath = driver.execute_script("""
        function getStableXPath(el) {
            if (el.id) return '//*[@id="' + el.id + '"]';
            let path = [];
            for (; el && el.nodeType === 1; el = el.parentNode) {
                let index = 0;
                for (let sib = el.previousSibling; sib; sib = sib.previousSibling) {
                    if (sib.nodeType === 1 && sib.tagName === el.tagName) index++;
                }
                let tag = el.tagName.toLowerCase();
                if (el.className) {
                    tag += '[contains(@class, "' + el.className.split(' ')[0] + '")]';
                }
                path.unshift(tag + (index > 0 ? '[' + (index + 1) + ']' : ''));
            }
            return path.length ? '/' + path.join('/') : null;
        }
        return getStableXPath(arguments[0]);
        """, el)

        elems.append({
            "tag": tag,
            "type": typ,
            "label": label,
            "name": el.get_attribute("name") or "",
            "xpath": xpath,
            "options": options,
            "class": el_class,
            "role": role,
            "is_custom_dropdown": is_custom_dropdown,
            "is_yesno_group": is_yesno_group
        })

    driver.quit()
    return elems