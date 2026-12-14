import re

with open('js/data/universal-diseases.js', 'r', encoding='utf-8') as f:
    content = f.read()

pathogens = re.findall(r'pathogen:\s*[\'"]([^\'"]+)[\'"]', content)
print(f"Total pathogens: {len(pathogens)}")
types = {'fungal': 0, 'bacterial': 0, 'viral': 0, 'pest': 0, 'parasitic': 0, 'metabolic': 0, 'other': 0}
for p in pathogens:
    p_lower = p.lower()
    if 'fung' in p_lower or 'कवक' in p_lower or 'फफूंद' in p_lower:
        types['fungal'] += 1
    elif 'bacter' in p_lower or 'जीवाणु' in p_lower or 'बैक्टीरिया' in p_lower:
        types['bacterial'] += 1
    elif 'vir' in p_lower or 'विषाणु' in p_lower or 'वायरस' in p_lower:
        types['viral'] += 1
    elif 'कीट' in p_lower or 'pest' in p_lower or 'worm' in p_lower or 'borer' in p_lower or 'insect' in p_lower or 'larva' in p_lower:
        types['pest'] += 1
    elif 'parasit' in p_lower or 'परजीवी' in p_lower or 'protozoa' in p_lower or 'mite' in p_lower or 'चिचड़ी' in p_lower or 'fluke' in p_lower or 'tick' in p_lower or 'worm' in p_lower or 'हेल्मिंथ' in p_lower:
        types['parasitic'] += 1
    elif 'metabolic' in p_lower or 'उपापचयी' in p_lower or 'calcium' in p_lower or 'कमी' in p_lower or 'deficiency' in p_lower:
        types['metabolic'] += 1
    else:
        types['other'] += 1

print("Pathogen classifications:", types)
