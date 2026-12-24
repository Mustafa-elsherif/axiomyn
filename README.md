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
Open http://localhost:8000. Cloud demo: https://axiomyn-demo.onrender.com (free service; availability depends on deployment status). The public demo is stateless and synthetic. Set a strong AXIOMYN_API_KEY to enable protected events, audit and image inspection. Swagger is at /docs. Docker: `docker compose up --build`.

## Components
- MLP risk proposal, logistic baseline and held-out synthetic benchmark.
- Finite symbolic policy (128 abstract combinations checked), illustrative thermal twin, evidence retrieval.
- Stateless responsive decision lab; authenticated hash-linked SQLite events and reference-based image anomaly localization, heatmap and conservative sensor/vision fusion.
- Optional Kafka ingestion adapter with at-least-once semantics.
- Independent measured-data pipeline for UCI hydraulic rig pump condition, with ordered holdout and data hashes.
- Docker and Render blueprint.

## Measured data
Download the UCI dataset as described in [data provenance](docs/DATA.md), then run `python -m scripts.hydraulic_benchmark /path/to/extracted`. The measured benchmark completed on GitHub Actions: [report](benchmarks/hydraulic-report.json) · [workflow](https://github.com/Mustafa-elsherif/axiomyn/actions/runs/51668834839). On 489 held-out stable cycles, logistic regression achieved ROC-AUC 1.000 and balanced accuracy 1.000; random forest achieved ROC-AUC 1.000 and balanced accuracy 0.8625. This is current leakage classification on a single test rig, not prospective failure prediction or independent field validation. The four-signal decision lab uses a separate synthetic model; measured-model serving is independent.

## Live measured-model inference
The measured UCI logistic model is now served from a transparent JSON export of fitted parameters. Six held-out measured cycles are available in Mission Control; `POST /api/demo/hydraulic/predict` accepts 40 features in the published order. This model classifies current leakage from the measured rig, not future faults, and is isolated from the physical-policy simulation. [Export workflow](https://github.com/Mustafa-elsherif/axiomyn/actions/runs/51672284211).

## Deep visual intelligence
The Docker image includes a checksum-verified 24.4 MB quantized DINOv2 ONNX model (upstream Apache-2.0 DINOv2, ONNX Community export). The interactive deep comparison uses aligned patch cosine distance; it is not calibrated or used for physical decisions. Offline frozen-feature VisA PCB1 research used 16 normal training images and 24 held-out images (ROC-AUC 0.9861, AP 0.9881). [Report](benchmarks/deep-vision-report.json) · [workflow](https://github.com/Mustafa-elsherif/axiomyn/actions/runs/51672284210). The offline memory bank metric does not validate the paired ONNX endpoint.

## Mission Control v0.3
New interactive visual comparison, decision fusion, 60-second thermal trace, measured benchmark panel, API capabilities and SMT invariant checks. [Release notes](docs/RELEASE_03.md).

## Data engineering
The measured feature lake pipeline uses Apache Arrow/Parquet (Zstandard) and DuckDB SQL over split partitions. Run `pip install -r requirements-data.txt` and `python -m scripts.lakehouse /path/to/uci`. It produces a partition manifest, data-quality checks and aggregate report. This is single-node analytics, not a production distributed lakehouse. The Kafka adapter remains optional.

## Tests
```bash
pip install -r requirements-dev.txt
python -m pytest -q
python -m scripts.benchmark
```

## Documentation
[Architecture](docs/ARCHITECTURE.md) · [Design & image credits](docs/DESIGN.md) · [Data](docs/DATA.md) · [Security](SECURITY.md)

## Limitations
Not certified industrial control. No LLM generation, self-evolving agents, hardware-backed confidential computing, production-grade multi-tenancy or proven large-scale throughput. The public vision model uses a registered-reference comparison rather than a universal trained defect detector; the offline DINOv2 pipeline was evaluated on a small exploratory VisA subset. Demo rules are illustrative. Free cloud storage may be ephemeral. Third-party datasets, images and fonts retain their own licenses. All project code rights reserved pending owner's license choice.
