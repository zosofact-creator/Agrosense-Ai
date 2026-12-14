import os
import glob
import re

project_dir = r'c:\Users\bichu\Downloads\agrosense-ai'
js_files = glob.glob(os.path.join(project_dir, '**', '*.js'), recursive=True)

report_file = os.path.join(project_dir, 'tools', 'strict_js_report.txt')

def check_file(filepath):
    rel = os.path.relpath(filepath, project_dir)
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    issues = []
    
    # We maintain a stack of dicts for object literals: stack = [{ 'keys': {key: line_no} }, ...]
    stack = []
    
    for line_idx, line in enumerate(lines, 1):
        # Strip comments
        line_clean = re.sub(r'//.*$', '', line)
        line_clean = re.sub(r'/\*.*?\*/', '', line_clean)
        
        for char_idx, ch in enumerate(line_clean):
            if ch == '{':
                stack.append({})
            elif ch == '}':
                if stack:
                    stack.pop()
            
        # Check if line contains a key definition: key: value or 'key': value or "key": value
        m = re.search(r'^\s*([\'\"]?[\w\-]+[\'\"]?)\s*:\s*', line_clean)
        if m and stack:
            k = m.group(1).strip('\'\"')
            current_obj = stack[-1]
            if k in current_obj:
                issues.append(f"  Line {line_idx}: Duplicate key '{k}' (previously declared on Line {current_obj[k]})")
            else:
                current_obj[k] = line_idx

    return rel, issues

with open(report_file, 'w', encoding='utf-8') as out:
    out.write("=== STRICT JS OBJECT DUPLICATE KEY REPORT ===\n\n")
    total_issues = 0
    for js_file in sorted(js_files):
        rel, issues = check_file(js_file)
        if issues:
            total_issues += len(issues)
            out.write(f"File: {rel}\n")
            for iss in issues:
                out.write(f"{iss}\n")
            out.write("\n")

    out.write(f"\nTotal Real Duplicate Key Errors Found: {total_issues}\n")

print("Strict JS check complete.")
