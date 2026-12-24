# Axiomyn
**Industrial decision intelligence, verified.**

Research prototype by Mustafa Elsherif. A neuro-symbolic industrial assurance platform that observes, predicts and checks proposed recommendations in shadow mode. No equipment execution interface.

## Quickstart
```bash
python -m venv .venv
# Activate the virtual environment for your OS
pip install -r requirements.txt
uvicorn axiomyn.api:app --reload
```
Open http://localhost:8000. The public demo is stateless and synthetic. Set a strong AXIOMYN_API_KEY to enable protected events, audit and image inspection. Swagger is at /docs. Docker: `docker compose up --build`.

## Components
- MLP risk proposal, logistic baseline and held-out synthetic benchmark.
- Finite symbolic policy (128 abstract combinations checked), illustrative thermal twin, evidence retrieval.
- Stateless responsive decision lab; authenticated hash-linked SQLite events and image-screening baseline.
- Optional Kafka ingestion adapter with at-least-once semantics.
- Independent measured-data pipeline for UCI hydraulic rig pump condition, with ordered holdout and data hashes.
- Docker and Render blueprint.

## Measured data
Download the UCI dataset as described in [data provenance](docs/DATA.md), then run `python -m scripts.hydraulic_benchmark /path/to/extracted`. The real-data benchmark has not been run; no real-world accuracy claim. The online model is trained only on synthetic data.

## Tests
```bash
pip install -r requirements-dev.txt
python -m pytest -q
python -m scripts.benchmark
```

## Documentation
[Architecture](docs/ARCHITECTURE.md) · [Design & image credits](docs/DESIGN.md) · [Data](docs/DATA.md) · [Security](SECURITY.md)

## Limitations
Not certified industrial control. No LLM generation, self-evolving agents, hardware-backed confidential computing, production-grade multi-tenancy or proven large-scale throughput. The image detector is a simple threshold baseline. Demo rules are illustrative. Free cloud storage may be ephemeral. Third-party datasets, images and fonts retain their own licenses. All project code rights reserved pending owner's license choice.
