import os
import glob
import re

project_dir = r'c:\Users\bichu\Downloads\agrosense-ai'
pages_dir = os.path.join(project_dir, 'pages')

html_files = [os.path.join(project_dir, 'index.html'), os.path.join(project_dir, 'offline.html')] + sorted(glob.glob(os.path.join(pages_dir, '*.html')))

report_file = os.path.join(project_dir, 'tools', 'html_audit_report.txt')

with open(report_file, 'w', encoding='utf-8') as out:
    out.write(f"Auditing {len(html_files)} HTML files...\n\n")

    for hf in html_files:
        rel = os.path.relpath(hf, project_dir)
        with open(hf, 'r', encoding='utf-8') as fp:
            content = fp.read()
        
        module_scripts = re.findall(r'<script[^>]+type=[\'\"]module[\'\"][^>]+src=[\'\"]([^\'\"]+)[\'\"]', content)
        inline_module_scripts = re.findall(r'<script[^>]+type=[\'\"]module[\'\"][^>]*>(.*?)</script>', content, re.DOTALL)
        regular_scripts = re.findall(r'<script(?![^>]*type=[\'\"]module[\'\"])[^>]+src=[\'\"]([^\'\"]+)[\'\"]', content)
        
        has_bottom_nav = 'id="bottomNav"' in content or 'class="bottom-nav"' in content
        has_btn_back = 'id="btnBack"' in content
        has_page_title = 'id="pageTitle"' in content
        has_btn_notif = 'id="btnNotifications"' in content

        out.write(f"=== {rel} ===\n")
        out.write(f"  Module SRC: {module_scripts}\n")
        out.write(f"  Regular SRC: {regular_scripts}\n")
        out.write(f"  Inline Module Scripts count: {len(inline_module_scripts)}\n")
        out.write(f"  Header elements: btnBack={has_btn_back}, pageTitle={has_page_title}, btnNotifications={has_btn_notif}\n")
        out.write(f"  Bottom Nav present: {has_bottom_nav}\n")
        
        # Check inline module script for errors or missing imports
        for idx, scr in enumerate(inline_module_scripts, 1):
            imports = re.findall(r'import\s+.*?from\s+[\'\"]([^\'\"]+)[\'\"]', scr)
            for imp in imports:
                rel_dir = os.path.dirname(hf)
                target = os.path.normpath(os.path.join(rel_dir, imp))
                if not os.path.exists(target):
                    out.write(f"  BROKEN IMPORT in inline script #{idx}: '{imp}' -> target not found: {target}\n")
            
            # Check for getElementById references in inline script
            get_ids = re.findall(r'document\.getElementById\([\'\"]([^\'\"]+)[\'\"]\)', scr)
            for gid in get_ids:
                if f'id="{gid}"' not in content and f"id='{gid}'" not in content:
                    out.write(f"  MISSING ID IN HTML for getElementById('{gid}') in inline script #{idx}\n")
        
        out.write("\n")

print("HTML Audit complete.")
