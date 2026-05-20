from typing import Any, Dict, Tuple

from .engines import carelon_engine, evicore_engine, mcg_engine
from .schemas import DTRRequest, VendorEngine


class DTRRouter:
    DEFAULT_ENGINE = VendorEngine.mcg

    def route(self, request: DTRRequest) -> Tuple[VendorEngine, Dict[str, Any]]:
        category = request.procedure_category.strip().lower()
        if category == 'medical':
            engine = VendorEngine.mcg
            vendor_response = mcg_engine(request.request_payload or {})
        elif category == 'genetic':
            engine = VendorEngine.carelon
            vendor_response = carelon_engine(request.request_payload or {})
        elif category == 'imaging':
            engine = VendorEngine.evicore
            vendor_response = evicore_engine(request.request_payload or {})
        else:
            engine = self.DEFAULT_ENGINE
            vendor_response = mcg_engine(request.request_payload or {})
            vendor_response['details'] = (
                'Procedure category not recognized; defaulting to MCG routing.'
            )

        vendor_response['vendor'] = engine.value
        return engine, vendor_response
