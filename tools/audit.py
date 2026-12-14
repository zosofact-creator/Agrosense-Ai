import os
import glob
import re

project_dir = r'c:\Users\bichu\Downloads\agrosense-ai'
report_file = r'c:\Users\bichu\Downloads\agrosense-ai\tools\audit_report.txt'

with open(report_file, 'w', encoding='utf-8') as rep:
    rep.write('=== AGROSENSE AI CODEBASE AUDIT REPORT ===\n\n')

    # 1. Check all HTML broken script tags, css links, and a hrefs
    rep.write('--- 1. HTML BROKEN REFERENCES ---\n')
    html_files = glob.glob(os.path.join(project_dir, '**', '*.html'), recursive=True)
    for hf in html_files:
        rel_h = os.path.relpath(hf, project_dir)
        with open(hf, 'r', encoding='utf-8') as fp:
            content = fp.read()
        rel_dir = os.path.dirname(hf)
        
        scripts = re.findall(r'<script[^>]+src=[\'\"]([^\'\"]+)[\'\"]', content)
        links = re.findall(r'<link[^>]+href=[\'\"]([^\'\"]+)[\'\"]', content)
        a_hrefs = re.findall(r'<a[^>]+href=[\'\"]([^\'\"]+)[\'\"]', content)
        
        for s in scripts:
            if s.startswith('http://') or s.startswith('https://') or s.startswith('//'): continue
            target = os.path.normpath(os.path.join(rel_dir, s.split('?')[0].split('#')[0]))
            if not os.path.exists(target):
                rep.write(f'BROKEN SCRIPT in {rel_h}: src="{s}" (target: {target})\n')
                
        for l in links:
            if l.startswith('http://') or l.startswith('https://') or l.startswith('//') or l.startswith('data:'): continue
            target = os.path.normpath(os.path.join(rel_dir, l.split('?')[0].split('#')[0]))
            if not os.path.exists(target):
                rep.write(f'BROKEN LINK in {rel_h}: href="{l}" (target: {target})\n')

        for a in a_hrefs:
            if a.startswith('http://') or a.startswith('https://') or a.startswith('#') or a.startswith('javascript:') or a.startswith('tel:') or a.startswith('mailto:'): continue
            target = os.path.normpath(os.path.join(rel_dir, a.split('?')[0].split('#')[0]))
            if not os.path.exists(target):
                rep.write(f'BROKEN A HREF in {rel_h}: href="{a}" (target: {target})\n')

    # 2. Check JS duplicate keys in object definitions
    rep.write('\n--- 2. JS DUPLICATE KEYS IN OBJECTS ---\n')
    js_files = glob.glob(os.path.join(project_dir, '**', '*.js'), recursive=True)
    ignore_keys = {'http', 'https', 'headers', 'method', 'body', 'url', 'mode', 'credentials', 'cache', 'redirect', 'referrer', 'type', 'name', 'value', 'id', 'class', 'style', 'src', 'href', 'title', 'alt', 'action'}
    for f in js_files:
        rel = os.path.relpath(f, project_dir)
        with open(f, 'r', encoding='utf-8') as fp:
            lines = fp.readlines()
        keys = {}
        scope_depth = 0
        for idx, line in enumerate(lines, 1):
            m = re.search(r'^\s*([\'\"]?[\w\-]+[\'\"]?)\s*:', line)
            if m:
                k = m.group(1).strip('\'\"')
                if k in ignore_keys or k.isdigit():
                    continue
                if k in keys:
                    rep.write(f'DUPLICATE KEY in {rel} L{idx}: key="{k}" (first at L{keys[k]})\n')
                else:
                    keys[k] = idx

    # 3. Check service worker SW.js cache files list
    rep.write('\n--- 3. SERVICE WORKER CACHE LIST CHECK ---\n')
    sw_path = os.path.join(project_dir, 'sw.js')
    if os.path.exists(sw_path):
        with open(sw_path, 'r', encoding='utf-8') as fp:
            sw_content = fp.read()
        urls_match = re.search(r'(?:urlsToCache|CACHE_ASSETS|ASSETS|STATIC_ASSETS)\s*=\s*\[(.*?)\]', sw_content, re.DOTALL)
        if urls_match:
            cached_urls = re.findall(r'[\'\"]([^\'\"]+)[\'\"]', urls_match.group(1))
            for u in cached_urls:
                if u.startswith('http') or u == '/' or u == './': continue
                target = os.path.normpath(os.path.join(project_dir, u.lstrip('/')))
                if not os.path.exists(target):
                    rep.write(f'SW CACHE MISSING FILE: "{u}" (target: {target})\n')

print('Audit report generated.')
