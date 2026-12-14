import sys
sys.stdout.reconfigure(encoding='utf-8')
import re

with open('js/data/universal-diseases.js', 'r', encoding='utf-8') as f:
    text = f.read()

# In wheat_yellow_rust:
start_wyr = text.find("wheat_yellow_rust: {")
end_wyr = text.find("wheat_brown_rust: {")
wyr_chunk = text[start_wyr:end_wyr]

print("Does 'खुरपका' exist in wheat_yellow_rust chunk?", 'खुरपका' in wyr_chunk)
print("Does 'खुर' exist in wheat_yellow_rust chunk?", 'खुर' in wyr_chunk)

lines = text.split('\n')
for i, line in enumerate(lines):
    if 'खुरपका' in line:
        print(f"Line {i+1}: {line}")
