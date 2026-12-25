# Axiomyn

**A second opinion for industrial decisions: a model proposes, fixed rules check, and nothing is ever switched on or off.**

[**Open the demo**](https://axiomyn-demo.onrender.com) · [API](https://axiomyn-demo.onrender.com/docs) · [Architecture](docs/ARCHITECTURE.md) · [Data](docs/DATA.md) · [Security](SECURITY.md) · [Releases](https://github.com/Mustafa-elsherif/axiomyn/releases)

*The demo runs on a free server that sleeps. The first visit takes about a minute.*

A machine reports its temperature, vibration, pressure and load. Axiomyn estimates the risk, passes the estimate through safety rules that can only make it more careful, and shows every step of how it got there. It works in shadow mode: it has no way to control equipment.

| Try this in the demo | What you see |
|---|---|
| **Critical scenario**, then **Evaluate decision** | The network proposes to inspect. The rules overrule it and ask to stop, with the reason beside it. Execution stays disabled |
| **Load synthetic demo pair**, then **Compare images** | The one place where two pictures of a part differ, marked on the picture |
| **Run measured inference** | The chance of a leak in a cycle of the real rig that the model never saw, beside what was recorded |

## What is in it

![How it works. Signals: Temperature, vibration, pressure and load. Risk model: A small network, with a logistic baseline beside it. Safety rules: They can only make the answer more careful. All 128 combinations are checked (Raises an alarm, never lowers one). Evidence: The rule and the passage behind each decision. Shadow log: Hash-linked. Nothing is ever switched on or off.](docs/diagrams/how-it-works.webp)

| Part | What it does |
|---|---|
| **Risk model** | A small neural network with a logistic baseline beside it, trained on synthetic signals and labelled so on the page |
| **Safety rules** | Every one of the 128 combinations that the rules can meet is checked, and an SMT solver proves the invariants |
| **Vision** | Compares a part with a good one and marks where they differ, with plain image statistics or DINOv2 features. It can raise an alarm, never lower one |
| **Real rig** | A model fitted to measurements of a hydraulic test rig, answering on held-out cycles |
| **Evidence** | Every decision comes with the rule and the passage behind it. Signed-in events are kept in a hash-linked log |
| **Data** | Parquet and DuckDB over the measured signals, and an optional Kafka reader |

## What was measured

![What was measured on real data. ROC AUC. 0.5 is a coin toss, 1 is perfect. One rig and one circuit board.](docs/diagrams/results.webp)

| Test | Data | Result |
|---|---|---|
| Is the pump leaking now? | UCI hydraulic rig, 489 later cycles | Logistic regression: ROC AUC 1.000, balanced accuracy 1.000. Random forest: 1.000 and 0.863 |
| Is this circuit board faulty? | VisA PCB1, 16 good boards to learn from, 24 held out | ROC AUC 0.986, average precision 0.988 |

The perfect score is on one rig in one laboratory, and says that this leak is easy to see in these signals. It does not say that faults can be foreseen. The reports are in [`benchmarks/`](benchmarks).

## Run it

```sh
python -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn axiomyn.api:app --reload                  # then open http://localhost:8000
```

Or `docker compose up --build`. Set a strong `AXIOMYN_API_KEY` to turn on events, the audit log and image inspection.

```sh
pip install -r requirements-dev.txt && python -m pytest -q
python -m scripts.hydraulic_benchmark /path/to/the/uci/files
```

## What it is not

Not certified, not a control system, and not tested in a factory. The four-signal lab uses synthetic data and illustrative rules. The thermal curve is a simple model without calibration. The vision score has no calibrated threshold.

Made by [Mustafa ElSherif](https://github.com/Mustafa-elsherif). Code under the [MIT licence](LICENSE). Datasets, images, fonts and the DINOv2 weights keep [their own licences](docs/MODEL_LICENSES.md).
