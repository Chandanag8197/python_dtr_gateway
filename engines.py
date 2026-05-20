from typing import Dict, Any


def mcg_engine(request_body: Dict[str, Any]) -> Dict[str, Any]:
    return {
        'vendor': 'MCG',
        'vendor_response_id': 'mcg-001',
        'decision': 'complete',
        'details': 'Medical guideline completed successfully.',
        'questionnaire_response': {
            'resourceType': 'QuestionnaireResponse',
            'status': 'completed',
            'item': [
                {'linkId': 'recommendation', 'text': 'Proceed to PAS', 'answer': [{'valueString': 'Proceed'}]}
            ]
        }
    }


def carelon_engine(request_body: Dict[str, Any]) -> Dict[str, Any]:
    return {
        'vendor': 'Carelon',
        'vendor_response_id': 'carelon-001',
        'decision': 'more_info_needed',
        'details': 'Genetic review requires additional family history information.',
        'questionnaire_response': {
            'resourceType': 'QuestionnaireResponse',
            'status': 'in-progress',
            'item': [
                {'linkId': 'familyHistory', 'text': 'Additional family history needed', 'answer': [{'valueString': 'Requested'}]}
            ]
        }
    }


def evicore_engine(request_body: Dict[str, Any]) -> Dict[str, Any]:
    return {
        'vendor': 'Evicore',
        'vendor_response_id': 'evicore-001',
        'decision': 'no_documentation_required',
        'details': 'Imaging request does not require additional documentation.',
        'questionnaire_response': {
            'resourceType': 'QuestionnaireResponse',
            'status': 'completed',
            'item': [
                {'linkId': 'imagingGuidance', 'text': 'Proceed with imaging study', 'answer': [{'valueString': 'Approved'}]}
            ]
        }
    }
