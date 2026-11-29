import os
import re

print("--- SCANNING FOR WHATSAPP, PHONES, AND CONTACT CONFIGS ---")
for root, dirs, files in os.walk('.'):
    if any(ign in root for ign in ['.git', '__pycache__', 'disease/models', 'uploads']):
        continue
    for f in files:
        if f.endswith(('.html', '.js', '.py', '.json', '.env', '.example', '.md')):
            p = os.path.join(root, f)
            try:
                with open(p, 'r', encoding='utf-8', errors='ignore') as fp:
                    content = fp.read()
            except Exception:
                continue
            
            wa = re.findall(r'(?:wa\.me|whatsapp|api\.whatsapp\.com)[^\s"\'<>]*', content, re.IGNORECASE)
            if wa or 'whatsapp' in content.lower():
                print(f"File: {p} => WA matches: {wa} | contains 'whatsapp': {'whatsapp' in content.lower()}")
            
            # Check for phone numbers
            phones = re.findall(r'(?:\+91[\-\s]?)?[6-9]\d{9}', content)
            if phones and ('contact' in p.lower() or 'config' in p.lower() or 'legal' in p.lower() or '.env' in p.lower()):
                print(f"File: {p} => Phones: {set(phones[:5])}")
