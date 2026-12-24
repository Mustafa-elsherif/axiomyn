# Architecture
```mermaid
flowchart LR
  S[Telemetry or Kafka] --> A[Protected API]
  D[Stateless demo] --> E[Neural proposal]
  A --> E
  E --> P[Symbolic policy]
  T[Thermal surrogate] --> P
  K[Local SOP retrieval] --> R[Evidence]
  P --> R
  R --> H[Human advisory only]
  R --> L[Hash-linked SQLite audit for authenticated events]
```
The neural model cannot execute anything. Five Boolean policy state flags times four proposals yield 128 exhaustively checked abstract combinations. This is not a proof about physical equipment, model reliability, or all possible implementations. The thermal surrogate is illustrative. Image screening is a threshold baseline, not a trained vision model. Kafka is an optional adapter, not a tested distributed cluster. Real data benchmark is separate from the web service.
