from .schemas import DTRRequest


SAMPLE_MEDICAL_REQUEST = {
    'correlation_id': 'corr-123',
    'procedure_category': 'medical',
    'procedure_code': '99213',
    'member_id': 'M-1000',
    'patient_id': 'P-1000',
    'requester_id': 'R-1000',
    'request_payload': {
        'requestType': 'DTR',
        'patient': {'id': 'P-1000'},
        'procedure': {'code': '99213', 'category': 'medical'},
    },
}

SAMPLE_GENETIC_REQUEST = {
    'correlation_id': 'corr-456',
    'procedure_category': 'genetic',
    'procedure_code': '81000',
    'member_id': 'M-2000',
    'patient_id': 'P-2000',
    'requester_id': 'R-2000',
}

SAMPLE_IMAGING_REQUEST = {
    'correlation_id': 'corr-789',
    'procedure_category': 'imaging',
    'procedure_code': '71020',
    'member_id': 'M-3000',
    'patient_id': 'P-3000',
    'requester_id': 'R-3000',
}


def show_sample_requests():
    for name, payload in [
        ('medical', SAMPLE_MEDICAL_REQUEST),
        ('genetic', SAMPLE_GENETIC_REQUEST),
        ('imaging', SAMPLE_IMAGING_REQUEST),
    ]:
        request = DTRRequest.parse_obj(payload)
        print(f'--- {name.upper()} REQUEST ---')
        print(request.json(indent=2))
        print()


if __name__ == '__main__':
    show_sample_requests()
