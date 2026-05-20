import uuid
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .normalizer import normalize_vendor_response
from .parsers import build_fhir_parameters_response, parse_fhir_parameters
from .router import DTRRouter
from .schemas import DTRRequest, OAuthValidationResult

app = FastAPI(title='DTR Routing Gateway')
router = DTRRouter()

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / 'static'
app.mount('/static', StaticFiles(directory=STATIC_DIR), name='static')


def validate_bearer_token(authorization: str | None) -> OAuthValidationResult:
    if not authorization:
        return OAuthValidationResult(is_valid=False, error='Authorization header missing')

    if not authorization.startswith('Bearer '):
        return OAuthValidationResult(is_valid=False, error='Authorization header must be a Bearer token')

    token = authorization.split(' ', 1)[1].strip()
    if not token:
        return OAuthValidationResult(is_valid=False, error='Bearer token is empty')

    # In a real implementation, validate token against an OAuth authorization server.
    return OAuthValidationResult(is_valid=True, subject='provider-client')


@app.post('/dtr', response_model=dict)
async def handle_dtr_request(request: Request, authorization: str | None = Header(default=None)):
    auth_result = validate_bearer_token(authorization)
    if not auth_result.is_valid:
        raise HTTPException(status_code=401, detail=auth_result.error)

    payload = await request.json()
    fhir_response = None
    try:
        if isinstance(payload, dict) and payload.get('resourceType') == 'Parameters':
            dtr_request = parse_fhir_parameters(payload)
            trace_id = dtr_request.trace_id or str(uuid.uuid4())
            engine, vendor_response = router.route(dtr_request)
            fhir_response = build_fhir_parameters_response(
                correlation_id=dtr_request.correlation_id,
                trace_id=trace_id,
                vendor_response=vendor_response,
            )
        else:
            dtr_request = DTRRequest.model_validate(payload)
            trace_id = dtr_request.trace_id or str(uuid.uuid4())
            engine, vendor_response = router.route(dtr_request)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    normalized = normalize_vendor_response(
        correlation_id=dtr_request.correlation_id,
        trace_id=trace_id,
        vendor_response=vendor_response,
    )

    response_body = {
        'correlationId': normalized['correlationId'],
        'traceId': normalized['traceId'],
        'routingEngine': normalized['routingEngine'],
        'outcomeStatus': normalized['outcomeStatus'],
        'resolution': normalized['resolution'],
        'normalizedPayload': normalized['questionnaireResponse'],
        'vendorMetadata': normalized['vendorMetadata'],
        'authSubject': auth_result.subject,
        'fhirResponse': fhir_response,
    }

    return JSONResponse(status_code=200, content=response_body)


@app.get('/', response_class=HTMLResponse)
def home_page():
    return FileResponse(STATIC_DIR / 'index.html')


@app.get('/request', response_class=HTMLResponse)
def request_page():
    return FileResponse(STATIC_DIR / 'request.html')


@app.get('/responses', response_class=HTMLResponse)
def responses_page():
    return FileResponse(STATIC_DIR / 'responses.html')


@app.get('/', response_class=HTMLResponse)
def home_page():
    return HTMLResponse(content="""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>DTR Routing Gateway UI</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 24px; }
    label { display: block; margin-top: 12px; font-weight: bold; }
    input, textarea, select { width: 100%; max-width: 600px; padding: 8px; margin-top: 4px; box-sizing: border-box; }
    button { margin-top: 16px; padding: 10px 18px; font-size: 16px; }
    pre { background: #f4f4f4; padding: 12px; border-radius: 6px; overflow: auto; max-width: 100%; }
    .row { margin-bottom: 12px; }
  </style>
</head>
<body>
  <h1>DTR Routing Gateway UI</h1>
  <p>Use this form to send a DTR request to <code>POST /dtr</code>.</p>
  <div class="row">
    <label for="token">Bearer token</label>
    <input id="token" placeholder="Bearer token" value="test-token" />
  </div>
  <div class="row">
    <label for="correlation_id">Correlation ID</label>
    <input id="correlation_id" value="corr-1" />
  </div>
  <div class="row">
    <label for="procedure_category">Procedure Category</label>
    <select id="procedure_category">
      <option value="medical">medical</option>
      <option value="genetic">genetic</option>
      <option value="imaging">imaging</option>
    </select>
  </div>
  <div class="row">
    <label for="procedure_code">Procedure Code</label>
    <input id="procedure_code" value="99213" />
  </div>
  <div class="row">
    <label for="member_id">Member ID</label>
    <input id="member_id" value="M-1000" />
  </div>
  <div class="row">
    <label for="patient_id">Patient ID</label>
    <input id="patient_id" value="P-1000" />
  </div>
  <div class="row">
    <label for="requester_id">Requester ID</label>
    <input id="requester_id" value="R-1000" />
  </div>
  <div class="row">
    <label for="trace_id">Trace ID (optional)</label>
    <input id="trace_id" placeholder="Generated automatically if blank" />
  </div>
  <div class="row">
    <label for="request_payload">Request Payload (optional JSON)</label>
    <textarea id="request_payload" rows="8">{
  "requestType": "DTR",
  "patient": {"id": "P-1000"},
  "procedure": {"code": "99213", "category": "medical"}
}</textarea>
  </div>
  <button id="sendBtn">Send DTR Request</button>
  <h2>Response</h2>
  <pre id="output">No response yet.</pre>

  <script>
    const sendBtn = document.getElementById('sendBtn');
    const output = document.getElementById('output');

    sendBtn.addEventListener('click', async () => {
      const token = document.getElementById('token').value.trim();
      const correlationId = document.getElementById('correlation_id').value.trim();
      const procedureCategory = document.getElementById('procedure_category').value;
      const procedureCode = document.getElementById('procedure_code').value.trim();
      const memberId = document.getElementById('member_id').value.trim();
      const patientId = document.getElementById('patient_id').value.trim();
      const requesterId = document.getElementById('requester_id').value.trim();
      const traceId = document.getElementById('trace_id').value.trim();
      const requestPayloadText = document.getElementById('request_payload').value.trim();

      let requestPayload = undefined;
      if (requestPayloadText) {
        try {
          requestPayload = JSON.parse(requestPayloadText);
        } catch (err) {
          output.textContent = 'Invalid JSON in request payload: ' + err.message;
          return;
        }
      }

      const body = {
        correlation_id: correlationId,
        procedure_category: procedureCategory,
        procedure_code: procedureCode || undefined,
        member_id: memberId || undefined,
        patient_id: patientId || undefined,
        requester_id: requesterId || undefined,
        trace_id: traceId || undefined,
        request_payload: requestPayload || undefined,
      };

      output.textContent = 'Sending...';
      try {
        const res = await fetch('/dtr', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': 'Bearer ' + token,
          },
          body: JSON.stringify(body),
        });
        const text = await res.text();
        output.textContent = res.status + ' ' + text;
      } catch (err) {
        output.textContent = 'Request failed: ' + err.message;
      }
    });
  </script>
</body>
</html>""")
