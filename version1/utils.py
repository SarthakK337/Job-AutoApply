import csv

def save_to_csv(items, output="form_elements.csv"):
    keys = ["Input label", "type of input", "options provided", "xpath"]
    with open(output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        for it in items:
            writer.writerow({
                "Input label": it.get("Input label",""),
                "type of input": it.get("type of input",""),
                "options provided": ";".join(it.get("options provided",[])),
                "xpath": it.get("xpath","")
            })