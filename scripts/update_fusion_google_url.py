import sys

path = 'smart-agriculture/backend/disease/fusion.py'
with open(path, 'r', encoding='utf-8') as f:
    c = f.read()

target = '''    # Direct Google Search query link for authentic agricultural cross-verification
    google_q = f"{final_crop} {final_cond} {sci_name if sci_name != 'N/A' else ''} plant disease symptoms treatment"
    google_verify_url = f"https://www.google.com/search?q={urllib.parse.quote(google_q.strip())}"'''

replacement = '''    # Direct Google Search query link for authentic agricultural cross-verification
    clean_sci = sci_name if (sci_name and sci_name not in ("N/A", "Pathogen / Plant Specimen")) else ""
    google_q = f"{final_crop} {final_cond} {clean_sci} plant disease symptoms treatment ICAR".replace("  ", " ").strip()
    google_verify_url = f"https://www.google.com/search?q={urllib.parse.quote(google_q)}"'''

c_norm = c.replace('\r\n', '\n')
target_norm = target.replace('\r\n', '\n')
replacement_norm = replacement.replace('\r\n', '\n')

if target_norm in c_norm:
    c_norm = c_norm.replace(target_norm, replacement_norm, 1)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(c_norm)
    print('SUCCESS: Updated google_verify_url in fusion.py')
else:
    print('FAILED: target not matched')
    sys.exit(1)
