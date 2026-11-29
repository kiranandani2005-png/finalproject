import requests

base = 'http://localhost:5000'

# Test static pages
pages = ['/login-farmer.html', '/register.html', '/dashboard-farmer.html']
with open('e:/Major/smart-agriculture/backend/test_result.txt', 'w') as f:
    for p in pages:
        try:
            r = requests.get(base + p, timeout=10)
            f.write(f"{p} -> {r.status_code} size={len(r.content)}\n")
        except Exception as e:
            f.write(f"{p} -> ERROR: {str(e)[:60]}\n")

    # Register + login test
    body = {'role': 'farmer', 'name': 'T', 'email': 't@x.com',
            'phone': '9876543210', 'password': 'pass123', 'location': 'v'}
    try:
        r = requests.post(base + '/api/register', json=body, timeout=10)
        f.write(f"\nREGISTER /api/register -> {r.status_code} {r.json()}\n")
    except Exception as e:
        f.write(f"\nREGISTER -> ERROR: {str(e)[:60]}\n")

    body = {'role': 'farmer', 'email': 't@x.com', 'password': 'pass123'}
    try:
        r = requests.post(base + '/api/login', json=body, timeout=10)
        d = r.json()
        f.write(f"LOGIN /api/login -> {r.status_code} token={bool(d.get('token'))}\n")
        token = d.get('token', '')
        if token:
            h = {'Authorization': 'Bearer ' + token}
            r2 = requests.get(base + '/api/me', headers=h, timeout=10)
            f.write(f"/api/me -> {r2.status_code} {r2.json()}\n")
            r3 = requests.get(base + '/api/farmer/disease/status', headers=h, timeout=10)
            f.write(f"/api/farmer/disease/status -> {r3.status_code} {r3.text[:200]}\n")
    except Exception as e:
        f.write(f"LOGIN -> ERROR: {str(e)[:60]}\n")

print("Done - check test_result.txt")