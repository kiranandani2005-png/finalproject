import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'smart-agriculture/backend')

from app import app
from auth import create_session

client = app.test_client()
farmer_token = create_session({'id': 3, 'name': 'Verify Farmer', 'role': 'farmer', 'location': 'Dharwad'})

res = client.get('/api/farmer/mandi/dynamic-lookup?q=Alphonso%20Mango&mandi=Bagalkote%20APMC%20Yard', headers={'Authorization': f'Bearer {farmer_token}'})
print("Status code:", res.status_code)
print("Response JSON:", res.get_json())
