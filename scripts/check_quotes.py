import sys
sys.stdout.reconfigure(encoding='utf-8')

with open("js/data/universal-diseases.js", "r", encoding="utf-8") as f:
    lines = f.readlines()

for idx, line in enumerate(lines):
    line_s = line.strip()
    # Check if a single-quoted property value has unescaped internal single quotes
    if line_s.endswith("',") or line_s.endswith("'"):
        # find property name
        if ":" in line_s:
            val_part = line_s.split(":", 1)[1].strip()
            if val_part.startswith("'"):
                # count unescaped single quotes
                inner = val_part[1:]
                if inner.endswith("',"):
                    inner = inner[:-2]
                elif inner.endswith("'"):
                    inner = inner[:-1]
                inner_unescaped = inner.replace("\\'", "")
                if "'" in inner_unescaped:
                    print(f"Unescaped quote at Line {idx+1}: {line_s}")
