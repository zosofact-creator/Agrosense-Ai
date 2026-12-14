import os

path = os.path.join("js", "data", "universal-diseases.js")
if os.path.exists(path):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    total = text.count("kingdom:")
    crops = text.count("kingdom: 'crop'") + text.count('kingdom: "crop"')
    livestock = text.count("kingdom: 'livestock'") + text.count('kingdom: "livestock"')
    print(f"Total diseases in universal-diseases.js: {total} (Crops: {crops}, Livestock: {livestock})")
else:
    print("File not found")
