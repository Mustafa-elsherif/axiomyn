# Axiomyn
Industrial decision assurance in shadow mode. Project owner: Mustafa Elsherif.

A research prototype, not certified machinery control. Includes a synthetic MLP, a thermal surrogate, exhaustive checking of a finite abstract policy, local SOP retrieval, protected event ingestion and hash-chain audit. No actuator interface.

Run with Python 3.12: `pip install -r requirements.txt` and `uvicorn axiomyn.api:app`. Set AXIOMYN_API_KEY to a strong random secret before enabling stored events or image inspection. The public demo is stateless and uses an explicitly synthetic model. API docs at /docs.
