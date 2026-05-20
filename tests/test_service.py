from fastapi.testclient import TestClient

from python_dtr_gateway.app import app

client = TestClient(app)


def test_medical_routing():
    payload = {
        'correlation_id': 'corr-1',
        'procedure_category': 'medical',
        'procedure_code': '99213',
        'member_id': 'member-1',
        'patient_id': 'patient-1',
        'requester_id': 'requester-1',
    }
    response = client.post('/dtr', json=payload, headers={'Authorization': 'Bearer test-token'})
    assert response.status_code == 200
    body = response.json()
    assert body['routingEngine'] == 'MCG'
    assert body['outcomeStatus'] == 'complete'
    assert body['correlationId'] == 'corr-1'


def test_genetic_routing():
    payload = {
        'correlation_id': 'corr-2',
        'procedure_category': 'genetic',
        'procedure_code': '81000',
    }
    response = client.post('/dtr', json=payload, headers={'Authorization': 'Bearer test-token'})
    assert response.status_code == 200
    assert response.json()['routingEngine'] == 'Carelon'
    assert response.json()['outcomeStatus'] == 'more_info_needed'


def test_imaging_routing():
    payload = {
        'correlation_id': 'corr-3',
        'procedure_category': 'imaging',
        'procedure_code': '71020',
    }
    response = client.post('/dtr', json=payload, headers={'Authorization': 'Bearer test-token'})
    assert response.status_code == 200
    assert response.json()['routingEngine'] == 'Evicore'
    assert response.json()['outcomeStatus'] == 'no_documentation_required'


def test_missing_auth_returns_401():
    payload = {
        'correlation_id': 'corr-4',
        'procedure_category': 'medical',
    }
    response = client.post('/dtr', json=payload)
    assert response.status_code == 401


def test_invalid_body_returns_422():
    response = client.post('/dtr', json={'procedure_category': 'medical'}, headers={'Authorization': 'Bearer token'})
    assert response.status_code == 422


def test_fhir_parameters_request():
    payload = {
        'resourceType': 'Parameters',
        'id': 'test-params',
        'meta': {
            'profile': ['http://hl7.org/fhir/us/davinci-dtr/StructureDefinition/dtr-qpackage-input-parameters']
        },
        'parameter': [
            {
                'name': 'coverage',
                'resource': {
                    'resourceType': 'Coverage',
                    'subscriberId': '12345',
                    'beneficiary': {'reference': 'Patient/934685d9-376d-4330-80ae-b5ac03075359'}
                }
            },
            {'name': 'procedureCategory', 'valueString': 'genetic'},
            {'name': 'procedureCode', 'valueString': '81000'}
        ]
    }

    response = client.post('/dtr', json=payload, headers={'Authorization': 'Bearer token'})
    assert response.status_code == 200
    body = response.json()
    assert body['routingEngine'] == 'Carelon'
    assert body['fhirResponse'] is not None
    assert body['fhirResponse']['resourceType'] == 'Parameters'
    assert any(param['name'] == 'PackageBundle' for param in body['fhirResponse']['parameter'])
