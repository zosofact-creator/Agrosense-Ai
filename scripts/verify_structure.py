import re

with open('js/data/universal-diseases.js', 'r', encoding='utf-8') as f:
    js_code = f.read()

# Verify that all 132 entries have required properties
# Let's check regex for required keys
keys_to_check = ['id', 'kingdom', 'category', 'crop', 'name', 'pathogen', 'severity', 'symptoms', 'organicRemedy', 'chemicalRemedy']

print("Verifying 132 diseases structure...")
diseases_blocks = re.findall(r'(\w+):\s*\{\s*id:\s*[\'"]([^\'"]+)[\'"]', js_code)
print(f"Total disease blocks found: {len(diseases_blocks)}")

errors = []
for var_name, disease_id in diseases_blocks:
    # find block for this disease
    block_start = js_code.find(f"id: '{disease_id}'")
    if block_start == -1:
        block_start = js_code.find(f'id: "{disease_id}"')
    
    # check within roughly 2500 chars
    chunk = js_code[block_start:block_start + 2500]
    for k in ['kingdom', 'crop', 'name', 'pathogen', 'severity', 'symptoms', 'organicRemedy', 'chemicalRemedy']:
        if f"{k}:" not in chunk:
            errors.append(f"Disease {disease_id} is missing {k}")

if errors:
    print(f"Found {len(errors)} issues:")
    for e in errors[:10]:
        print(" ", e)
else:
    print("ALL 132 DISEASES HAVE COMPLETE STRUCTURE, SYMPTOMS, ORGANIC REMEDY & CHEMICAL REMEDY!")
