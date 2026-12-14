import sys
sys.stdout.reconfigure(encoding='utf-8')

with open("js/data/universal-diseases.js", "r", encoding="utf-8") as f:
    lines = f.readlines()

for idx, line in enumerate(lines):
    # Check for unescaped apostrophe in strings like Pierce's or Johne's or Farmer's
    line_clean = line.strip()
    if any(word in line_clean for word in ["'s", "'t", "'d", "'ll"]):
        # Check if line has odd number of single quotes
        # ignore escaped quotes \'
        unescaped = line_clean.replace("\\'", "")
        if unescaped.count("'") % 2 != 0:
            print(f"Line {idx+1}: {line_clean}")
