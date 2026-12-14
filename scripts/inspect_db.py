import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
with open('js/data/universal-diseases.js', encoding='utf-8') as f:
    text = f.read()

ids = re.findall(r'id:\s*[\'"]([^\'"]+)[\'"]', text)
print(f"Total disease entries: {len(ids)}")

kingdoms = re.findall(r'kingdom:\s*[\'"]([^\'"]+)[\'"]', text)
print(f"Kingdoms count: crop={kingdoms.count('crop')}, livestock={kingdoms.count('livestock')}")

categories = set(re.findall(r'category:\s*[\'"]([^\'"]+)[\'"]', text))
print("Categories:", sorted(list(categories)))
