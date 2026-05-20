import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from uuid import uuid4

from .schemas import DTRRequest


def extract_parameter(parameters: List[Dict[str, Any]], name: str) -> Optional[Any]:
    for param in parameters:
        if param.get('name') == name:
            return param.get('valueString') or param.get('valueCode') or param.get('valueId') or param.get('resource')
    return None


def parse_fhir_parameters(payload: Dict[str, Any]) -> DTRRequest:
    if payload.get('resourceType') != 'Parameters':
        raise ValueError('FHIR Parameters payload expected')

    parameters = payload.get('parameter', []) or []
    correlation_id = extract_parameter(parameters, 'correlationId') or payload.get('id') or str(uuid4())
    trace_id = extract_parameter(parameters, 'traceId')
    procedure_category = extract_parameter(parameters, 'procedureCategory') or 'medical'

    # Attempt to find request, patient, subscriber, or coverage identifiers
    member_id = None
    patient_id = None
    requester_id = None

    coverage_resource = extract_parameter(parameters, 'coverage')
    if isinstance(coverage_resource, dict):
        member_id = coverage_resource.get('subscriberId') or coverage_resource.get('beneficiary', {}).get('reference')
        patient_id = coverage_resource.get('beneficiary', {}).get('reference')

    patient_reference = extract_parameter(parameters, 'patient')
    if isinstance(patient_reference, dict):
        patient_id = patient_reference.get('id') or patient_reference.get('reference')

    requester_resource = extract_parameter(parameters, 'requester')
    if isinstance(requester_resource, dict):
        requester_id = requester_resource.get('id') or requester_resource.get('reference')

    request_payload = payload

    return DTRRequest(
        correlation_id=str(correlation_id),
        procedure_category=str(procedure_category),
        procedure_code=extract_parameter(parameters, 'procedureCode') or None,
        member_id=str(member_id) if member_id else None,
        patient_id=str(patient_id) if patient_id else None,
        requester_id=str(requester_id) if requester_id else None,
        trace_id=str(trace_id) if trace_id else None,
        request_payload=request_payload,
    )


def build_questionnaire_resource(vendor: str) -> Dict[str, Any]:
    questionnaire_id = str(uuid4())
    return {
        'resourceType': 'Questionnaire',
        'id': questionnaire_id,
        'meta': {
            'profile': ['http://hl7.org/fhir/uv/sdc/StructureDefinition/sdc-questionnaire-adapt']
        },
        'text': {
            'status': 'generated',
            'div': '<div xmlns="http://www.w3.org/1999/xhtml">Guideline selection adaptive questionnaire</div>'
        },
        'extension': [
            {
                'url': 'http://hl7.org/fhir/uv/sdc/StructureDefinition/sdc-questionnaire-questionnaireAdaptive',
                'valueUrl': 'true'
            }
        ],
        'name': 'GuidelineSelectionAdaptiveQuestionnaire',
        'title': 'Adaptive Guideline Selection Template',
        'status': 'active',
        'date': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'publisher': 'Python DTR Gateway',
        'contact': [{'name': vendor}],
        'item': [
            {
                'linkId': 'questionnaire-selection',
                'text': 'Select the guideline path',
                'type': 'choice',
                'answerOption': [
                    {'valueString': f'{vendor} recommendation 1'},
                    {'valueString': f'{vendor} recommendation 2'}
                ]
            }
        ]
    }


def build_questionnaire_response(questionnaire: Dict[str, Any]) -> Dict[str, Any]:
    return {
        'resourceType': 'QuestionnaireResponse',
        'id': 'InitialQuestionnaireResponse',
        'meta': {
            'profile': ['http://hl7.org/fhir/uv/sdc/StructureDefinition/sdc-questionnaireresponse-adapt']
        },
        'status': 'generated',
        'contained': [questionnaire],
        'questionnaire': f'#{questionnaire["id"]}',
        'item': [
            {
                'linkId': questionnaire['item'][0]['linkId'],
                'text': questionnaire['item'][0]['text'],
                'answer': [{'valueString': 'Selected'}],
            }
        ]
    }


def build_package_bundle(vendor_response: Dict[str, Any]) -> Dict[str, Any]:
    questionnaire = build_questionnaire_resource(vendor_response.get('vendor', 'Unknown'))
    questionnaire_response = build_questionnaire_response(questionnaire)
    return {
        'resourceType': 'Bundle',
        'id': str(uuid4()),
        'meta': {
            'profile': ['http://hl7.org/fhir/us/davinci-dtr/StructureDefinition/DTR-QPackageBundle']
        },
        'type': 'collection',
        'timestamp': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'entry': [
            {
                'fullUrl': f'http://example.org/fhir/Questionnaire/{questionnaire["id"]}',
                'resource': questionnaire
            },
            {
                'fullUrl': f'http://example.org/fhir/QuestionnaireResponse/{questionnaire_response["id"]}',
                'resource': questionnaire_response
            }
        ]
    }


def build_fhir_parameters_response(correlation_id: str, trace_id: str, vendor_response: Dict[str, Any]) -> Dict[str, Any]:
    package_bundle = build_package_bundle(vendor_response)
    return {
        'resourceType': 'Parameters',
        'id': str(uuid4()),
        'meta': {
            'profile': ['http://hl7.org/fhir/us/davinci-dtr/StructureDefinition/dtr-qpackage-output-parameters']
        },
        'parameter': [
            {
                'name': 'PackageBundle',
                'resource': package_bundle
            },
            {
                'name': 'Outcome',
                'valueString': vendor_response.get('details')
            }
        ]
    }
