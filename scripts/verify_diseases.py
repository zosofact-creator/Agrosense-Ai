import re

with open('js/data/universal-diseases.js', 'r', encoding='utf-8') as f:
    content = f.read()

ids = re.findall(r'id:\s*[\'"]([^\'"]+)[\'"]', content)
print('Total disease IDs found:', len(ids))
crops = re.findall(r'kingdom:\s*[\'"]crop[\'"]', content)
livestock = re.findall(r'kingdom:\s*[\'"]livestock[\'"]', content)
print('Crops (Plant):', len(crops), '| Livestock (Animal):', len(livestock), '| Total:', len(crops) + len(livestock))
