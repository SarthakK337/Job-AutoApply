import csv

def save_to_csv(items, output="form_elements.csv"):
    # Define CSV columns based on our enhanced classification
    fieldnames = [
        "Label", 
        "Type", 
        "Required", 
        "Options", 
        "XPath", 
        "Notes",
        "Input Name",
        "HTML Tag"
    ]
    
    with open(output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for item in items:
            # Convert boolean requirement to human-readable
            required = "Yes" if str(item.get("required", "")).lower() == "true" else "No"
            
            # Handle different option types
            options = ""
            if item.get("options"):
                if isinstance(item["options"], list):
                    options = " | ".join(item["options"])
                else:
                    options = str(item["options"])
                    
            writer.writerow({
                "Label": item.get("label", ""),
                "Type": item.get("type", ""),
                "Required": required,
                "Options": options,
                "XPath": item.get("xpath", ""),
                "Notes": item.get("notes", ""),
                "Input Name": item.get("name", ""),
                "HTML Tag": item.get("tag", "")
            })