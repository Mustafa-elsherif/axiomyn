# Pilot acceptance plan
Owner: Mustafa Elsherif. Initial vertical: industrial manufacturing, beginning with a hydraulic test rig.

1. Reproduce offline dataset benchmark with a declared split, hashes, prevalence and calibration.
2. Obtain an approved sensor contract and data processing agreement from a pilot partner; validate units, timestamps, and calibrated machine envelopes. Do not reuse demo thresholds on real machines.
3. Compare against human operator decisions and existing alarm baselines in a strictly advisory shadow deployment. Measure false negatives, false positives, alert burden, lead time, and downtime impact; pre-register acceptance criteria and uncertainty intervals.
4. Validate audit retention, operator identity, rate limiting, access policies, threat model and incident response. Independent machinery safety review is required before considering any control integration.
5. Scale only after measuring ingestion throughput, backpressure, deduplication, latency and recovery. The prototype does not currently establish big-data scalability.

Future modules: isolated tenant storage, streaming cluster, calibrated digital twins, trained defect detection, constrained retrieval-augmented agents and attested confidential computing. No revenue, customer, safety guarantee, or production readiness is asserted.
