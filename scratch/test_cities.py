import json
from app import app

with app.test_client() as client:
    response = client.get('/api/cities')
    print('Status:', response.status_code)
    print('JSON:', response.get_json())
