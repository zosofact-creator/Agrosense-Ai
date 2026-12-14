import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
with open('js/data/universal-diseases.js', encoding='utf-8') as f:
    text = f.read()

entries = re.findall(r'id:\s*[\'"]([^\'"]+)[\'"].*?kingdom:\s*[\'"]([^\'"]+)[\'"].*?category:\s*[\'"]([^\'"]+)[\'"].*?crop:\s*[\'"]([^\'"]+)[\'"].*?name:\s*[\'"]([^\'"]+)[\'"]', text, re.DOTALL)

print(f"Found {len(entries)} parsed entries:")
for i, e in enumerate(entries):
    print(f"{i+1}. [{e[1]}|{e[2]}] {e[3]} -> {e[4]} ({e[0]})")
