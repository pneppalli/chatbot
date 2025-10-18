from fastapi.testclient import TestClient
from app import app

client = TestClient(app)
resp = client.post('/chat', json={'message': 'Hello from TestClient', 'use_basic': False})
print('STATUS', resp.status_code)
print(resp.json())
