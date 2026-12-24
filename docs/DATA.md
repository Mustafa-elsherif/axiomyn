# Dataset provenance
Helwig, N., Pignanelli, E., and Schütze, A. (2015). Condition monitoring of hydraulic systems. UCI Machine Learning Repository. https://doi.org/10.24432/C5CW21. CC BY 4.0. 2,205 60-second cycles from an experimental hydraulic rig, not a live customer deployment.

Download and extract the dataset from https://archive.ics.uci.edu/dataset/447/condition+monitoring+of+hydraulic+systems . Run `python -m scripts.hydraulic_benchmark /path/to/extracted`. It computes mean/std/min/max features from measured sensors, predicts the contemporaneous pump leakage label, and emits hashes and honest ordered-holdout metrics. No real-data result is reported until the benchmark actually runs. The online demo continues to use separate synthetic data; its pressure envelope must NOT be applied to UCI hydraulic sensors without engineering validation.

Images: see DESIGN.md. No claim of client endorsement.
