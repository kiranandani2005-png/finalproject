import sys
sys.stdout.reconfigure(encoding='utf-8')
with open('smart-agriculture/backend/mandi_sync.py', encoding='utf-8') as f:
    lines = f.readlines()

for j in range(1430, min(len(lines), 1490)):
    print(f"{j+1}: {lines[j].rstrip()}")
