import os
import re
import glob

print("=== INLINE GRID & FIXED WIDTH AUDIT ACROSS JS & HTML ===")

for path in sorted(glob.glob('js/*.js') + glob.glob('*.html')):
    with open(path, 'r', encoding='utf-8', errors='ignore') as fp:
        txt = fp.read()
    
    # Check for inline grid-template-columns with multi columns
    grids = re.findall(r'grid-template-columns\s*:\s*([^;\"\'<>]+)', txt)
    multi_grids = [g.strip() for g in grids if '1fr 1fr' in g or 'px' in g or 'repeat(' in g]
    if multi_grids:
        print(f"\nFile: {path}")
        for mg in set(multi_grids[:6]):
            print(f"  -> grid-template-columns: {mg}")
