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


def extract_form_elements(url):
    opts = Options()
    opts.add_argument("--headless")
    opts.add_argument("--disable-gpu")
    driver = webdriver.Chrome(options=opts)
    driver.get(url)
    time.sleep(2)

    raw = driver.find_elements(By.CSS_SELECTOR, "input, select, textarea, button")
    elems = []
    for el in raw:
        tag = el.tag_name.lower()
        typ = el.get_attribute("type") or ""
        label = get_label_text(driver, el)

        # For selects: collect options
        options = []
        if tag == "select":
            for opt in el.find_elements(By.TAG_NAME, "option"):
                val = opt.get_attribute("value") or opt.text
                options.append(val.strip())

        # Build a normalized record
        xpath = driver.execute_script("""
        function getXPath(el){
            if(el.id) return 'id(\"'+el.id+'\")';
            if(el===document.body) return el.tagName.toLowerCase();
            let ix=0, sibs=el.parentNode.childNodes;
            for(let i=0;i<sibs.length;i++){
                let sib=sibs[i];
                if(sib===el) return getXPath(el.parentNode)+'/'+el.tagName.toLowerCase()+'['+(ix+1)+']';
                if(sib.nodeType===1&&sib.tagName===el.tagName) ix++;
            }
        }
        return getXPath(arguments[0]);
        """, el)

        elems.append({
            "tag": tag,
            "type": typ,
            "label": label,
            "name": el.get_attribute("name") or "",
            "xpath": xpath,
            "options": options,              # for <select>
            "multiple": el.get_attribute("multiple") is not None,
        })

    driver.quit()
    return elems
