import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
with open('js/data/universal-diseases.js', encoding='utf-8') as f:
    text = f.read()

ids = re.findall(r'id:\s*[\'"]([^\'"]+)[\'"]', text)
print("All 102 IDs in universal-diseases.js:")
for i, d_id in enumerate(ids):
    print(f"{i+1:3d}. {d_id}")
