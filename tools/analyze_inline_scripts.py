import os
import glob
import re
import shutil
import subprocess

project_dir = r'c:\Users\bichu\Downloads\agrosense-ai'
pages_dir = os.path.join(project_dir, 'pages')

html_files = [os.path.join(project_dir, 'index.html'), os.path.join(project_dir, 'offline.html')] + sorted(glob.glob(os.path.join(pages_dir, '*.html')))

report_file = os.path.join(project_dir, 'tools', 'inline_script_analysis.txt')

node_path = shutil.which('node')

with open(report_file, 'w', encoding='utf-8') as out:
    out.write("=== INLINE SCRIPT ANALYSIS REPORT ===\n\n")

    for hf in html_files:
        rel = os.path.relpath(hf, project_dir)
        with open(hf, 'r', encoding='utf-8') as fp:
            content = fp.read()
        
        scripts = re.findall(r'<script(?:\s+[^>]*)?>(.*?)</script>', content, re.DOTALL)
        
        out.write(f"File: {rel} (Found {len(scripts)} script block(s))\n")
        
        for idx, scr in enumerate(scripts, 1):
            if not scr.strip(): continue
            
            if node_path:
                tmp_js = os.path.join(project_dir, 'tools', '_tmp_check.js')
                with open(tmp_js, 'w', encoding='utf-8') as tf:
                    tf.write(scr)
                
                proc = subprocess.run([node_path, '--check', tmp_js], capture_output=True, text=True)
                if proc.returncode != 0:
                    out.write(f"  [SYNTAX ERROR in Script #{idx}]:\n  {proc.stderr.strip()}\n")
                else:
                    out.write(f"  [Script #{idx} Syntax OK]\n")
                
                if os.path.exists(tmp_js):
                    os.remove(tmp_js)
            else:
                out.write(f"  [Script #{idx} - Node.js unavailable for syntax check]\n")
                
            nav_matches = re.findall(r'navigateTo\([\'\"]([^\'\"]+)[\'\"]\)', scr)
            loc_matches = re.findall(r'window\.location\.(?:href|replace)\s*=\s*[\'\"]([^\'\"]+)[\'\"]', scr)
            if nav_matches:
                out.write(f"    navigateTo targets: {set(nav_matches)}\n")
            if loc_matches:
                out.write(f"    location redirect targets: {set(loc_matches)}\n")

        out.write("\n")

print("Inline script analysis complete.")
