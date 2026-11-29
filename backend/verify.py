import requests, json, sys

base = 'http://localhost:5000'
results = []

# Test static pages
pages = ['/login-farmer.html', '/login-officer.html', '/login-admin.html',
         '/register.html', '/dashboard-farmer.html', '/dashboard-officer.html',
         '/dashboard-admin.html',
         '/js/api.js', '/js/auth.js', '/js/dashboard-farmer.js',
         '/js/dashboard-officer.js', '/js/dashboard-admin.js', '/js/disease.js',
         '/css/style.css', '/css/farmer.css']

for p in pages:
    try:
        r = requests.get(base + p, timeout=5)
        ok = "OK" if r.status_code == 200 else "FAIL"
        results.append(f"{ok} {p:30s} {r.status_code} size={len(r.content)}")
    except Exception as e:
        results.append(f"ERR {p} {str(e)[:50]}")

# Register + login + test authenticated API
try:
    body = {'role': 'farmer', 'name': 'Verify Farmer', 'email': 'verify@x.com',
            'phone': '9876543210', 'password': 'pass123', 'location': 'Village'}
    r = requests.post(base + '/api/register', json=body, timeout=10)
    results.append(f"REGISTER: {r.status_code} {r.json().get('message', '')}")
except Exception as e:
    results.append(f"REGISTER ERROR: {str(e)[:60]}")

try:
    body = {'role': 'farmer', 'email': 'verify@x.com', 'password': 'pass123'}
    r = requests.post(base + '/api/login', json=body, timeout=10)
    d = r.json()
    token = d.get('token', '')
    results.append(f"LOGIN: {r.status_code} token={bool(token)} token_type={d.get('token_type','')}")
    if token:
        headers = {'Authorization': 'Bearer ' + token}
        r2 = requests.get(base + '/api/me', headers=headers, timeout=5)
        results.append(f"/api/me: {r2.status_code} {r2.json().get('user', {}).get('role', 'N/A')}")
        r3 = requests.get(base + '/api/farmer/announcements', headers=headers, timeout=5)
        results.append(f"/api/farmer/announcements: {r3.status_code} size={len(r3.content)}")
        r4 = requests.get(base + '/api/farmer/summary', headers=headers, timeout=5)
        results.append(f"/api/farmer/summary: {r4.status_code} {r4.text[:150]}")
        r5 = requests.get(base + '/api/farmer/disease/status', headers=headers, timeout=5)
        results.append(f"/api/farmer/disease/status: {r5.status_code} {r5.text[:200]}")
except Exception as e:
    results.append(f"LOGIN ERROR: {str(e)[:80]}")

# Print all results
for r in results:
    print(r)
print(f"\nTotal checks: {len(results)}")