import re

with open('js/data/universal-diseases.js', 'r', encoding='utf-8') as f:
    content = f.read()

import json

# Extract categories
categories = re.findall(r'category:\s*[\'"]([^\'"]+)[\'"]', content)
from collections import Counter
cat_counts = Counter(categories)
print("Categories in UNIVERSAL_DISEASES:")
for cat, count in cat_counts.most_common():
    print(f"  {cat}: {count}")

kingdoms = Counter(re.findall(r'kingdom:\s*[\'"]([^\'"]+)[\'"]', content))
print("\nKingdoms in UNIVERSAL_DISEASES:")
for k, count in kingdoms.most_common():
    print(f"  {k}: {count}")
