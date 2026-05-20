const output = document.getElementById('output');
const sendBtn = document.getElementById('sendBtn');
const modeButtons = document.querySelectorAll('.tab-button');
const simpleMode = document.getElementById('simple-mode');
const fhirMode = document.getElementById('fhir-mode');

modeButtons.forEach((button) => {
  button.addEventListener('click', () => {
    modeButtons.forEach((btn) => btn.classList.remove('active'));
    button.classList.add('active');
    const mode = button.dataset.mode;
    simpleMode.classList.toggle('hidden', mode !== 'simple');
    fhirMode.classList.toggle('hidden', mode !== 'fhir');
  });
});

const saveResponse = (payload) => {
  const entries = JSON.parse(localStorage.getItem('dtrResponseHistory') || '[]');
  entries.unshift(payload);
  localStorage.setItem('dtrResponseHistory', JSON.stringify(entries.slice(0, 5)));
};

sendBtn.addEventListener('click', async () => {
  const isFhir = document.querySelector('.tab-button.active').dataset.mode === 'fhir';
  const token = isFhir ? document.getElementById('token_fhir').value.trim() : document.getElementById('token').value.trim();

  let body;
  if (isFhir) {
    const raw = document.getElementById('fhir_payload').value.trim();
    try {
      body = JSON.parse(raw);
    } catch (err) {
      output.textContent = 'Invalid FHIR JSON payload: ' + err.message;
      return;
    }
  } else {
    body = {
      correlation_id: document.getElementById('correlation_id').value.trim(),
      procedure_category: document.getElementById('procedure_category').value,
      procedure_code: document.getElementById('procedure_code').value.trim(),
      member_id: document.getElementById('member_id').value.trim(),
      patient_id: document.getElementById('patient_id').value.trim(),
      requester_id: document.getElementById('requester_id').value.trim(),
    };
  }

  output.textContent = 'Sending request...';
  try {
    const response = await fetch('/dtr', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: 'Bearer ' + token,
      },
      body: JSON.stringify(body),
    });

    const text = await response.text();
    let parsed;
    try {
      parsed = JSON.parse(text);
    } catch (err) {
      parsed = text;
    }

    output.textContent = JSON.stringify({ status: response.status, body: parsed }, null, 2);
    saveResponse({ timestamp: new Date().toLocaleString(), status: response.status, response: parsed });
  } catch (err) {
    output.textContent = 'Unable to send request: ' + err.message;
  }
});
