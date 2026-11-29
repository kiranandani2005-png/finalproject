import sys
sys.path.insert(0, 'backend')
from app import app
from auth import create_session
from database import get_conn

client = app.test_client()
conn = get_conn()
user = dict(conn.execute("SELECT * FROM users WHERE role='farmer' LIMIT 1").fetchone())
conn.close()
token = create_session(user)

res = client.get('/api/farmer/cropmatch/options', headers={'Authorization': f'Bearer {token}'})
print('Status:', res.status_code)
data = res.get_json()
print('crops_covered:', data.get('crops_covered'))
print('seasons:', data.get('seasons'))
