from fastapi.testclient import TestClient
from python_dtr_gateway.app import app

client = TestClient(app)

print('POST /dtr correct body auth')
response = client.post(
    '/dtr',
    json={
        'correlation_id': 'corr-1',
        'procedure_category': 'medical',
        'procedure_code': '99213',
        'member_id': 'M-1000',
        'patient_id': 'P-1000',
        'requester_id': 'R-1000',
    },
    headers={'Authorization': 'Bearer token'},
)
print(response.status_code, response.text)

print('GET /dtr')
response = client.get('/dtr')
print(response.status_code, response.text)

print('POST /wrong')
response = client.post('/wrong', json={})
print(response.status_code, response.text)
