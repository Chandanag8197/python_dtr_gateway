from typing import Dict, Any

from .schemas import OutcomeStatus


def normalize_vendor_response(correlation_id: str, trace_id: str, vendor_response: Dict[str, Any]) -> Dict[str, Any]:
    outcome = vendor_response.get('decision')
    if outcome not in {status.value for status in OutcomeStatus}:
        outcome = OutcomeStatus.more_info_needed.value

    return {
        'correlationId': correlation_id,
        'traceId': trace_id,
        'routingEngine': vendor_response.get('vendor'),
        'outcomeStatus': outcome,
        'resolution': vendor_response.get('details'),
        'questionnaireResponse': vendor_response.get('questionnaire_response'),
        'vendorMetadata': {
            'vendorResponseId': vendor_response.get('vendor_response_id'),
            'rawVendorPayload': vendor_response,
        },
    }
