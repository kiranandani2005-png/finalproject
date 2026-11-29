import glob, subprocess, sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

js_files = glob.glob(r'e:/Major/smart-agriculture/js/*.js')
errors = 0
for f in js_files:
    res = subprocess.run(['node', '-c', f], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if res.returncode != 0:
        print("ERROR in", f, res.stderr)
        errors += 1

print(f"Tested {len(js_files)} JS files, {errors} errors.")
assert errors == 0
